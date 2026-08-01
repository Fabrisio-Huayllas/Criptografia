"""
index.py — Simulador EEA (Blueprint de Flask), montado por api/index.py.

Sirve una página única con diseño RESPONSIVE (escritorio y teléfono) y
expone el endpoint POST /api/eea que ejecuta el Algoritmo de Euclides
Extendido y devuelve la traza completa con la explicación narrada de
cada paso, generada por el mismo núcleo (eea_core) que usa la app de
escritorio.

Vercel solo detecta UNA función Flask por proyecto (el entrypoint en
api/index.py), así que este módulo no crea su propia app: define un
Blueprint que api/index.py importa y registra. Sigue siendo independiente
en cuanto a lógica de negocio (no conoce a los otros programas); lo
único externo que usa es la navbar compartida (../navbar.py).
"""
from __future__ import annotations

import os
import sys

# Permite importar eea_core tanto en local como en el bundle de Vercel
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Blueprint, jsonify, render_template_string, request

from eea_core import run_eea

# La navbar es compartida e independiente de este programa: solo se
# invoca render_navbar/NAVBAR_CSS, sin acoplarse a su implementación.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from navbar import NAVBAR_CSS, render_navbar  # noqa: E402

bp = Blueprint("euclides_extendido", __name__)

# ---------------------------------------------------------------------------
# Página única (HTML + CSS responsive + JS del modo interactivo)
# ---------------------------------------------------------------------------

