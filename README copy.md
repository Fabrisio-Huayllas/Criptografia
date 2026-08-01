# Cripto Simuladores — Versión Web (Flask + Vercel)

Sitio web responsive (escritorio y teléfono) con varios simuladores
educativos de criptografía. Vercel solo reconoce **una** función Flask
por proyecto (el entrypoint en `api/index.py`), así que esa es la única
app Flask real: registra un Blueprint de Flask por cada simulador. Cada
programa sigue viviendo en su propia carpeta bajo `api/` con su propia
lógica (rutas, HTML, validaciones, núcleo de cálculo); lo único
compartido es `api/navbar.py` (HTML/CSS de la barra de navegación).

```
api/
├── index.py              ← Única app Flask real: registra los Blueprints + página de inicio ("/")
├── navbar.py             ← Navbar compartida (HTML/CSS), sin lógica de ningún programa
├── euclides_extendido/   ← Simulador EEA (disponible)
│   ├── index.py          ← Blueprint: GET /euclides-extendido + POST /api/eea
│   └── eea_core.py       ← Núcleo EEA (idéntico al de la app de escritorio)
├── euclides/             ← Simulador de Euclides clásico (en construcción, aparte)
└── aes/                  ← Simulador AES (en construcción, aparte)
```

Cuando `euclides/` y `aes/` estén listos, cada uno solo necesita su
propio `index.py` con un Blueprint (mismo patrón que
`euclides_extendido/index.py`) y una línea en `api/index.py` para
registrarlo con `app.register_blueprint(...)`. `vercel.json` no cambia.

Si se modifica `eea_core.py` (raíz del proyecto), replicar el cambio en
`api/euclides_extendido/eea_core.py` (deben ser idénticos).

## Ejecución local

```bash
pip install -r requirements.txt
python api/index.py
# Abrir http://127.0.0.1:5000
```

## Despliegue en Vercel

Ver la guía completa en [DESPLIEGUE_VERCEL.md](DESPLIEGUE_VERCEL.md).
