"""
index.py — Simulador AES-128 (Blueprint de Flask).

Sirve la página en /aes con diseño RESPONSIVE (escritorio y teléfono) y
expone el endpoint POST /api/aes que ejecuta AES-128 (ECB + PKCS#7) y
devuelve la traza completa con la explicación narrada de cada paso,
generada por el núcleo (aes_core.py) de este programa.

Sigue el mismo patrón que euclides_extendido/index.py y
euclides_estandar/index.py: Vercel solo detecta UNA función Flask por
proyecto (el entrypoint en api/index.py), así que este módulo no crea
su propia app: define un Blueprint que api/index.py importa y registra.
Es independiente en cuanto a lógica de negocio; lo único externo que
usa es la navbar compartida (../navbar.py).
"""
from __future__ import annotations

import os
import sys

# Permite importar aes_core tanto en local como en el bundle de Vercel
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Blueprint, jsonify, render_template_string, request

from aes_core import run_aes

# La navbar es compartida e independiente de este programa: solo se
# invoca render_navbar/NAVBAR_CSS, sin acoplarse a su implementación.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from navbar import NAVBAR_CSS, render_navbar  # noqa: E402

bp = Blueprint("aes", __name__)

# ---------------------------------------------------------------------------
# Página única (HTML + CSS responsive + JS del modo interactivo)
# ---------------------------------------------------------------------------

