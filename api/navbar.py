"""
navbar.py — Barra de navegación compartida entre los simuladores.

Vive fuera de las carpetas de cada programa (euclides_extendido, euclides,
aes) a propósito: expone únicamente HTML/CSS reutilizable y una función
para inyectarlos en cualquier página. Ningún programa depende de los
otros ni de cómo está implementada la navbar internamente — solo llaman
a `render_navbar(active)` e incluyen `NAVBAR_CSS` en su <style>.

Usa las mismas variables de color (--bg, --panel, --border, --blue, etc.)
definidas en el :root de cada página para verse consistente en todo el
sitio, sin acoplarse al resto de los estilos de cada programa.
"""
from __future__ import annotations

# Enlaces de la barra: (etiqueta, ruta, slug para marcar el enlace activo)
NAV_LINKS: list[tuple[str, str, str]] = [
    ("Euclides Extendido", "/euclides-extendido", "euclides_extendido"),
    ("Euclides", "/euclides", "euclides"),
    ("AES", "/aes", "aes"),
]

NAVBAR_CSS = r"""
  .navbar {
    background: var(--panel); border-bottom: 1px solid var(--border);
    position: sticky; top: 0; z-index: 100;
  }
  .navbar-inner {
    max-width: 960px; margin: 0 auto; padding: 0 16px;
    display: flex; align-items: center; gap: 2px; height: 52px;
    overflow-x: auto;
  }
  .navbar-brand {
    font-weight: 700; font-size: 14px; color: var(--text);
    margin-right: 14px; white-space: nowrap; text-decoration: none;
  }
  .navbar-links { display: flex; gap: 2px; }
  .navbar a.nav-link {
    display: inline-block; padding: 8px 14px; font-size: 13px;
    font-weight: 600; color: var(--text-2); text-decoration: none;
    white-space: nowrap; border-bottom: 2px solid transparent;
  }
  .navbar a.nav-link:hover { color: var(--blue); }
  .navbar a.nav-link.active { color: var(--blue); border-bottom-color: var(--blue); }
  @media (max-width: 640px) {
    .navbar-inner { justify-content: flex-start; }
  }
"""


def render_navbar(active: str | None) -> str:
    """Genera el HTML de la navbar, resaltando el enlace cuyo slug == active."""
    links_html = "\n".join(
        f'<a class="nav-link{" active" if slug == active else ""}" '
        f'href="{href}">{label}</a>'
        for label, href, slug in NAV_LINKS
    )
    return (
        '<nav class="navbar"><div class="navbar-inner">'
        '<a class="navbar-brand" href="/">Cripto Simuladores</a>'
        f'<div class="navbar-links">{links_html}</div>'
        "</div></nav>"
    )
