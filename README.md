# MYPE360

Sistema web de gestión de **ventas, compras y caja** para una distribuidora. Funciona en computadora y en celular desde el navegador, y corre en **Linux** y Windows.

Curso: Formulación y Evaluación de Proyectos · Versión v3

## Qué hace
- **Inventario** con precio por unidad, por mayor y por bulto, stock y stock mínimo.
- **Ventas (punto de venta)** con boleta, factura y nota de venta (serie, correlativo e IGV 18 % desglosado), imprimibles o en PDF.
- **Pagos** en efectivo, Yape, Plin, tarjeta y transferencia, con pago dividido; **fiado** con abonos, vencimiento y mora.
- **Compras a proveedores** que suben el stock y registran la deuda.
- **Caja de efectivo** con ingresos, egresos y cierre con diferencia.
- **Usuarios y roles** (Dueño y Vendedor) con contraseñas cifradas; cada operación guarda quién la hizo.
- **Panel de inicio** con ventas del día, cobros por método, por cobrar, deuda a proveedores, stock crítico y gráfico de 7 días.

## Tecnologías
Python 3 · Flask · Flask-SQLAlchemy · PyMySQL · MySQL/MariaDB (o SQLite para pruebas) · HTML, CSS y JavaScript.

## Instalación rápida (Linux, Ubuntu/Debian)
```bash
sudo apt update && sudo apt install -y python3 python3-venv python3-pip git
git clone https://github.com/alexanderacp052-ship-it/mype360.git
cd mype360
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```
Abrir `http://127.0.0.1:5000`. La primera vez pide crear la cuenta del **Dueño**. Para abrirlo desde el celular: `hostname -I` para ver la IP, `sudo ufw allow 5000/tcp` si el cortafuegos está activo, y en el celular `http://IP:5000`.

### Windows
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python app.py
```

## Configuración
Todo se ajusta en el archivo `.env` (copia de `.env.example`): base de datos (`DATABASE_URL`), clave secreta, datos del negocio y registro abierto. Con MySQL: `DATABASE_URL=mysql+pymysql://USUARIO:CLAVE@localhost:3306/mype360?charset=utf8mb4`. Las tablas se crean solas al iniciar.

## Documentación
En la carpeta [`docs/`](docs/):
- `Manual_de_Instalacion.docx`
- `Manual_de_Configuracion.docx`
- `Manual_de_Uso.docx`

## Estructura
| Ruta | Contenido |
|---|---|
| `app.py` | Modelos, rutas y reglas de negocio |
| `templates/` | Pantallas HTML |
| `static/` | Estilos y manifiesto |
| `schema_mysql.sql` | Crea la base vacía en MySQL |
| `.env.example` | Plantilla de configuración |
| `docs/` | Manuales |

## Integrantes
Condori Pari Ronal Ivan · Quispe Huarcaya Rodrigo Jacinto · Herrera Condori Jhunior Eric · Coaquira Paccori Alexander · Ramos Flores Katerine Meiling

Docente: Gomez Apaza Roel Dante
