"""MYPE360 en Python · Flask + SQLAlchemy (MySQL o SQLite)."""
import os
import re
import time
from datetime import datetime, date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from functools import wraps

from flask import (Flask, render_template, request, redirect, url_for,
                   session, jsonify, flash, abort, g)
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, inspect, text

# --- .env opcional (sin dependencias extra) ---------------------------------
_env = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(_env):
    for ln in open(_env, encoding="utf-8"):
        ln = ln.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            k, v = ln.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY", "dev-cambiar"),
    SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///mype360.db"),
    SESSION_COOKIE_SAMESITE="Lax",
    SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True, "pool_recycle": 280},
)
db = SQLAlchemy(app)

NEGOCIO = os.getenv("NEGOCIO", "Mi Distribuidora")
RUC = os.getenv("RUC", "")
DIRECCION = os.getenv("DIRECCION", "")
TELEFONO = os.getenv("TELEFONO", "")
ALLOW_REGISTRO = os.getenv("ALLOW_REGISTRO", "0") == "1"
IGV = Decimal("0.18")
METODOS = ["Efectivo", "Yape", "Plin", "Tarjeta", "Transferencia", "Otro"]
SERIES = {"Boleta": "B001", "Factura": "F001", "Nota de venta": "NV01"}


def D(x):
    return Decimal(str(x or 0)).quantize(Decimal("0.01"), ROUND_HALF_UP)


def S(x):
    return "S/ {:,.2f}".format(D(x))


app.jinja_env.filters["soles"] = S
app.jinja_env.filters["fecha"] = lambda d: d.strftime("%d/%m/%Y") if d else "—"
app.jinja_env.filters["hora"] = lambda d: d.strftime("%H:%M") if d else ""


def _quien():
    u = getattr(g, "user", None)
    return u.nombre if u else ""


# --- Modelos ----------------------------------------------------------------
class Producto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(40), unique=True, nullable=False)
    nombre = db.Column(db.String(150), nullable=False)
    categoria = db.Column(db.String(60), default="General")
    marca = db.Column(db.String(60), default="")
    ubicacion = db.Column(db.String(60), default="")
    precio = db.Column(db.Numeric(10, 2), default=0)
    precio_mayor = db.Column(db.Numeric(10, 2), default=0)
    precio_bulto = db.Column(db.Numeric(10, 2), default=0)
    q_mayor = db.Column(db.Integer, default=6)
    q_bulto = db.Column(db.Integer, default=12)
    costo = db.Column(db.Numeric(10, 2), default=0)
    stock = db.Column(db.Integer, default=0)
    stock_min = db.Column(db.Integer, default=0)
    activo = db.Column(db.Boolean, default=True)

    def precio_para(self, qty):
        r = D(self.precio)
        if self.precio_mayor and D(self.precio_mayor) > 0 and qty >= (self.q_mayor or 6):
            r = min(r, D(self.precio_mayor))
        if self.precio_bulto and D(self.precio_bulto) > 0 and qty >= (self.q_bulto or 12):
            r = min(r, D(self.precio_bulto))
        return r


class Cliente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    doc = db.Column(db.String(15), default="")  # DNI (8) o RUC (11)
    telefono = db.Column(db.String(30), default="")
    desc_pct = db.Column(db.Numeric(5, 2), default=0)


class Venta(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.DateTime, default=datetime.now, index=True)
    cliente_id = db.Column(db.Integer, db.ForeignKey("cliente.id"), nullable=True)
    cliente = db.relationship("Cliente")
    comprobante = db.Column(db.String(20), default="Nota de venta")
    serie = db.Column(db.String(6))
    numero = db.Column(db.Integer)
    condicion = db.Column(db.String(10), default="Contado")  # Contado | Fiado
    subtotal = db.Column(db.Numeric(10, 2), default=0)       # base imponible
    descuento = db.Column(db.Numeric(10, 2), default=0)
    igv = db.Column(db.Numeric(10, 2), default=0)
    total = db.Column(db.Numeric(10, 2), default=0)
    vence = db.Column(db.Date)
    anulada = db.Column(db.Boolean, default=False)
    motivo_anul = db.Column(db.String(200))
    usuario = db.Column(db.String(60), default=_quien)
    items = db.relationship("VentaItem", backref="venta", cascade="all, delete-orphan")
    pagos = db.relationship("Pago", backref="venta", cascade="all, delete-orphan")

    @property
    def nro(self):
        return f"{self.serie}-{self.numero:08d}"

    @property
    def pagado(self):
        return sum((D(p.monto) for p in self.pagos), Decimal("0"))

    @property
    def saldo(self):
        return D(self.total) - self.pagado

    @property
    def estado(self):
        if self.anulada:
            return "Anulada"
        if self.saldo < Decimal("0.01"):
            return "Pagado"
        if self.vence and date.today() > self.vence + timedelta(days=5):
            return "En mora"
        if self.vence and date.today() > self.vence:
            return "Vencido"
        return "Pendiente"


class VentaItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    venta_id = db.Column(db.Integer, db.ForeignKey("venta.id"), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey("producto.id"))
    nombre = db.Column(db.String(150))
    cantidad = db.Column(db.Integer)
    precio = db.Column(db.Numeric(10, 2))
    importe = db.Column(db.Numeric(10, 2))


class Pago(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    venta_id = db.Column(db.Integer, db.ForeignKey("venta.id"), nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.now)
    metodo = db.Column(db.String(20), nullable=False)
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    referencia = db.Column(db.String(60), default="")  # N° de operación Yape/Plin/tarjeta
    nota = db.Column(db.String(60), default="")


class MovCaja(db.Model):
    """Solo efectivo físico. Yape/Plin/tarjeta no entran al cajón."""
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.DateTime, default=datetime.now)
    tipo = db.Column(db.String(3), nullable=False)  # in | out
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    motivo = db.Column(db.String(200))
    pago_id = db.Column(db.Integer, db.ForeignKey("pago.id"), nullable=True)
    anulado = db.Column(db.Boolean, default=False)
    cierre_id = db.Column(db.Integer, db.ForeignKey("cierre.id"), nullable=True)
    usuario = db.Column(db.String(60), default=_quien)


class Cierre(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.DateTime, default=datetime.now)
    apertura = db.Column(db.Numeric(10, 2))
    entradas = db.Column(db.Numeric(10, 2))
    salidas = db.Column(db.Numeric(10, 2))
    esperado = db.Column(db.Numeric(10, 2))
    contado = db.Column(db.Numeric(10, 2))
    diferencia = db.Column(db.Numeric(10, 2))
    responsable = db.Column(db.String(80))
    obs = db.Column(db.String(200))


class Serie(db.Model):
    codigo = db.Column(db.String(6), primary_key=True)
    tipo = db.Column(db.String(20))
    correlativo = db.Column(db.Integer, default=0)


class Proveedor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    ruc = db.Column(db.String(15), default="")
    telefono = db.Column(db.String(30), default="")


class Compra(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.DateTime, default=datetime.now, index=True)
    proveedor_id = db.Column(db.Integer, db.ForeignKey("proveedor.id"), nullable=False)
    proveedor = db.relationship("Proveedor")
    documento = db.Column(db.String(40), default="")  # N° de factura/guía del proveedor
    condicion = db.Column(db.String(10), default="Contado")  # Contado | Crédito
    total = db.Column(db.Numeric(10, 2), default=0)
    vence = db.Column(db.Date)
    anulada = db.Column(db.Boolean, default=False)
    motivo_anul = db.Column(db.String(200))
    usuario = db.Column(db.String(60), default=_quien)
    items = db.relationship("CompraItem", backref="compra", cascade="all, delete-orphan")
    pagos = db.relationship("PagoCompra", backref="compra", cascade="all, delete-orphan")

    @property
    def pagado(self):
        return sum((D(p.monto) for p in self.pagos), Decimal("0"))

    @property
    def saldo(self):
        return D(self.total) - self.pagado

    @property
    def estado(self):
        if self.anulada:
            return "Anulada"
        if self.saldo < Decimal("0.01"):
            return "Pagado"
        if self.vence and date.today() > self.vence:
            return "Vencido"
        return "Pendiente"


class CompraItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    compra_id = db.Column(db.Integer, db.ForeignKey("compra.id"), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey("producto.id"))
    nombre = db.Column(db.String(150))
    cantidad = db.Column(db.Integer)
    costo = db.Column(db.Numeric(10, 2))
    importe = db.Column(db.Numeric(10, 2))


class PagoCompra(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    compra_id = db.Column(db.Integer, db.ForeignKey("compra.id"), nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.now)
    metodo = db.Column(db.String(20), nullable=False)
    monto = db.Column(db.Numeric(10, 2), nullable=False)
    referencia = db.Column(db.String(60), default="")


class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    usuario = db.Column(db.String(30), unique=True, nullable=False)
    clave_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(10), default="Vendedor")  # Dueño | Vendedor
    activo = db.Column(db.Boolean, default=True)
    creado = db.Column(db.DateTime, default=datetime.now)


class Config(db.Model):
    k = db.Column(db.String(40), primary_key=True)
    v = db.Column(db.String(200))


def cfg_get(k, default="0"):
    c = db.session.get(Config, k)
    return c.v if c else default


def cfg_set(k, v):
    c = db.session.get(Config, k)
    if c:
        c.v = str(v)
    else:
        db.session.add(Config(k=k, v=str(v)))