PAGE = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Simulador AES · Advanced Encryption Standard</title>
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
    outline: none; font-family: inherit;
  }
  .field .hint { font-size: 11.5px; color: var(--muted); margin-top: 4px; }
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
                  margin: 10px 0 16px; word-break: break-word; }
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
          min-width: 620px; }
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
  td.state { text-align: left; font-family: "Courier New", monospace;
             font-size: 11.5px; white-space: nowrap; }
  tbody tr:nth-child(even) { background: var(--row-alt); }
  tr.row-init   { background: #EFF6FF !important; }
  tr.row-result { background: #F0FDFA !important; }
  tr.row-result td.state { color: var(--green); font-weight: 700; }
  tr.current td { border-bottom: 2px solid var(--blue); }
  .count { color: var(--muted); font-size: 12px; }

  /* ── Resultados: badges + round keys ── */
  #results { display: none; background: #F8FAFC; }
  .badges { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
  .badge { padding: 12px 16px; border: 1px solid var(--border); }
  .badge .k { font-size: 10px; letter-spacing: 1px; text-transform: uppercase;
              color: var(--text-2); font-weight: 600; }
  .badge .v { font-size: 14px; font-weight: 700; margin-top: 4px;
              word-break: break-all; white-space: pre-line;
              font-family: "Courier New", monospace; }
  .badge.cipher { background: rgba(37,99,235,0.05);
                  border-color: rgba(37,99,235,0.2); }
  .badge.cipher .v { color: var(--blue); }
  .badge.mode   { background: rgba(124,58,237,0.05);
                  border-color: rgba(124,58,237,0.2); }
  .badge.mode .v { color: var(--purple); font-family: inherit; font-size: 13px; }
  .badge.meta   { background: rgba(22,163,74,0.05);
                  border-color: rgba(22,163,74,0.2); }
  .badge.meta .v { color: var(--green); font-family: inherit; font-size: 13px; }
  .roundkeys {
    margin-top: 16px; display: flex; flex-direction: column; gap: 4px;
    max-height: 180px; overflow-y: auto; font-family: "Courier New", monospace;
    font-size: 11.5px; color: var(--text-2); background: var(--row-alt);
    padding: 10px 12px; border: 1px solid var(--border);
  }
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
    <h1>Simulador AES</h1>
    <p>AES-128 · Modo ECB + relleno PKCS#7 · Cifrado paso a paso</p>
  </header>
  <div class="divider"></div>

  <!-- Entradas -->
  <section class="card">
    <h2>Parámetros de Entrada</h2>
    <div class="fields">
      <div class="field">
        <label for="plaintext">Texto plano</label>
        <input id="plaintext" type="text" placeholder="Ej: Hola Mundo" autocomplete="off">
        <div class="hint">Se cifra en bloques de 16 bytes (UTF-8), con relleno PKCS#7.</div>
      </div>
      <div class="field">
        <label for="key">Clave (16 caracteres)</label>
        <input id="key" type="text" placeholder="Ej: 1234567890abcdef" autocomplete="off">
        <div class="hint">AES-128 requiere exactamente 16 bytes de clave.</div>
      </div>
    </div>
    <div id="error" class="error"></div>
    <div class="actions">
      <button class="btn-clear" id="btn-clear">Limpiar</button>
      <button class="btn-calc" id="btn-calc">Cifrar con AES</button>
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
          <tr><th>i</th><th>Bloque</th><th>Ronda</th>
              <th>Etapa</th><th>Estado (matriz 4×4 hex)</th></tr>
        </thead>
        <tbody id="tbody"></tbody>
      </table>
    </div>
  </section>

  <!-- Resultados -->
  <section class="card" id="results">
    <div class="head">
      <h2>Resultados Finales</h2>
      <span class="tag" id="cipher-tag"></span>
    </div>
    <div class="badges">
      <div class="badge cipher"><div class="k">Texto Cifrado (HEX)</div>
        <div class="v" id="v-cipher">—</div></div>
      <div class="badge mode"><div class="k">Modo</div>
        <div class="v" id="v-mode">—</div></div>
      <div class="badge meta"><div class="k">Bloques / Relleno</div>
        <div class="v" id="v-meta">—</div></div>
    </div>
    <div class="roundkeys" id="roundkeys"></div>
    <div id="conclusion"></div>
  </section>
</div>

<script>
(function () {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const elPlain = $("plaintext"), elKey = $("key"), elErr = $("error");

  const STAGE_LABELS = {
    key_schedule: "Expansión de clave",
    input: "Entrada del bloque",
    add_round_key: "AddRoundKey",
    sub_bytes: "SubBytes",
    shift_rows: "ShiftRows",
    mix_columns: "MixColumns",
    final_add_round_key: "AddRoundKey (final)",
    ciphertext: "Bloque cifrado",
  };

  // Estado del modo interactivo
  let data = null;      // respuesta del servidor (traza + resultados)
  let revealed = 0;     // filas de la traza ya reveladas

  function showError(msg, info = false) {
    elErr.textContent = msg;
    elErr.className = "error show" + (info ? " info" : "");
  }
  function clearError() {
    elErr.className = "error";
    elPlain.classList.remove("invalid");
    elKey.classList.remove("invalid");
  }

  // ── Validación en cliente (espejo de la validación del servidor) ──
  function validate() {
    clearError();
    const plaintext = elPlain.value, key = elKey.value;
    if (!plaintext || !key) {
      showError("Ambos campos son obligatorios. Ingresa el texto plano y la clave.");
      return null;
    }
    if (key.length !== 16) {
      showError(
        `La clave debe tener exactamente 16 caracteres (tiene ${key.length}). ` +
        "AES-128 requiere 16 bytes de clave."
      );
      elKey.classList.add("invalid");
      return null;
    }
    return { plaintext, key };
  }

  // ── Cálculo: pide la traza narrada al servidor ──
  async function calculate() {
    const vals = validate();
    if (!vals) return;
    try {
      const res = await fetch("/api/aes", {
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

  function makeRow(step) {
    const tr = document.createElement("tr");
    if (step.stage === "key_schedule") tr.className = "row-init";
    else if (step.stage === "ciphertext") tr.className = "row-result";
    const block = step.block === null ? "—" : step.block;
    const round = step.round_index === null ? "—" : step.round_index;
    const stageLabel = STAGE_LABELS[step.stage] || step.stage;
    tr.innerHTML =
      `<td>${step.i}</td><td>${block}</td><td>${round}</td>` +
      `<td>${stageLabel}</td><td class="state">${step.state}</td>`;
    return tr;
  }

  function refresh() {
    const total = data.steps.length;
    const current = data.steps[revealed - 1];
    $("explain-text").textContent = current.explanation;
    $("progress").textContent = `Paso ${revealed} de ${total}`;
    $("count").textContent = `${revealed}/${total} filas de la traza`;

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
    $("tbody").appendChild(makeRow(data.steps[revealed]));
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
      $("tbody").appendChild(makeRow(data.steps[revealed]));
      revealed++;
    }
    refresh();
  }

  // ── Resultados finales + conclusión narrada ──
  function renderResults() {
    $("results").style.display = "block";
    $("v-cipher").textContent = data.ciphertext_hex;
    $("cipher-tag").textContent = `${data.block_count} bloque(s) cifrado(s)`;
    $("v-mode").textContent = data.mode;
    $("v-meta").textContent =
      `${data.block_count} bloque(s) · ${data.padding_bytes} byte(s) de relleno`;

    $("roundkeys").innerHTML = data.round_keys
      .map((rk, idx) => `<div>Round key ${idx}: ${rk}</div>`)
      .join("");

    $("conclusion").innerHTML =
      data.conclusion.map((p) => `<p>${p}</p>`).join("");
    $("results").scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function clearAll() {
    elPlain.value = ""; elKey.value = "";
    clearError();
    data = null; revealed = 0;
    $("tbody").innerHTML = "";
    $("explain").style.display = "none";
    $("trace").style.display = "none";
    $("results").style.display = "none";
    elPlain.focus();
  }

  // ── Eventos ──
  $("btn-calc").addEventListener("click", calculate);
  $("btn-clear").addEventListener("click", clearAll);
  $("btn-prev").addEventListener("click", prevStep);
  $("btn-next").addEventListener("click", nextStep);
  $("btn-all").addEventListener("click", revealAll);
  [elPlain, elKey].forEach((el) => {
    el.addEventListener("keydown", (e) => { if (e.key === "Enter") calculate(); });
    el.addEventListener("input", clearError);
  });
})();
</script>
</body>
</html>
"""


@bp.get("/aes")
def home() -> str:
    """Sirve la página del simulador AES con la navbar inyectada."""
    return render_template_string(
        PAGE.replace("__NAVBAR__", render_navbar("aes"))
    )


@bp.post("/api/aes")
def api_aes():
    """
    Ejecuta AES-128 y devuelve la traza narrada en JSON.

    Cuerpo esperado: {"plaintext": <str>, "key": <str>}
    """
    payload = request.get_json(silent=True) or {}
    plaintext = payload.get("plaintext")
    key = payload.get("key")

    if not isinstance(plaintext, str) or not isinstance(key, str):
        return jsonify(error="plaintext y key deben ser cadenas de texto."), 400
    if not plaintext or not key:
        return jsonify(error="Ambos campos son obligatorios."), 400
    if len(plaintext.encode("utf-8")) > 500:
        return jsonify(error="El texto plano es demasiado largo para el simulador (máx. 500 bytes)."), 400

    try:
        result = run_aes(plaintext, key)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400

    return jsonify(
        steps=[
            {
                "i": s.i,
                "block": s.block,
                "round_index": s.round_index,
                "stage": s.stage,
                "state": s.state,
                "explanation": s.explanation,
            }
            for s in result.steps
        ],
        plaintext=result.plaintext,
        key=result.key,
        ciphertext_hex=result.ciphertext_hex,
        block_count=result.block_count,
        padding_bytes=result.padding_bytes,
        mode=result.mode,
        round_keys=result.round_keys,
        conclusion=result.conclusion,
    )
