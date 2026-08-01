"""
index.py — Punto de entrada web (Flask), listo para Vercel.

Vercel detecta una sola función Flask por proyecto en este archivo
(api/index.py es el único entrypoint reconocido), por lo que esta es la
ÚNICA app Flask real: registra el Blueprint de cada simulador y sirve
la página de inicio. Cada programa sigue viviendo en su propia carpeta
bajo api/ con su propia lógica (rutas, HTML, validaciones); lo único
compartido entre ellos es la navbar (navbar.py), solo por estilo.
"""
from __future__ import annotations

import os
import sys

# Permite importar los paquetes hermanos (euclides_extendido,
# euclides_estandar, aes, navbar) tanto en local como en el bundle de
# Vercel.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template_string

from navbar import NAVBAR_CSS, render_navbar
from euclides_extendido.index import bp as euclides_extendido_bp
from euclides_estandar.index import bp as euclides_estandar_bp
from aes.index import bp as aes_bp

app = Flask(__name__)
app.register_blueprint(euclides_extendido_bp)
app.register_blueprint(euclides_estandar_bp)
app.register_blueprint(aes_bp)

# ---------------------------------------------------------------------------
# Página de inicio: presenta los simuladores disponibles
# ---------------------------------------------------------------------------

HOME_PAGE = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Cripto Simuladores</title>
<style>
  :root {
    --bg: #F4F6F8;         --panel: #FFFFFF;      --border: #E2E8F0;
    --blue: #2563EB;       --blue-dark: #1D4ED8;  --purple: #7C3AED;
    --green: #16A34A;      --red: #DC2626;        --orange: #D97706;
    --text: #1F2937;       --text-2: #4B5563;     --muted: #9CA3AF;
    --row-alt: #F9FAFB;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg); color: var(--text);
    font-family: Arial, Helvetica, sans-serif;
    border-top: 3px solid var(--blue);
    min-height: 100vh;
  }
""" + NAVBAR_CSS + r"""
  .wrap { max-width: 960px; margin: 0 auto; padding: 28px 16px 48px; }
  header h1 { font-size: 26px; letter-spacing: -0.5px; }
  header p  { color: var(--text-2); font-size: 13px; margin-top: 2px; }
  .divider { height: 1px; background: var(--border); margin: 18px 0; }

  .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
  .tool {
    display: block; background: var(--panel); border: 1px solid var(--border);
    padding: 22px 20px; text-decoration: none; color: var(--text);
  }
  .tool:hover { border-color: var(--blue); }
  .tool h2 { font-size: 15px; margin-bottom: 6px; }
  .tool p { font-size: 12.5px; color: var(--text-2); line-height: 1.5; }
  .tool .status {
    display: inline-block; margin-top: 10px; font-size: 11px;
    font-weight: 700; letter-spacing: 0.4px; text-transform: uppercase;
  }
  .tool .status.ready { color: var(--green); }
  .tool .status.wip { color: var(--orange); }

  @media (max-width: 640px) {
    .wrap { padding: 20px 10px 40px; }
    header h1 { font-size: 22px; }
    .grid { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
__NAVBAR__
<div class="wrap">
  <section class="grid">
    <a class="tool" href="/euclides-extendido">
      <h2>Euclides Extendido</h2>
    </a>
    <a class="tool" href="/euclides">
      <h2>Euclides</h2>
    </a>
    <a class="tool" href="/aes">
      <h2>AES</h2>
    </a>
  </section>
</div>
</body>
</html>
"""


@app.get("/")
def home() -> str:
    """Página de inicio con acceso a los simuladores disponibles."""
    return render_template_string(HOME_PAGE.replace("__NAVBAR__", render_navbar(None)))


if __name__ == "__main__":
    app.run(debug=True)