# --- Utilidades de caja ------------------------------------------------------
def caja_abiertos():
    return MovCaja.query.filter_by(cierre_id=None, anulado=False)


def caja_resumen():
    ap = D(cfg_get("apertura"))
    ent = sum((D(m.monto) for m in caja_abiertos().filter_by(tipo="in")), Decimal("0"))
    sal = sum((D(m.monto) for m in caja_abiertos().filter_by(tipo="out")), Decimal("0"))
    return {"apertura": ap, "entradas": ent, "salidas": sal, "saldo": ap + ent - sal}


def siguiente_numero(serie_cod, tipo):
    s = db.session.get(Serie, serie_cod)
    if not s:
        s = Serie(codigo=serie_cod, tipo=tipo, correlativo=0)
        db.session.add(s)
    s.correlativo += 1
    return s.correlativo


# --- Seguridad: usuarios, roles y sesión --------------------------------------
INTENTOS = {}  # ip -> [fallos, desde]


def cargar_usuario():
    uid = session.get("uid")
    u = db.session.get(Usuario, uid) if uid else None
    g.user = u if (u and u.activo) else None
    return g.user


def login_required(f):
    @wraps(f)
    def w(*a, **k):
        if not cargar_usuario():
            session.clear()
            return redirect(url_for("login", next=request.path))
        return f(*a, **k)
    return w


def solo_dueno(f):
    @wraps(f)
    def w(*a, **k):
        if g.user.rol != "Dueño":
            flash("Esa sección es solo para el Dueño", "err")
            return redirect(url_for("dashboard"))
        return f(*a, **k)
    return w


@app.context_processor
def ctx():
    return dict(NEGOCIO=NEGOCIO, METODOS=METODOS, S=S, yo=getattr(g, "user", None))


def validar_alta(nombre, usuario, clave, clave2):
    usuario = usuario.strip().lower()
    if len(nombre.strip()) < 2:
        return "Escribe el nombre"
    if not re.fullmatch(r"[a-z0-9._-]{3,30}", usuario):
        return "Usuario: de 3 a 30 caracteres (letras, números, punto o guion)"
    if len(clave) < 6:
        return "La contraseña debe tener al menos 6 caracteres"
    if clave != clave2:
        return "Las contraseñas no coinciden"
    if Usuario.query.filter_by(usuario=usuario).first():
        return "Ese usuario ya existe"
    return None


@app.route("/login", methods=["GET", "POST"])
def login():
    if not Usuario.query.first():
        return redirect(url_for("registro"))
    if cargar_usuario():
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        ip = request.remote_addr
        n, desde = INTENTOS.get(ip, [0, time.time()])
        if time.time() - desde > 60:
            n, desde = 0, time.time()
        if n >= 5:
            flash("Demasiados intentos. Espera un minuto.", "err")
            return render_template("login.html", permite_registro=ALLOW_REGISTRO)
        u = Usuario.query.filter_by(usuario=request.form.get("usuario", "").strip().lower()).first()
        if u and u.activo and check_password_hash(u.clave_hash, request.form.get("clave", "")):
            INTENTOS.pop(ip, None)
            session.clear()
            session["uid"] = u.id
            nxt = request.args.get("next") or ""
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("dashboard"))
        INTENTOS[ip] = [n + 1, desde]
        flash("Usuario o contraseña incorrectos", "err")
    return render_template("login.html", permite_registro=ALLOW_REGISTRO)


@app.route("/registro", methods=["GET", "POST"])
def registro():
    primero = not Usuario.query.first()  # la primera cuenta es la del Dueño
    if not primero and not ALLOW_REGISTRO:
        flash("El registro está cerrado. Pide al Dueño que te cree una cuenta.", "err")
        return redirect(url_for("login"))
    if request.method == "POST":
        f = request.form
        err = validar_alta(f.get("nombre", ""), f.get("usuario", ""), f.get("clave", ""), f.get("clave2", ""))
        if err:
            flash(err, "err")
        else:
            u = Usuario(nombre=f["nombre"].strip(), usuario=f["usuario"].strip().lower(),
                        clave_hash=generate_password_hash(f["clave"]), rol="Dueño" if primero else "Vendedor")
            db.session.add(u)
            db.session.commit()
            session.clear()
            session["uid"] = u.id
            flash(f"Cuenta creada. ¡Bienvenido, {u.nombre}!", "ok")
            return redirect(url_for("dashboard"))
    return render_template("registro.html", primero=primero)


@app.route("/salir")
def salir():
    session.clear()
    return redirect(url_for("login"))