PAGE = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Simulador EEA · Algoritmo de Euclides Extendido</title>
<style>
  :root {
    --bg: #F4F6F8;         --panel: #FFFFFF;      --border: #E2E8F0;
    --blue: #2563EB;       --blue-dark: #1D4ED8;  --purple: #7C3AED;
    --green: #16A34A;      --red: #DC2626;        --orange: #D97706;
    --text: #1F2937;       --text-2: #4B5563;     --muted: #9CA3AF;
    --row-alt: #F9FAFB;    --explain-bg: #FFFBEB; --explain-bd: #FDE68A;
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

  .card {
    background: var(--panel); border: 1px solid var(--border);
    padding: 20px 22px; margin-bottom: 20px;
  }
  .card h2 { font-size: 15px; margin-bottom: 12px; }
  .card .head { display: flex; justify-content: space-between;
                align-items: baseline; flex-wrap: wrap; gap: 6px; }
  .tag { font-size: 12px; font-weight: 700; }

  /* ── Entradas: 2 columnas en escritorio, 1 en teléfono ── */
  .fields { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .field label { display: block; font-size: 13px; color: var(--text-2);
                 font-weight: 500; margin-bottom: 6px; }
  .field input {
    width: 100%; padding: 12px 14px; font-size: 16px; font-weight: 600;
    border: 1px solid var(--border); background: #FFF; color: var(--text);
    outline: none;
  }
  .field input:focus { border-color: var(--blue); }
  .field input.invalid { border-color: var(--red);
                         background: rgba(220,38,38,0.02); }

  .error {
    display: none; margin-top: 14px; padding: 8px 12px; font-size: 13px;
    color: var(--red); background: rgba(220,38,38,0.08);
    border: 1px solid rgba(220,38,38,0.15);
  }
  .error.info { color: var(--orange); background: rgba(217,119,6,0.08);
                border-color: rgba(217,119,6,0.15); }
  .error.show { display: block; }

  .actions { display: flex; margin-top: 16px; }
  button { cursor: pointer; font-family: inherit; }
  .btn-clear {
    flex: 1; padding: 12px 24px; font-size: 14px; background: transparent;
    color: var(--text-2); border: 1px solid var(--border); border-right: none;
  }
  .btn-clear:hover { background: var(--row-alt); color: var(--text); }
  .btn-calc {
    flex: 1; padding: 12px 32px; font-size: 14px; font-weight: 600;
    background: var(--blue); color: #FFF; border: 1px solid var(--blue);
  }
  .btn-calc:hover { background: var(--blue-dark); }

  /* ── Panel de explicación paso a paso ── */
  #explain { display: none; background: var(--explain-bg);
             border-color: var(--explain-bd); }
  #explain .progress { color: var(--orange); font-weight: 700; font-size: 12px; }
  #explain-text { font-size: 13.5px; line-height: 1.65; color: var(--text);
                  margin: 10px 0 16px; }
  .nav { display: flex; gap: 10px; }
  .nav button { flex: 1; padding: 10px 8px; font-size: 13px; font-weight: 600; }
  .btn-step { background: var(--panel); color: var(--text);
              border: 1px solid var(--border); }
  .btn-step:hover:not(:disabled) { border-color: var(--blue); color: var(--blue); }
  .btn-step-primary { background: var(--blue); color: #FFF;
                      border: 1px solid var(--blue); }
  .btn-step-primary:hover:not(:disabled) { background: var(--blue-dark); }
  .nav button:disabled { background: var(--row-alt); color: var(--muted);
                         border-color: var(--border); cursor: default; }

  /* ── Tabla de traza (scroll horizontal en pantallas angostas) ── */
  #trace { display: none; }
  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 13px;
          min-width: 520px; }
  th {
    background: #F3F4F6; color: var(--text-2); font-size: 12px;
    padding: 10px 12px; border-bottom: 1.5px solid var(--border);
    border-right: 1px solid var(--border); text-align: center;
  }
  th:last-child { border-right: none; }
  td { padding: 9px 12px; text-align: center;
       border-bottom: 1px solid var(--border);
       border-right: 1px solid var(--border); }
  td:last-child { border-right: none; }
  tbody tr:nth-child(even) { background: var(--row-alt); }
  tr.row-init   { background: #EFF6FF !important; }
  tr.row-result { background: #F0FDFA !important; }
  tr.row-result td.res { color: var(--green); font-weight: 700; }
  tr.row-stop   { background: #FEF2F2 !important; color: var(--muted); }
  tr.current td { border-bottom: 2px solid var(--blue); }
  .count { color: var(--muted); font-size: 12px; }

  /* ── Resultados: 3 badges en escritorio, apilados en teléfono ── */
  #results { display: none; background: #F8FAFC; }
  .badges { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
  .badge { padding: 12px 16px; border: 1px solid var(--border); }
  .badge .k { font-size: 10px; letter-spacing: 1px; text-transform: uppercase;
              color: var(--text-2); font-weight: 600; }
  .badge .v { font-size: 16px; font-weight: 700; margin-top: 4px;
              word-break: break-word; white-space: pre-line; }
  .badge.gcd    { background: rgba(22,163,74,0.05);
                  border-color: rgba(22,163,74,0.2); }
  .badge.gcd .v { color: var(--green); }
  .badge.bez    { background: rgba(124,58,237,0.05);
                  border-color: rgba(124,58,237,0.2); }
  .badge.bez .v { color: var(--purple); }
  .badge.inv    { background: rgba(37,99,235,0.05);
                  border-color: rgba(37,99,235,0.2); }
  .badge.inv .v { color: var(--blue); }
  .badge.inv.noexist { background: rgba(220,38,38,0.05);
                       border-color: rgba(220,38,38,0.2); }
  .badge.inv.noexist .v { color: var(--red); }
  #conclusion { margin-top: 16px; font-size: 13px; color: var(--text-2);
                line-height: 1.65; }
  #conclusion p + p { margin-top: 10px; }

  /* ── Ajustes para teléfono ── */
  @media (max-width: 640px) {
    .wrap { padding: 20px 10px 40px; }
    header h1 { font-size: 22px; }
    .fields { grid-template-columns: 1fr; }
    .badges { grid-template-columns: 1fr; }
    .nav { flex-direction: column; }
    .card { padding: 16px 14px; }
    table { font-size: 12px; }
    td, th { padding: 8px 8px; }
  }
</style>
</head>
<body>
__NAVBAR__
<div class="wrap">
  <header>
    <h1>Simulador EEA</h1>
    <p>Algoritmo de Euclides Extendido · Modo interactivo paso a paso</p>
  </header>
  <div class="divider"></div>

  <!-- Entradas -->
  <section class="card">
    <h2>Parámetros de Entrada</h2>
    <div class="fields">
      <div class="field">
        <label for="r0">r₀ &nbsp;(Módulo / Φ(n) en RSA)</label>
        <input id="r0" inputmode="numeric" placeholder="Ej: 26" autocomplete="off">
      </div>
      <div class="field">
        <label for="r1">r₁ &nbsp;(Valor a invertir / exponente e)</label>
        <input id="r1" inputmode="numeric" placeholder="Ej: 11" autocomplete="off">
      </div>
    </div>
    <div id="error" class="error"></div>
    <div class="actions">
      <button class="btn-clear" id="btn-clear">Limpiar</button>
      <button class="btn-calc" id="btn-calc">Calcular EEA</button>
    </div>
  </section>

  <!-- Explicación del paso -->
  <section class="card" id="explain">
    <div class="head">
      <h2>Explicación del Paso</h2>
      <span class="progress" id="progress"></span>
    </div>
    <div id="explain-text"></div>
    <div class="nav">
      <button class="btn-step" id="btn-prev">◀ Anterior</button>
      <button class="btn-step-primary" id="btn-next">Siguiente paso ▶</button>
      <button class="btn-step" id="btn-all">Ver todo ⏭</button>
    </div>
  </section>

  <!-- Traza -->
  <section class="card" id="trace">
    <div class="head">
      <h2>Traza Iterativa del Algoritmo</h2>
      <span class="count" id="count"></span>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>i</th><th>Residuo rᵢ</th><th>Cociente qᵢ₋₁</th>
              <th>Coeficiente sᵢ</th><th>Coeficiente tᵢ</th></tr>
        </thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>
  </section>

  <!-- Resultados -->
  <section class="card" id="results">
    <div class="head">
      <h2>Resultados Finales</h2>
      <span class="tag" id="gcd-tag"></span>
    </div>
    <div class="badges">
      <div class="badge gcd"><div class="k">MCD / GCD</div>
        <div class="v" id="v-gcd">—</div></div>
      <div class="badge bez"><div class="k">Identidad de Bézout</div>
        <div class="v" id="v-bez">—</div></div>
      <div class="badge inv" id="badge-inv"><div class="k">Inverso Modular r₁⁻¹ mod r₀</div>
        <div class="v" id="v-inv">—</div></div>
    </div>
    <div id="conclusion"></div>
  </section>
</div>

<script>
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const elR0 = $("r0"), elR1 = $("r1"), elErr = $("error");

  // Estado del modo interactivo
  let data = null;      // respuesta del servidor (traza + resultados)
  let revealed = 0;     // filas de la traza ya reveladas

  function showError(msg, info = false) {
    elErr.textContent = msg;
    elErr.className = "error show" + (info ? " info" : "");
  }
  function clearError() {
    elErr.className = "error";
    elR0.classList.remove("invalid");
    elR1.classList.remove("invalid");
  }

  // ── Validación en cliente (espejo de la validación del servidor) ──
  function validate() {
    clearError();
    const t0 = elR0.value.trim(), t1 = elR1.value.trim();
    if (!t0 || !t1) {
      showError("Ambos campos son obligatorios. Por favor, ingresa r₀ y r₁.");
      return null;
    }
    if (!/^\d+$/.test(t0)) {
      showError(`El valor de r₀ ("${t0}") no es un entero válido. Ingresa solo dígitos.`);
      elR0.classList.add("invalid"); return null;
    }
    if (!/^\d+$/.test(t1)) {
      showError(`El valor de r₁ ("${t1}") no es un entero válido. Ingresa solo dígitos.`);
      elR1.classList.add("invalid"); return null;
    }
    const r0 = parseInt(t0, 10), r1 = parseInt(t1, 10);
    if (r0 <= 0 || r1 <= 0) {
      showError("Ambos valores deben ser enteros estrictamente positivos (> 0).");
      if (r0 <= 0) elR0.classList.add("invalid");
      if (r1 <= 0) elR1.classList.add("invalid");
      return null;
    }
    if (r0 === r1) {
      showError("r₀ y r₁ no pueden ser iguales. El algoritmo requiere dos valores distintos.");
      return null;
    }
    if (r0 < r1) {
      showError(`Los valores se intercambiarán automáticamente: r₀ = ${r1}, r₁ = ${r0} (se requiere r₀ > r₁).`, true);
    }
    return { r0, r1 };
  }

  // ── Cálculo: pide la traza narrada al servidor ──
  async function calculate() {
    const vals = validate();
    if (!vals) return;
    try {
      const res = await fetch("/api/eea", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(vals),
      });
      const json = await res.json();
      if (!res.ok) { showError(json.error || "Error en el servidor."); return; }
      data = json;
      startInteractive();
    } catch (e) {
      showError("No se pudo contactar al servidor: " + e.message);
    }
  }

  // ── Modo interactivo paso a paso ──
  function startInteractive() {
    revealed = 0;
    $("tbody").innerHTML = "";
    $("explain").style.display = "block";
    $("trace").style.display = "block";
    $("results").style.display = "none";
    nextStep(); // revela la primera fila de inmediato
  }

  function makeRow(step, idx) {
    const tr = document.createElement("tr");
    const isResult = idx === data.steps.length - 2;
    if (isResult) tr.className = "row-result";
    else if (step.kind === "stop") tr.className = "row-stop";
    else if (step.kind === "init") tr.className = "row-init";
    const q = step.q === null ? "—" : step.q;
    tr.innerHTML =
      `<td>${step.i}</td><td class="res">${step.r}</td><td>${q}</td>` +
      `<td>${step.s}</td><td>${step.t}</td>`;
    return tr;
  }

  function refresh() {
    const total = data.steps.length;
    const current = data.steps[revealed - 1];
    $("explain-text").textContent = current.explanation;
    $("progress").textContent = `Paso ${revealed} de ${total}`;
    $("count").textContent =
      `${revealed}/${total} filas · ${total - 2} iteraciones en total`;

    // Resaltar la fila actual
    const rows = $("tbody").children;
    for (let i = 0; i < rows.length; i++) rows[i].classList.remove("current");
    if (rows[revealed - 1]) rows[revealed - 1].classList.add("current");

    const done = revealed >= total;
    $("btn-prev").disabled = revealed <= 1;
    $("btn-next").disabled = done;
    $("btn-all").disabled = done;
    $("btn-next").textContent = done ? "Traza completa ✓" : "Siguiente paso ▶";

    // Los resultados solo aparecen al completar la traza
    if (done) renderResults(); else $("results").style.display = "none";
  }

  function nextStep() {
    if (!data || revealed >= data.steps.length) return;
    $("tbody").appendChild(makeRow(data.steps[revealed], revealed));
    revealed++;
    refresh();
  }

  function prevStep() {
    if (!data || revealed <= 1) return;
    $("tbody").lastElementChild.remove();
    revealed--;
    refresh();
  }

  function revealAll() {
    if (!data) return;
    while (revealed < data.steps.length) {
      $("tbody").appendChild(makeRow(data.steps[revealed], revealed));
      revealed++;
    }
    refresh();
  }

  // ── Resultados finales + conclusión narrada ──
  function renderResults() {
    $("results").style.display = "block";
    $("v-gcd").textContent = data.gcd;
    const tag = $("gcd-tag");
    tag.textContent = data.gcd === 1
      ? "Son primos relativos"
      : `MCD = ${data.gcd} (no son primos relativos)`;
    tag.style.color = data.gcd === 1 ? "var(--green)" : "var(--orange)";
    $("v-bez").textContent = data.bezout_equation;

    const badgeInv = $("badge-inv");
    if (data.inverse_exists) {
      badgeInv.classList.remove("noexist");
      $("v-inv").textContent =
        `${data.r1}⁻¹ ≡ ${data.modular_inverse} (mod ${data.r0})\n` +
        `Verificación: ${data.r1} × ${data.modular_inverse} mod ${data.r0} = ` +
        `${(data.r1 * data.modular_inverse) % data.r0}`;
    } else {
      badgeInv.classList.add("noexist");
      $("v-inv").textContent = "No existe";
    }
    $("conclusion").innerHTML =
      data.conclusion.map((p) => `<p>${p}</p>`).join("");
    $("results").scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function clearAll() {
    elR0.value = ""; elR1.value = "";
    clearError();
    data = null; revealed = 0;
    $("tbody").innerHTML = "";
    $("explain").style.display = "none";
    $("trace").style.display = "none";
    $("results").style.display = "none";
    elR0.focus();
  }

  // ── Eventos ──
  $("btn-calc").addEventListener("click", calculate);
  $("btn-clear").addEventListener("click", clearAll);
  $("btn-prev").addEventListener("click", prevStep);
  $("btn-next").addEventListener("click", nextStep);
  $("btn-all").addEventListener("click", revealAll);
  [elR0, elR1].forEach((el) => {
    el.addEventListener("keydown", (e) => { if (e.key === "Enter") calculate(); });
    el.addEventListener("input", clearError);
  });
})();
</script>
</body>
</html>
"""


@bp.get("/euclides-extendido")
def home() -> str:
    """Sirve la página del simulador EEA con la navbar inyectada."""
    return render_template_string(
        PAGE.replace("__NAVBAR__", render_navbar("euclides_extendido"))
    )


@bp.post("/api/eea")
def api_eea():
    """
    Ejecuta el EEA y devuelve la traza narrada en JSON.

    Cuerpo esperado: {"r0": <int>, "r1": <int>}
    """
    payload = request.get_json(silent=True) or {}
    r0, r1 = payload.get("r0"), payload.get("r1")

    # ── Validación en servidor (nunca confiar solo en el cliente) ──
    if (not isinstance(r0, int) or not isinstance(r1, int)
            or isinstance(r0, bool) or isinstance(r1, bool)):
        return jsonify(error="r0 y r1 deben ser enteros."), 400
    if r0 <= 0 or r1 <= 0:
        return jsonify(error="Ambos valores deben ser estrictamente positivos."), 400
    if r0 == r1:
        return jsonify(error="r0 y r1 no pueden ser iguales."), 400
    if max(r0, r1) > 10**9:
        return jsonify(error="Valores demasiado grandes para el simulador (máx. 10⁹)."), 400

    result = run_eea(r0, r1)
    return jsonify(
        steps=[
            {"i": s.i, "r": s.r, "q": s.q, "s": s.s, "t": s.t,
             "kind": s.kind, "explanation": s.explanation}
            for s in result.steps
        ],
        gcd=result.gcd,
        s=result.s,
        t=result.t,
        r0=result.r0,
        r1=result.r1,
        swapped=result.swapped,
        inverse_exists=result.inverse_exists,
        modular_inverse=result.modular_inverse,
        bezout_equation=result.bezout_equation,
        conclusion=result.conclusion,
    )
