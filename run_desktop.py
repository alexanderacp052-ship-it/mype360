"""Abre MYPE360 como ventana de escritorio (pywebview). Doble clic o: python run_desktop.py"""
import threading
import webview
from app import app

threading.Thread(target=lambda: app.run(port=5055, debug=False, use_reloader=False), daemon=True).start()
webview.create_window("MYPE360", "http://127.0.0.1:5055", width=1200, height=800)
webview.start()