@app.route("/perfil", methods=["GET", "POST"])
@login_required
def perfil():
    if request.method == "POST":
        f = request.form
        if not check_password_hash(g.user.clave_hash, f.get("actual", "")):
            flash("La contraseña actual no es correcta", "err")
        elif len(f.get("nueva", "")) < 6 or f.get("nueva") != f.get("nueva2"):
            flash("La nueva contraseña debe tener 6+ caracteres y coincidir", "err")
        else:
            g.user.clave_hash = generate_password_hash(f["nueva"])
            db.session.commit()
            flash("Contraseña actualizada", "ok")
        return redirect(url_for("perfil"))
    return render_template("perfil.html")


@app.route("/usuarios", methods=["GET", "POST"])
@login_required
@solo_dueno
def usuarios():
    if request.method == "POST":
        f = request.form
        err = validar_alta(f.get("nombre", ""), f.get("usuario", ""), f.get("clave", ""), f.get("clave", ""))
        if err:
            flash(err, "err")
        else:
            db.session.add(Usuario(nombre=f["nombre"].strip(), usuario=f["usuario"].strip().lower(),
                                   clave_hash=generate_password_hash(f["clave"]),
                                   rol="Dueño" if f.get("rol") == "Dueño" else "Vendedor"))
            db.session.commit()
            flash("Usuario creado", "ok")
        return redirect(url_for("usuarios"))
    return render_template("usuarios.html", lista=Usuario.query.order_by(Usuario.creado).all())


@app.route("/usuarios/<int:uid>/estado", methods=["POST"])
@login_required
@solo_dueno
def usuario_estado(uid):
    u = db.get_or_404(Usuario, uid)
    if u.id == g.user.id:
        flash("No puedes desactivar tu propia cuenta", "err")
    else:
        u.activo = not u.activo
        db.session.commit()
    return redirect(url_for("usuarios"))


@app.route("/usuarios/<int:uid>/clave", methods=["POST"])
@login_required
@solo_dueno
def usuario_clave(uid):
    u = db.get_or_404(Usuario, uid)
    nueva = request.form.get("nueva", "")
    if len(nueva) < 6:
        flash("La contraseña debe tener al menos 6 caracteres", "err")
    else:
        u.clave_hash = generate_password_hash(nueva)
        db.session.commit()
        flash(f"Contraseña de {u.usuario} restablecida", "ok")
    return redirect(url_for("usuarios"))


# --- Dashboard ---------------------------------------------------------------
@app.route("/")
@login_required
def dashboard():
    hoy = datetime.combine(date.today(), datetime.min.time())
    vs = Venta.query.filter(Venta.fecha >= hoy, Venta.anulada.is_(False)).all()
    por_metodo = dict(
        db.session.query(Pago.metodo, func.sum(Pago.monto))
        .join(Venta).filter(Pago.fecha >= hoy, Venta.anulada.is_(False))
        .group_by(Pago.metodo).all())
    fiados = [v for v in Venta.query.filter_by(condicion="Fiado", anulada=False) if v.saldo >= Decimal("0.01")]
    criticos = Producto.query.filter(Producto.activo.is_(True), Producto.stock <= Producto.stock_min).all()
    ultimas = Venta.query.order_by(Venta.fecha.desc()).limit(6).all()
    por_pagar = sum((c.saldo for c in Compra.query.filter_by(anulada=False)), Decimal("0"))
    ini = hoy - timedelta(days=6)
    por_dia = {}
    for v in Venta.query.filter(Venta.fecha >= ini, Venta.anulada.is_(False)):
        por_dia[v.fecha.date()] = por_dia.get(v.fecha.date(), 0) + float(v.total)
    nombres = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
    rango = [ini.date() + timedelta(days=i) for i in range(7)]
    mx = max([por_dia.get(d, 0) for d in rango] + [1])
    semana = [dict(dia=nombres[d.weekday()], total=por_dia.get(d, 0), pct=round(por_dia.get(d, 0) / mx * 100))
              for d in rango]
    return render_template(
        "dashboard.html", ventas_hoy=sum((D(v.total) for v in vs), Decimal("0")), n_hoy=len(vs),
        por_metodo=por_metodo, por_cobrar=sum((v.saldo for v in fiados), Decimal("0")),
        n_mora=sum(1 for v in fiados if v.estado == "En mora"), criticos=criticos,
        ultimas=ultimas, caja=caja_resumen(), por_pagar=por_pagar, semana=semana)


# --- Productos ---------------------------------------------------------------
@app.route("/productos")
@login_required
def productos():
    q = request.args.get("q", "").strip()
    qs = Producto.query.filter_by(activo=True)
    if q:
        like = f"%{q}%"
        qs = qs.filter(db.or_(Producto.nombre.like(like), Producto.codigo.like(like), Producto.marca.like(like)))
    return render_template("productos.html", lista=qs.order_by(Producto.nombre).all(), q=q)


@app.route("/productos/nuevo", methods=["GET", "POST"])
@app.route("/productos/<int:pid>", methods=["GET", "POST"])
@login_required
@solo_dueno
def producto_form(pid=None):
    p = db.get_or_404(Producto, pid) if pid else Producto()
    if request.method == "POST":
        f = request.form
        codigo = f["codigo"].strip()
        dup = Producto.query.filter(Producto.codigo == codigo, Producto.id != (p.id or 0)).first()
        if dup:
            flash("Ya existe un producto con ese código", "err")
            return render_template("producto_form.html", p=p)
        p.codigo, p.nombre = codigo, f["nombre"].strip()
        p.categoria, p.marca, p.ubicacion = f.get("categoria", ""), f.get("marca", ""), f.get("ubicacion", "")
        for c in ("precio", "precio_mayor", "precio_bulto", "costo"):
            setattr(p, c, D(f.get(c)))
        for c in ("q_mayor", "q_bulto", "stock", "stock_min"):
            setattr(p, c, int(f.get(c) or 0))
        db.session.add(p)
        db.session.commit()
        flash("Producto guardado", "ok")
        return redirect(url_for("productos"))
    return render_template("producto_form.html", p=p)


@app.route("/productos/<int:pid>/eliminar", methods=["POST"])
@login_required
@solo_dueno
def producto_del(pid):
    p = db.get_or_404(Producto, pid)
    p.activo = False  # no se borra: las ventas antiguas lo referencian
    db.session.commit()
    return redirect(url_for("productos"))


# --- Clientes ----------------------------------------------------------------
@app.route("/clientes", methods=["GET", "POST"])
@login_required
def clientes():
    if request.method == "POST":
        f = request.form
        db.session.add(Cliente(nombre=f["nombre"].strip(), doc=f.get("doc", "").strip(),
                               telefono=f.get("telefono", "").strip(), desc_pct=D(f.get("desc_pct"))))
        db.session.commit()
        flash("Cliente guardado", "ok")
        return redirect(url_for("clientes"))
    lista = []
    for c in Cliente.query.order_by(Cliente.nombre).all():
        deuda = sum((v.saldo for v in Venta.query.filter_by(cliente_id=c.id, condicion="Fiado", anulada=False)),
                    Decimal("0"))
        lista.append((c, deuda))
    return render_template("clientes.html", lista=lista)


# --- POS / Ventas ------------------------------------------------------------
@app.route("/pos")
@login_required
def pos():
    prods = [dict(id=p.id, codigo=p.codigo, nombre=p.nombre, marca=p.marca, stock=p.stock,
                  precio=float(p.precio), pm=float(p.precio_mayor or 0), pb=float(p.precio_bulto or 0),
                  qm=p.q_mayor or 6, qb=p.q_bulto or 12)
             for p in Producto.query.filter_by(activo=True).order_by(Producto.nombre)]
    cls = [dict(id=c.id, nombre=c.nombre, doc=c.doc, desc=float(c.desc_pct or 0)) for c in Cliente.query.order_by(Cliente.nombre)]
    return render_template("pos.html", prods=prods, cls=cls)


def registrar_pago(venta, metodo, monto, ref="", nota=""):
    p = Pago(venta=venta, metodo=metodo, monto=monto, referencia=ref, nota=nota)
    db.session.add(p)
    db.session.flush()
    if metodo == "Efectivo":
        db.session.add(MovCaja(tipo="in", monto=monto, pago_id=p.id,
                               motivo=f"{venta.comprobante} {venta.nro}"))
    return p


@app.route("/api/venta", methods=["POST"])
@login_required
def api_venta():
    j = request.get_json(force=True)
    items = j.get("items") or []
    if not items:
        return jsonify(error="El ticket está vacío"), 400
    comp = j.get("comprobante", "Nota de venta")
    if comp not in SERIES:
        return jsonify(error="Tipo de comprobante inválido"), 400
    cond = "Fiado" if j.get("condicion") == "Fiado" else "Contado"
    cli = db.session.get(Cliente, int(j["cliente_id"])) if j.get("cliente_id") else None
    if cond == "Fiado" and not cli:
        return jsonify(error="El fiado requiere un cliente"), 400
    if comp == "Factura" and not (cli and len(cli.doc) == 11):
        return jsonify(error="La factura requiere un cliente con RUC (11 dígitos)"), 400

    venta = Venta(cliente=cli, comprobante=comp, condicion=cond)
    bruto = Decimal("0")
    for it in items:
        p = db.session.get(Producto, int(it["id"]))
        qty = int(it["qty"])
        if not p or qty < 1:
            return jsonify(error="Producto o cantidad inválida"), 400
        if qty > p.stock:
            return jsonify(error=f"Stock insuficiente de {p.nombre} (hay {p.stock})"), 400
        pr = p.precio_para(qty)  # el precio SIEMPRE lo calcula el servidor
        imp = pr * qty
        bruto += imp
        p.stock -= qty
        venta.items.append(VentaItem(producto_id=p.id, nombre=p.nombre, cantidad=qty, precio=pr, importe=imp))
    pct = min(Decimal("100"), max(Decimal("0"), D(j.get("desc_pct"))))
    desc = D(bruto * pct / 100)
    total = D(bruto - desc)
    if comp == "Boleta" and total > 700 and not (cli and cli.doc):
        return jsonify(error="Boletas de más de S/ 700 requieren identificar al cliente (DNI)"), 400
    venta.descuento, venta.total = desc, total
    if comp == "Nota de venta":
        venta.subtotal, venta.igv = total, Decimal("0")
    else:  # precios incluyen IGV
        venta.subtotal = D(total / (1 + IGV))
        venta.igv = total - venta.subtotal
    if cond == "Fiado":
        venta.vence = date.today() + timedelta(days=int(j.get("dias_credito") or 15))

    pagos = [(x["metodo"], D(x["monto"]), x.get("ref", "")) for x in (j.get("pagos") or []) if D(x.get("monto")) > 0]
    if any(m not in METODOS for m, _, _ in pagos):
        return jsonify(error="Método de pago inválido"), 400
    pagado = sum((m for _, m, _ in pagos), Decimal("0"))
    if cond == "Contado" and pagado != total:
        return jsonify(error=f"Los pagos ({S(pagado)}) deben sumar el total ({S(total)})"), 400
    if pagado > total:
        return jsonify(error="El abono no puede superar el total"), 400

    venta.serie = SERIES[comp]
    venta.numero = siguiente_numero(venta.serie, comp)
    db.session.add(venta)
    db.session.flush()
    for m, monto, ref in pagos:
        registrar_pago(venta, m, monto, ref, "Abono inicial" if cond == "Fiado" else "")
    db.session.commit()
    return jsonify(id=venta.id)


@app.route("/ventas")
@login_required
def ventas():
    estado = request.args.get("estado", "")
    lista = Venta.query.order_by(Venta.fecha.desc()).limit(200).all()
    if estado:
        lista = [v for v in lista if v.estado == estado]
    return render_template("ventas.html", lista=lista, estado=estado)


@app.route("/comprobante/<int:vid>")
@login_required
def comprobante(vid):
    return render_template("comprobante.html", v=db.get_or_404(Venta, vid), RUC=RUC,
                           DIRECCION=DIRECCION, TELEFONO=TELEFONO, IGV_PCT=int(IGV * 100))


@app.route("/venta/<int:vid>/abono", methods=["POST"])
@login_required
def venta_abono(vid):
    v = db.get_or_404(Venta, vid)
    monto, metodo = D(request.form.get("monto")), request.form.get("metodo", "Efectivo")
    if v.anulada or monto <= 0 or monto > v.saldo or metodo not in METODOS:
        flash("Abono inválido (revisa monto y método)", "err")
    else:
        registrar_pago(v, metodo, monto, request.form.get("ref", ""), "Abono")
        db.session.commit()
        flash(f"Abono de {S(monto)} registrado", "ok")
    return redirect(url_for("comprobante", vid=vid))


@app.route("/venta/<int:vid>/anular", methods=["POST"])
@login_required
@solo_dueno
def venta_anular(vid):
    v = db.get_or_404(Venta, vid)
    motivo = request.form.get("motivo", "").strip()
    if v.anulada or not motivo:
        flash("Indica un motivo para anular", "err")
        return redirect(url_for("comprobante", vid=vid))
    for it in v.items:
        p = db.session.get(Producto, it.producto_id)
        if p:
            p.stock += it.cantidad
    for pg in v.pagos:
        for m in MovCaja.query.filter_by(pago_id=pg.id, anulado=False):
            if m.cierre_id is None:
                m.anulado = True
            else:  # ya cerrado: se contra-asienta, no se reescribe el historial
                db.session.add(MovCaja(tipo="out", monto=m.monto, motivo=f"Anulación {v.nro}"))
    v.anulada, v.motivo_anul = True, motivo
    db.session.commit()
    flash("Venta anulada: stock y caja revertidos", "ok")
    return redirect(url_for("comprobante", vid=vid))


# --- Caja --------------------------------------------------------------------
@app.route("/caja", methods=["GET", "POST"])
@login_required
@solo_dueno
def caja():
    if request.method == "POST":  # ingreso / egreso manual
        monto, tipo = D(request.form.get("monto")), request.form.get("tipo")
        motivo = request.form.get("motivo", "").strip()
        if monto <= 0 or tipo not in ("in", "out") or not motivo:
            flash("Completa monto y motivo", "err")
        elif tipo == "out" and monto > caja_resumen()["saldo"]:
            flash("La caja quedaría en negativo", "err")
        else:
            db.session.add(MovCaja(tipo=tipo, monto=monto, motivo=motivo))
            db.session.commit()
        return redirect(url_for("caja"))
    return render_template("caja.html", r=caja_resumen(), movs=caja_abiertos().order_by(MovCaja.fecha).all(),
                           cierres=Cierre.query.order_by(Cierre.fecha.desc()).limit(10).all())


@app.route("/caja/cerrar", methods=["POST"])
@login_required
@solo_dueno
def caja_cerrar():
    r = caja_resumen()
    contado = D(request.form.get("contado"))
    c = Cierre(apertura=r["apertura"], entradas=r["entradas"], salidas=r["salidas"], esperado=r["saldo"],
               contado=contado, diferencia=contado - r["saldo"],
               responsable=request.form.get("responsable", "").strip() or g.user.nombre, obs=request.form.get("obs", ""))
    db.session.add(c)
    db.session.flush()
    for m in caja_abiertos():
        m.cierre_id = c.id
    cfg_set("apertura", contado)
    db.session.commit()
    flash(f"Caja cerrada. Diferencia: {S(c.diferencia)}", "ok")
    return redirect(url_for("caja"))


# --- Compras a proveedores ---------------------------------------------------
def pagar_compra(compra, metodo, monto, ref=""):
    """Registra el pago; si es efectivo, sale de la caja. Devuelve mensaje de error o None."""
    if metodo == "Efectivo" and monto > caja_resumen()["saldo"]:
        return f"No hay suficiente efectivo en caja ({S(caja_resumen()['saldo'])}) para pagar {S(monto)} en efectivo"
    db.session.add(PagoCompra(compra=compra, metodo=metodo, monto=monto, referencia=ref))
    if metodo == "Efectivo":
        db.session.add(MovCaja(tipo="out", monto=monto, motivo=f"Pago a {compra.proveedor.nombre} (compra #{compra.id})"))
        db.session.flush()
    return None


@app.route("/compras", methods=["GET", "POST"])
@login_required
@solo_dueno
def compras():
    if request.method == "POST":  # alta rápida de proveedor
        f = request.form
        db.session.add(Proveedor(nombre=f["nombre"].strip(), ruc=f.get("ruc", "").strip(), telefono=f.get("telefono", "").strip()))
        db.session.commit()
        flash("Proveedor guardado", "ok")
        return redirect(url_for("compras"))
    lista = Compra.query.order_by(Compra.fecha.desc()).limit(100).all()
    por_pagar = sum((c.saldo for c in lista if not c.anulada), Decimal("0"))
    return render_template("compras.html", lista=lista, por_pagar=por_pagar,
                           provs=Proveedor.query.order_by(Proveedor.nombre).all())


@app.route("/compras/nueva")
@login_required
@solo_dueno
def compra_nueva():
    if not Proveedor.query.first():
        flash("Primero registra un proveedor", "err")
        return redirect(url_for("compras"))
    prods = [dict(id=p.id, codigo=p.codigo, nombre=p.nombre, costo=float(p.costo or 0), stock=p.stock)
             for p in Producto.query.filter_by(activo=True).order_by(Producto.nombre)]
    provs = [dict(id=x.id, nombre=x.nombre) for x in Proveedor.query.order_by(Proveedor.nombre)]
    return render_template("compra_nueva.html", prods=prods, provs=provs)


@app.route("/api/compra", methods=["POST"])
@login_required
@solo_dueno
def api_compra():
    j = request.get_json(force=True)
    prov = db.session.get(Proveedor, int(j.get("proveedor_id") or 0))
    items = j.get("items") or []
    if not prov or not items:
        return jsonify(error="Elige proveedor y agrega al menos un producto"), 400
    cond = "Crédito" if j.get("condicion") == "Crédito" else "Contado"
    compra = Compra(proveedor=prov, documento=(j.get("documento") or "").strip(), condicion=cond)
    total = Decimal("0")
    for it in items:
        p = db.session.get(Producto, int(it["id"]))
        qty, costo = int(it["qty"]), D(it["costo"])
        if not p or qty < 1 or costo < 0:
            return jsonify(error="Producto, cantidad o costo inválido"), 400
        imp = costo * qty
        total += imp
        p.stock += qty
        p.costo = costo  # último costo de compra
        compra.items.append(CompraItem(producto_id=p.id, nombre=p.nombre, cantidad=qty, costo=costo, importe=imp))
    compra.total = D(total)
    if cond == "Crédito":
        compra.vence = date.today() + timedelta(days=int(j.get("dias_credito") or 15))
    pagos = [(x["metodo"], D(x["monto"]), x.get("ref", "")) for x in (j.get("pagos") or []) if D(x.get("monto")) > 0]
    if any(m not in METODOS for m, _, _ in pagos):
        return jsonify(error="Método de pago inválido"), 400
    pagado = sum((m for _, m, _ in pagos), Decimal("0"))
    if cond == "Contado" and pagado != compra.total:
        return jsonify(error=f"Los pagos ({S(pagado)}) deben sumar el total ({S(compra.total)})"), 400
    if pagado > compra.total:
        return jsonify(error="El pago no puede superar el total"), 400
    db.session.add(compra)
    db.session.flush()
    efectivo_pend = sum((m for mt, m, _ in pagos if mt == "Efectivo"), Decimal("0"))
    if efectivo_pend > caja_resumen()["saldo"]:
        db.session.rollback()
        return jsonify(error=f"No hay suficiente efectivo en caja ({S(caja_resumen()['saldo'])}). Paga con otro método."), 400
    for m, monto, ref in pagos:
        pagar_compra(compra, m, monto, ref)
    db.session.commit()
    return jsonify(id=compra.id)


@app.route("/compra/<int:cid>")
@login_required
@solo_dueno
def compra_detalle(cid):
    return render_template("compra.html", c=db.get_or_404(Compra, cid))


@app.route("/compra/<int:cid>/pago", methods=["POST"])
@login_required
@solo_dueno
def compra_pago(cid):
    c = db.get_or_404(Compra, cid)
    monto, metodo = D(request.form.get("monto")), request.form.get("metodo", "Efectivo")
    if c.anulada or monto <= 0 or monto > c.saldo or metodo not in METODOS:
        flash("Pago inválido (revisa monto y método)", "err")
    else:
        err = pagar_compra(c, metodo, monto, request.form.get("ref", ""))
        if err:
            flash(err, "err")
        else:
            db.session.commit()
            flash(f"Pago de {S(monto)} registrado", "ok")
    return redirect(url_for("compra_detalle", cid=cid))


@app.route("/compra/<int:cid>/anular", methods=["POST"])
@login_required
@solo_dueno
def compra_anular(cid):
    c = db.get_or_404(Compra, cid)
    motivo = request.form.get("motivo", "").strip()
    if c.anulada or not motivo:
        flash("Indica un motivo para anular", "err")
        return redirect(url_for("compra_detalle", cid=cid))
    for it in c.items:  # no se puede anular si esa mercadería ya se vendió
        p = db.session.get(Producto, it.producto_id)
        if p and p.stock < it.cantidad:
            flash(f"No se puede anular: de {p.nombre} ya salieron unidades (stock {p.stock}, compra {it.cantidad})", "err")
            return redirect(url_for("compra_detalle", cid=cid))
    for it in c.items:
        p = db.session.get(Producto, it.producto_id)
        if p:
            p.stock -= it.cantidad
    for pg in c.pagos:
        if pg.metodo == "Efectivo":  # el efectivo vuelve a caja como contra-asiento
            db.session.add(MovCaja(tipo="in", monto=pg.monto, motivo=f"Anulación compra #{c.id}"))
    c.anulada, c.motivo_anul = True, motivo
    db.session.commit()
    flash("Compra anulada: stock y caja revertidos", "ok")
    return redirect(url_for("compra_detalle", cid=cid))


# --- Arranque ----------------------------------------------------------------
def ensure_column(tabla, col, ddl):
    insp = inspect(db.engine)
    if tabla in insp.get_table_names() and col not in [c["name"] for c in insp.get_columns(tabla)]:
        with db.engine.begin() as cx:
            cx.execute(text(f"ALTER TABLE {tabla} ADD COLUMN {col} {ddl}"))


def init_db():
    with app.app_context():
        db.create_all()
        for modelo in (Venta, MovCaja, Compra):
            ensure_column(modelo.__tablename__, "usuario", "VARCHAR(60)")
        if not Producto.query.first():  # datos de ejemplo la primera vez
            for i, (n, p, pm, pb, c, st) in enumerate([
                ("Arroz Costeño 5kg", 31, 29.5, 28, 25.5, 60), ("Aceite Primor 1L", 8.5, 7.8, 7.5, 6.4, 60),
                ("Leche Gloria 400g", 4.8, 4.4, 4.2, 3.5, 144), ("Atún Florida 170g", 5.5, 5, 4.7, 3.9, 24)]):
                db.session.add(Producto(codigo=str(7751001 + i), nombre=n, precio=p, precio_mayor=pm,
                                        precio_bulto=pb, costo=c, stock=st, stock_min=20))
            db.session.add(Cliente(nombre="Tienda Rosita", doc="10123456789", desc_pct=0))
            db.session.commit()


init_db()

if __name__ == "__main__":
    # host 0.0.0.0 => el celular entra por http://IP-DE-TU-PC:5000 (misma WiFi)
    app.run(host="0.0.0.0", port=5000, debug=False)
