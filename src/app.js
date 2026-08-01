(function attachApp(global) {
  const euclid = global.CryptoEdu.euclid;
  const aesOps = global.CryptoEdu.aes;
  const aesPed = global.CryptoEdu.aesPedagogical;

  // State state variables for pedagogical AES
  let pedActiveData = null; // Contains { blocks, roundKeys } or { blocks }
  let pedActiveBlockIndex = 0;
  let pedIsEncryptMode = true;

  // DOM Helpers
  function byId(id) {
    return document.getElementById(id);
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  // --- TAB SYSTEM SYSTEM ---
  const panels = [
    { btn: "btn-euclid", panel: "panel-euclid" },
    { btn: "btn-extended", panel: "panel-extended" },
    { btn: "btn-aes-ped", panel: "panel-aes-ped" },
    { btn: "btn-aes-ops", panel: "panel-aes-ops" },
    { btn: "btn-defense", panel: "panel-defense" }
  ];

  function initTabSystem() {
    panels.forEach(item => {
      const button = byId(item.btn);
      const panel = byId(item.panel);
      if (button && panel) {
        button.addEventListener("click", () => {
          // Remove active classes
          panels.forEach(p => {
            byId(p.btn).classList.remove("active");
            byId(p.panel).classList.remove("active");
          });
          // Add active class
          button.classList.add("active");
          panel.classList.add("active");
        });
      }
    });
  }

  // --- TAB 1: EUCLIDES (MCD) ---
  function formatGcdSteps(steps, a, b, gcdResult) {
    if (steps.length === 0) {
      return `
        <div class="proc-success">
          <p><strong>El MCD de (${a}, ${b}) es ${gcdResult}</strong></p>
          <p class="muted">Uno de los números es cero o divisor directo. No se requieren divisiones sucesivas.</p>
        </div>
      `;
    }

    let html = `
      <div class="proc-success">
        <p class="result-title">MCD(${escapeHtml(a)}, ${escapeHtml(b)}) = <strong>${gcdResult}</strong></p>
      </div>
      <h3>Ecuaciones de Divisiones Sucesivas:</h3>
      <div class="equations-timeline">
    `;

    steps.forEach((step, idx) => {
      const isLast = idx === steps.length - 1;
      html += `
        <div class="timeline-item ${isLast ? 'last-step' : ''}">
          <span class="step-num">${idx + 1}</span>
          <div class="step-eq">
            <code>${step.dividend.toString()} = <strong>${step.quotient.toString()}</strong> · ${step.divisor.toString()} + <span class="remainder-val">${step.remainder.toString()}</span></code>
          </div>
          <div class="step-explanation">
            Dividendo: <code>${step.dividend.toString()}</code>, 
            Divisor: <code>${step.divisor.toString()}</code>, 
            Cociente: <code>${step.quotient.toString()}</code>, 
            Resto: <strong class="highlight-r">${step.remainder.toString()}</strong>
          </div>
        </div>
      `;
    });

    html += `</div>`;

    // Standard table view as alternative
    html += `
      <h3 style="margin-top: 24px;">Tabla de Procedimiento Estándar:</h3>
      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>Paso</th>
              <th>Dividendo (a)</th>
              <th>Divisor (b)</th>
              <th>Cociente (q)</th>
              <th>Resto (r)</th>
            </tr>
          </thead>
          <tbody>
            ${steps.map((step, index) => `
              <tr class="${step.remainder === 0n ? 'row-final' : ''}">
                <td>${index + 1}</td>
                <td><code>${step.dividend.toString()}</code></td>
                <td><code>${step.divisor.toString()}</code></td>
                <td><code>${step.quotient.toString()}</code></td>
                <td><code>${step.remainder.toString()}</code></td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    `;

    return html;
  }

  function runGcd() {
    const output = byId("gcd-result");
    try {
      const a = byId("gcd-a").value;
      const b = byId("gcd-b").value;
      const result = euclid.gcdEuclid(a, b);
      output.innerHTML = formatGcdSteps(result.steps, a, b, result.gcd.toString());
    } catch (error) {
      output.innerHTML = `
        <div class="alert alert-error">
          <strong>Error de entrada:</strong> ${escapeHtml(error.message)}
        </div>
      `;
    }
  }

  // --- TAB 2: EUCLIDES EXTENDIDO (BÉZOUT) ---
  function formatExtendedSteps(steps, a, b, result) {
    if (steps.length === 0) {
      return `
        <div class="proc-success">
          <p><strong>MCD(${a}, ${b}) = ${result.gcd.toString()}</strong></p>
          <p>Coeficientes: x = <code>${result.x.toString()}</code>, y = <code>${result.y.toString()}</code></p>
        </div>
      `;
    }

    let html = `
      <div class="proc-success">
        <p class="result-title">MCD(${escapeHtml(a)}, ${escapeHtml(b)}) = <strong>${result.gcd.toString()}</strong></p>
        <div class="equation-box">
          <p>Identidad de Bézout obtenida:</p>
          <div class="equation-formula">
            <code>${escapeHtml(euclid.formatLinearCombination(a, b, result.x, result.y))}</code>
          </div>
          <p class="muted">Donde x = <strong>${result.x.toString()}</strong>, y = <strong>${result.y.toString()}</strong></p>
        </div>
      </div>
      
      <h3>Paso a Paso del Algoritmo Extendido:</h3>
      <p class="table-instruction">Se calculan los residuos intermedios $r_i$ y los coeficientes de combinación lineal $s_i$ y $t_i$.</p>
      
      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>Paso</th>
              <th>q</th>
              <th>r previo</th>
              <th>r</th>
              <th>r sig</th>
              <th>s previo</th>
              <th>s</th>
              <th>s sig</th>
              <th>t previo</th>
              <th>t</th>
              <th>t sig</th>
            </tr>
          </thead>
          <tbody>
            ${steps.map((step, idx) => {
              const isLast = idx === steps.length - 1;
              return `
                <tr class="${isLast ? 'row-final' : ''}">
                  <td>${idx + 1}</td>
                  <td><code>${step.quotient.toString()}</code></td>
                  <td><code>${step.oldR.toString()}</code></td>
                  <td class="r-column"><code>${step.r.toString()}</code></td>
                  <td><code>${step.nextR.toString()}</code></td>
                  <td><code>${step.oldS.toString()}</code></td>
                  <td class="s-column"><code>${step.s.toString()}</code></td>
                  <td><code>${step.nextS.toString()}</code></td>
                  <td><code>${step.oldT.toString()}</code></td>
                  <td class="t-column"><code>${step.t.toString()}</code></td>
                  <td><code>${step.nextT.toString()}</code></td>
                </tr>
              `;
            }).join("")}
          </tbody>
        </table>
      </div>
      
      <div class="math-note">
        <p><strong>Nota de validación:</strong> Al terminar las iteraciones cuando $r = 0$, el residuo previo es el MCD: <code>${result.gcd.toString()}</code>. Los coeficientes previos de $s$ y $t$ son multiplicados por el signo de las entradas originales, dando los coeficientes definitivos: <code>x = ${result.x.toString()}</code> e <code>y = ${result.y.toString()}</code>.</p>
      </div>
    `;

    return html;
  }

  function runExtended() {
    const output = byId("extended-result");
    try {
      const a = byId("extended-a").value;
      const b = byId("extended-b").value;
      const calcInverse = byId("extended-calc-inverse").checked;

      if (calcInverse) {
        const result = euclid.modularInverse(a, b);
        if (!result.exists) {
          output.innerHTML = `
            <div class="alert alert-error">
              <strong>El inverso modular no existe:</strong> MCD(${escapeHtml(a)}, ${escapeHtml(b)}) = ${result.gcd.toString()} (deben ser coprimos, es decir, MCD = 1).
            </div>
            ${formatExtendedSteps(result.steps, a, b, { gcd: result.gcd, x: 0n, y: 0n, verification: 0n })}
          `;
        } else {
          output.innerHTML = `
            <div class="proc-success">
              <p class="result-title">Inverso modular: <strong>${escapeHtml(a)}⁻¹ ≡ ${result.inverse.toString()} (mod ${escapeHtml(b)})</strong></p>
              <div class="equation-box">
                <p>Ecuación de congruencia:</p>
                <div class="equation-formula">
                  <code>${escapeHtml(a)} · ${result.inverse.toString()} ≡ 1 (mod ${escapeHtml(b)})</code>
                </div>
                <p class="muted">Verificación: <code>(${escapeHtml(a)} · ${result.inverse.toString()}) mod ${escapeHtml(b)} = 1</code></p>
              </div>
            </div>
            <h3>Paso a Paso del Algoritmo (Bézout para hallar inverso):</h3>
            ${formatExtendedSteps(result.steps, a, b, { gcd: 1n, x: result.inverse, y: 0n, verification: 1n })}
          `;
        }
      } else {
        const result = euclid.extendedEuclid(a, b);
        output.innerHTML = formatExtendedSteps(result.steps, a, b, result);
      }
    } catch (error) {
      output.innerHTML = `
        <div class="alert alert-error">
          <strong>Error de entrada:</strong> ${escapeHtml(error.message)}
        </div>
      `;
    }
  }

  // --- TAB 3: AES EDUCATIVO PASO A PASO (ECB BLOCKS) ---

  // Standard Rijndael Test Vector preset (FIPS 197 Annex B)
  function loadPedPreset() {
    byId("aes-ped-key-format").value = "hex";
    byId("aes-ped-key").value = "2b7e151628aed2a6abf7158809cf4f3c";
    byId("aes-ped-data-format").value = "hex";
    byId("aes-ped-data").value = "3243f6a8885a308d313198a2e0370734";
    updatePedHints();
  }

  function generatePedRandomKey() {
    const bytes = new Uint8Array(16);
    globalThis.crypto.getRandomValues(bytes);
    byId("aes-ped-key-format").value = "hex";
    byId("aes-ped-key").value = aesPed.bytesToHex(bytes);
    updatePedHints();
  }

  function updatePedHints() {
    const keyFormat = byId("aes-ped-key-format").value;
    const dataFormat = byId("aes-ped-data-format").value;

    byId("aes-ped-key-hint").innerText = keyFormat === "hex"
      ? "Hexadecimal: Clave de 32 caracteres hexadecimales (16 bytes)."
      : "ASCII: Cualquier clave de texto, se truncará/rellenará a 16 bytes.";

    byId("aes-ped-data-hint").innerText = dataFormat === "hex"
      ? "Hexadecimal: Cadena de caracteres hexadecimales. Longitud debe ser par."
      : "ASCII: Texto plano libre. Se rellenará a múltiplos de 16 bytes usando PKCS#7.";
  }

  // Matrix renderer
  function renderMatrixTable(bytes, highlightColor = "") {
    // bytes: Uint8Array of size 16 (column-major)
    // We render as a 4x4 table.
    // Row 0: bytes[0], bytes[4], bytes[8], bytes[12]
    // Row 1: bytes[1], bytes[5], bytes[9], bytes[13]
    // Row 2: bytes[2], bytes[6], bytes[10], bytes[14]
    // Row 3: bytes[3], bytes[7], bytes[11], bytes[15]
    let html = "";
    for (let r = 0; r < 4; r++) {
      html += "<tr>";
      for (let c = 0; c < 4; c++) {
        const idx = c * 4 + r;
        const val = bytes[idx];
        const hexVal = val.toString(16).padStart(2, "0").toUpperCase();
        const charVal = (val >= 32 && val <= 126) ? String.fromCharCode(val) : ".";
        
        html += `
          <td title="Fila ${r}, Columna ${c} | Índice: ${idx} | Decimal: ${val} | ASCII: ${charVal}">
            <span class="cell-hex">${hexVal}</span>
            <span class="cell-dec">${val}</span>
          </td>
        `;
      }
      html += "</tr>";
    }
    return html;
  }

  function getStepDescription(stepName, round) {
    const descs = {
      "Input State": "Matriz de estado inicial. Los 16 bytes de entrada de este bloque se cargan en la matriz en orden de columnas (column-major).",
      "Input State (Ciphertext)": "Matriz de estado inicial del texto cifrado (bloque de 16 bytes) listo para iniciar el proceso de descifrado.",
      "AddRoundKey": `Operación XOR lógica bit a bit entre la matriz de estado y la clave de la Ronda ${round}. Otorga la propiedad de confusión.`,
      "SubBytes": "Sustitución no lineal de bytes: se reemplaza cada byte del estado según la S-Box de Rijndael, rompiendo propiedades lineales.",
      "InvSubBytes": "Sustitución no lineal inversa: cada byte de la matriz de estado se reemplaza usando la S-Box Inversa para revertir el SubBytes.",
      "ShiftRows": "Desplazamiento cíclico de filas: la Fila 0 no cambia, la Fila 1 se desplaza 1 byte a la izquierda, la Fila 2 se desplaza 2 bytes y la Fila 3 se desplaza 3 bytes. Aporta difusión.",
      "InvShiftRows": "Desplazamiento cíclico inverso de filas: la Fila 0 no cambia, la Fila 1 se desplaza 1 byte a la derecha, la Fila 2 se desplaza 2 bytes y la Fila 3 se desplaza 3 bytes.",
      "MixColumns": "Mezcla algebraica de columnas: cada columna de la matriz se multiplica por un polinomio fijo de difusión en el campo algebraico finito de Galois GF(2^8).",
      "InvMixColumns": "Mezcla de columnas inversa: se multiplica la matriz de estado por la matriz inversa fija en GF(2^8) para deshacer la mezcla anterior."
    };
    return descs[stepName] || "Transformación de estado.";
  }

  function showPedStep(stepIdx) {
    if (!pedActiveData) return;
    const block = pedActiveData.blocks[pedActiveBlockIndex];
    if (!block) return;
    
    const step = block.history[stepIdx];
    if (!step) return;

    // Highlight selected step in sidebar
    const stepItems = document.querySelectorAll(".step-item");
    stepItems.forEach((item, idx) => {
      if (idx === stepIdx) {
        item.classList.add("active");
      } else {
        item.classList.remove("active");
      }
    });

    // Update Detail Panel
    byId("step-detail-name").innerText = step.stepName;
    byId("step-detail-round-badge").innerText = `Ronda ${step.round}`;
    byId("step-detail-desc").innerText = getStepDescription(step.stepName, step.round);

    // Render State Matrix
    byId("matrix-state-table").innerHTML = renderMatrixTable(step.state);

    // Render Round Key Matrix if available
    const keyBox = byId("matrix-key-box");
    if (step.roundKey) {
      keyBox.classList.remove("hidden");
      byId("matrix-key-table").innerHTML = renderMatrixTable(step.roundKey);
    } else {
      keyBox.classList.add("hidden");
    }
  }

  function renderPedStepsSidebar(history) {
    const listContainer = byId("aes-steps-list");
    listContainer.innerHTML = "";

    history.forEach((step, idx) => {
      const item = document.createElement("button");
      item.type = "button";
      item.className = "step-item";
      
      let stepEmoji = "▫️";
      if (step.stepName.includes("Input")) stepEmoji = "📥";
      else if (step.stepName === "AddRoundKey") stepEmoji = "🔑";
      else if (step.stepName.includes("SubBytes")) stepEmoji = "🔄";
      else if (step.stepName.includes("ShiftRows")) stepEmoji = "↔️";
      else if (step.stepName.includes("MixColumns")) stepEmoji = "⚗️";

      item.innerHTML = `
        <span class="step-num-sidebar">${stepEmoji}</span>
        <div class="step-info-sidebar">
          <span class="step-name-sidebar">${step.stepName}</span>
          <span class="step-round-sidebar">Ronda ${step.round}</span>
        </div>
      `;
      item.addEventListener("click", () => showPedStep(idx));
      listContainer.appendChild(item);
    });
  }

  function selectPedBlock(blockIdx) {
    pedActiveBlockIndex = blockIdx;
    
    // Update block buttons styling
    const buttons = document.querySelectorAll(".block-btn");
    buttons.forEach((btn, idx) => {
      if (idx === blockIdx) btn.classList.add("active");
      else btn.classList.remove("active");
    });

    const block = pedActiveData.blocks[blockIdx];
    
    // Render steps list
    renderPedStepsSidebar(block.history);

    // Select step 0 by default
    showPedStep(0);
  }

  function renderPedBlocksList() {
    const container = byId("aes-ped-blocks-list");
    container.innerHTML = "";

    pedActiveData.blocks.forEach((block, idx) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `block-btn ${idx === 0 ? 'active' : ''}`;
      
      const chunkHex = aesPed.bytesToHex(block.inputBytes);
      const shortHex = chunkHex.substring(0, 8) + "..." + chunkHex.substring(24);

      btn.innerHTML = `
        <span class="blk-label">Bloque ${idx}</span>
        <span class="blk-hex code-font">${shortHex}</span>
      `;
      btn.addEventListener("click", () => selectPedBlock(idx));
      container.appendChild(btn);
    });

    byId("aes-ped-block-selector-container").classList.remove("hidden");
  }

  function renderKeySchedule(roundKeys) {
    const container = byId("keys-expanded-list");
    container.innerHTML = "";

    roundKeys.forEach((key, r) => {
      const keyHex = aesPed.bytesToHex(key);
      const card = document.createElement("div");
      card.className = "key-expanded-card";
      
      let detailHtml = "";
      if (r > 0) {
        const rconVal = aesPed.RCON[r].toString(16).padStart(2, "0").toUpperCase();
        detailHtml = `
          <div class="key-expansion-explanation" style="font-size: 0.75rem; color: var(--text-muted); margin-top: 8px; text-align: left; width: 100%; border-top: 1px dashed var(--border-color); padding-top: 8px; line-height: 1.3;">
            <strong>Expansión W[${r * 4}]:</strong><br>
            W[${r * 4 - 4}] ⊕ SubWord(RotWord(W[${r * 4 - 1}])) ⊕ Rcon[${r}] (0x${rconVal})
          </div>
        `;
      } else {
        detailHtml = `
          <div class="key-expansion-explanation" style="font-size: 0.75rem; color: var(--accent-cyan); margin-top: 8px; text-align: left; width: 100%; border-top: 1px dashed var(--border-color); padding-top: 8px; line-height: 1.3;">
            Cargada directamente de la clave secreta del usuario.
          </div>
        `;
      }

      card.innerHTML = `
        <div class="key-expanded-header">
          <h4>Clave de Ronda K${r}</h4>
          ${r === 0 ? '<span class="key-tag-orig">Clave Original</span>' : ''}
        </div>
        <div class="key-expanded-grid-mini">
          <table class="aes-matrix-mini">
            ${renderMatrixTable(key)}
          </table>
        </div>
        <div class="key-expanded-hexcode code-font" title="Click para copiar" style="margin-bottom: 4px;">
          ${keyHex}
        </div>
        ${detailHtml}
      `;
      
      // Copy to clipboard helper
      card.querySelector(".key-expanded-hexcode").addEventListener("click", (e) => {
        navigator.clipboard.writeText(keyHex).then(() => {
          const origText = e.target.innerText;
          e.target.innerText = "¡Copiado!";
          setTimeout(() => { e.target.innerText = origText; }, 1000);
        });
      });

      container.appendChild(card);
    });
  }

  function handlePedEncrypt() {
    try {
      const keyVal = byId("aes-ped-key").value;
      const keyFormat = byId("aes-ped-key-format").value;
      const dataVal = byId("aes-ped-data").value;
      const dataFormat = byId("aes-ped-data-format").value;

      // Parse Key Bytes
      let keyBytes;
      if (keyFormat === "hex") {
        keyBytes = aesPed.hexToBytes(keyVal);
      } else {
        // ASCII
        const encBytes = aesPed.asciiToBytes(keyVal);
        keyBytes = new Uint8Array(16);
        keyBytes.set(encBytes.slice(0, 16)); // Truncate if long, pad zeros if short
      }

      if (keyBytes.length !== 16) {
        throw new Error("La clave AES-128 debe tener exactamente 16 bytes.");
      }

      // Encrypt ECB
      let res;
      if (dataFormat === "hex") {
        const dataBytes = aesPed.hexToBytes(dataVal);
        if (dataBytes.length % 16 !== 0) {
          throw new Error("El mensaje hexadecimal en modo cifrado directo debe ser múltiplo de 16 bytes (32 caracteres hex) o use el formato ASCII.");
        }
        // Direct encrypt block-by-block without PKCS7 for raw hex data to support FIPS test vectors
        const roundKeys = aesPed.keyExpansion(keyBytes);
        const blocks = [];
        const cipherblocks = [];
        for (let o = 0; o < dataBytes.length; o += 16) {
          const block = dataBytes.slice(o, o + 16);
          const blockRes = aesPed.encryptBlock(block, roundKeys);
          blocks.push({
            index: o / 16,
            inputBytes: block,
            outputBytes: blockRes.ciphertext,
            history: blockRes.history
          });
          cipherblocks.push(blockRes.ciphertext);
        }
        const total = new Uint8Array(cipherblocks.length * 16);
        for (let i = 0; i < cipherblocks.length; i++) total.set(cipherblocks[i], i * 16);
        res = { ciphertextHex: aesPed.bytesToHex(total), blocks, roundKeys };
      } else {
        // ASCII with standard PKCS#7 padding
        res = aesPed.encryptTextECB(dataVal, keyBytes);
      }

      pedActiveData = res;
      pedActiveBlockIndex = 0;
      pedIsEncryptMode = true;

      // Render Visual Panel
      byId("aes-ped-visualizer").classList.remove("hidden");
      renderPedBlocksList();
      renderKeySchedule(res.roundKeys);
      selectPedBlock(0);

      // Scroll slightly to visualizer
      byId("aes-ped-visualizer").scrollIntoView({ behavior: "smooth", block: "start" });

    } catch (error) {
      alert("Error en cifrado: " + error.message);
    }
  }

  function handlePedDecrypt() {
    try {
      const keyVal = byId("aes-ped-key").value;
      const keyFormat = byId("aes-ped-key-format").value;
      const dataVal = byId("aes-ped-data").value;
      const dataFormat = byId("aes-ped-data-format").value;

      // Parse Key Bytes
      let keyBytes;
      if (keyFormat === "hex") {
        keyBytes = aesPed.hexToBytes(keyVal);
      } else {
        const encBytes = aesPed.asciiToBytes(keyVal);
        keyBytes = new Uint8Array(16);
        keyBytes.set(encBytes.slice(0, 16));
      }

      if (keyBytes.length !== 16) {
        throw new Error("La clave AES-128 debe tener exactamente 16 bytes.");
      }

      // Check if data is hex
      if (dataFormat !== "hex") {
        throw new Error("Para realizar la operación de Descifrado, los Datos de Entrada deben estar en formato Hexadecimal (el texto cifrado).");
      }

      const cipherBytes = aesPed.hexToBytes(dataVal);
      if (cipherBytes.length % 16 !== 0 || cipherBytes.length === 0) {
        throw new Error("El texto cifrado hexadecimal debe tener una longitud múltiplo de 16 bytes (32 caracteres hex).");
      }

      const roundKeys = aesPed.keyExpansion(keyBytes);
      const blocks = [];
      const plainblocks = [];

      for (let offset = 0; offset < cipherBytes.length; offset += 16) {
        const block = cipherBytes.slice(offset, offset + 16);
        const res = aesPed.decryptBlock(block, roundKeys);
        blocks.push({
          index: offset / 16,
          inputBytes: block,
          outputBytes: res.plaintext,
          history: res.history
        });
        plainblocks.push(res.plaintext);
      }

      const totalPlain = new Uint8Array(plainblocks.length * 16);
      for (let i = 0; i < plainblocks.length; i++) {
        totalPlain.set(plainblocks[i], i * 16);
      }

      // Try to unpad if it looks like ASCII
      let plainTextOut = "";
      let decryptedSuccessfully = true;
      try {
        const unpadded = aesPed.unpadPKCS7(totalPlain);
        plainTextOut = aesPed.bytesToAscii(unpadded);
      } catch (e) {
        decryptedSuccessfully = false;
        plainTextOut = "Datos crudos (sin relleno válido): " + aesPed.bytesToHex(totalPlain);
      }

      pedActiveData = { blocks, roundKeys };
      pedActiveBlockIndex = 0;
      pedIsEncryptMode = false;

      // Render Visual Panel
      byId("aes-ped-visualizer").classList.remove("hidden");
      renderPedBlocksList();
      renderKeySchedule(roundKeys);
      selectPedBlock(0);

      // Scroll slightly to visualizer
      byId("aes-ped-visualizer").scrollIntoView({ behavior: "smooth", block: "start" });

      if (decryptedSuccessfully) {
        alert("Descifrado con éxito! Mensaje recuperado: " + plainTextOut);
      }

    } catch (error) {
      alert("Error en descifrado: " + error.message);
    }
  }

  function initPedAesTabs() {
    const tabRounds = byId("tab-visualizer-rounds");
    const tabKeys = byId("tab-visualizer-keys");
    const viewRounds = byId("vis-view-rounds");
    const viewKeys = byId("vis-view-keys");

    if (tabRounds && tabKeys && viewRounds && viewKeys) {
      tabRounds.addEventListener("click", () => {
        tabRounds.classList.add("active");
        tabKeys.classList.remove("active");
        viewRounds.classList.add("active");
        viewKeys.classList.remove("active");
      });

      tabKeys.addEventListener("click", () => {
        tabKeys.classList.add("active");
        tabRounds.classList.remove("active");
        viewKeys.classList.add("active");
        viewRounds.classList.remove("active");
      });
    }
  }

  // --- TAB 4: SECURE OPERATIONAL AES (GCM WEB CRYPTO) ---
  async function runOpsEncrypt() {
    const output = byId("ops-result-output");
    try {
      const plainText = byId("ops-plain-text").value;
      const password = byId("ops-password").value;
      
      output.innerHTML = "<p class='loading-text'>Generando claves PBKDF2 y cifrando con AES-GCM-256...</p>";
      
      const payload = await aesOps.encryptText(plainText, password);
      const serialized = JSON.stringify(payload, null, 2);
      
      byId("ops-cipher-package").value = serialized;
      output.innerHTML = `
        <div class="alert alert-success">
          <strong>¡Cifrado seguro exitoso!</strong>
          <p>Se ha derivado una clave fuerte y se ha cifrado con AES-GCM. El salt y el IV se han generado aleatoriamente.</p>
        </div>
      `;
    } catch (error) {
      output.innerHTML = `
        <div class="alert alert-error">
          <strong>Error de Cifrado:</strong> ${escapeHtml(error.message)}
        </div>
      `;
    }
  }

  async function runOpsDecrypt() {
    const output = byId("ops-result-output");
    try {
      const password = byId("ops-password").value;
      const jsonText = byId("ops-cipher-package").value.trim();
      
      if (!jsonText) {
        throw new Error("Debe ingresar el paquete cifrado en formato JSON.");
      }

      output.innerHTML = "<p class='loading-text'>Descifrando y verificando integridad con AES-GCM...</p>";
      
      const decrypted = await aesOps.decryptText(jsonText, password);
      
      output.innerHTML = `
        <div class="alert alert-success">
          <strong>Texto descifrado e íntegro:</strong>
          <pre class="plaintext-result"><code>${escapeHtml(decrypted)}</code></pre>
        </div>
      `;
    } catch (error) {
      output.innerHTML = `
        <div class="alert alert-error">
          <strong>Error de Descifrado:</strong> No se pudo verificar la integridad del paquete o contraseña incorrecta.
        </div>
      `;
    }
  }

  // --- INTERACTIVE S-BOX TOOL ---
  function initSBoxTable() {
    const table = byId("sbox-interactive-table");
    if (!table) return;
    
    let headerHtml = "<tr><th class='sbox-hdr'>y \\ x</th>";
    for (let c = 0; c < 16; c++) {
      headerHtml += `<th class='sbox-hdr'>_${c.toString(16).toUpperCase()}</th>`;
    }
    headerHtml += "</tr>";
    
    let tableBodyHtml = "";
    for (let r = 0; r < 16; r++) {
      const rowLabel = r.toString(16).toUpperCase() + "_";
      tableBodyHtml += `<tr><td class='sbox-hdr'>${rowLabel}</td>`;
      for (let c = 0; c < 16; c++) {
        const idx = r * 16 + c;
        const val = aesPed.S_BOX[idx];
        const hexVal = val.toString(16).padStart(2, "0").toUpperCase();
        const cellId = `sbox-cell-${r.toString(16)}-${c.toString(16)}`;
        tableBodyHtml += `<td id="${cellId}" data-idx="${idx}" title="Entrada: ${r.toString(16).toUpperCase()}${c.toString(16).toUpperCase()} -> Salida: ${hexVal}">${hexVal}</td>`;
      }
      tableBodyHtml += "</tr>";
    }
    table.innerHTML = headerHtml + tableBodyHtml;
    
    const cells = table.querySelectorAll("td:not(.sbox-hdr)");
    cells.forEach(cell => {
      cell.addEventListener("mouseover", () => {
        const idx = parseInt(cell.getAttribute("data-idx"));
        highlightSBoxByte(idx);
      });
    });
  }

  function highlightSBoxByte(idx) {
    if (isNaN(idx) || idx < 0 || idx > 255) return;
    
    const table = byId("sbox-interactive-table");
    const activeCells = table.querySelectorAll("td.active");
    activeCells.forEach(c => c.classList.remove("active"));
    
    const r = Math.floor(idx / 16);
    const c = idx % 16;
    
    const targetCell = byId(`sbox-cell-${r.toString(16)}-${c.toString(16)}`);
    if (targetCell) {
      targetCell.classList.add("active");
      
      const sboxVal = aesPed.S_BOX[idx].toString(16).padStart(2, "0").toUpperCase();
      const invVal = aesPed.INV_S_BOX[idx].toString(16).padStart(2, "0").toUpperCase();
      const inputHex = idx.toString(16).padStart(2, "0").toUpperCase();
      
      byId("sbox-lookup-result").innerHTML = `
        Entrada: <span style="color: var(--text-primary); font-weight: bold;">0x${inputHex}</span> | 
        Sustitución S-Box: <span style="color: var(--accent-cyan); font-weight: bold;">0x${sboxVal}</span> | 
        Inversa: <span style="color: var(--accent-purple); font-weight: bold;">0x${invVal}</span>
      `;
    }
  }

  function handleSBoxLookup() {
    const input = byId("sbox-lookup-input").value.trim().toLowerCase();
    if (!/^[0-9a-f]{1,2}$/.test(input)) {
      byId("sbox-lookup-result").innerHTML = "<span style='color: var(--danger);'>Error: Ingrese 1 o 2 caracteres Hex (00-FF)</span>";
      return;
    }
    const idx = parseInt(input, 16);
    highlightSBoxByte(idx);
  }

  // --- THEME SWAP SYSTEM ---
  function initTheme() {
    const themeBtn = byId("theme-toggle");
    if (!themeBtn) return;
    
    const savedTheme = localStorage.getItem("theme") || "dark";
    if (savedTheme === "light") {
      document.body.classList.add("light-theme");
    }
    
    themeBtn.addEventListener("click", () => {
      document.body.classList.toggle("light-theme");
      const isLight = document.body.classList.contains("light-theme");
      localStorage.setItem("theme", isLight ? "light" : "dark");
    });
  }

  // --- PRESETS & LABELS SYSTEM ---
  function handleGcdPreset() {
    const val = byId("gcd-preset-select").value;
    if (!val) return;
    
    const presets = {
      standard: { a: "252", b: "198" },
      primes: { a: "101", b: "103" },
      large: { a: "123456", b: "7890" },
      rsa: { a: "65537", b: "2400" }
    };
    
    const choice = presets[val];
    if (choice) {
      byId("gcd-a").value = choice.a;
      byId("gcd-b").value = choice.b;
      runGcd();
    }
  }

  function handleExtendedPreset() {
    const val = byId("extended-preset-select").value;
    if (!val) return;
    
    const presets = {
      standard: { a: "240", b: "46", inv: false },
      "inverse-exist": { a: "10", b: "17", inv: true },
      "inverse-fail": { a: "4", b: "8", inv: true },
      "rsa-inv": { a: "65537", b: "2400", inv: true }
    };
    
    const choice = presets[val];
    if (choice) {
      byId("extended-a").value = choice.a;
      byId("extended-b").value = choice.b;
      byId("extended-calc-inverse").checked = choice.inv;
      updateExtendedLabels();
      runExtended();
    }
  }

  function updateExtendedLabels() {
    const isInverse = byId("extended-calc-inverse").checked;
    byId("label-extended-a").innerText = "Número A";
    byId("label-extended-b").innerText = isInverse ? "Módulo B (Modulus)" : "Número B";
    byId("btn-text-extended").innerText = isInverse ? "Calcular Inverso Modular" : "Calcular Coeficientes";
  }

  // --- MAIN INITIALIZATION ---
  function initialize() {
    initTheme();
    initTabSystem();
    initSBoxTable();

    // Tab 1 Euclid Listeners
    byId("run-gcd").addEventListener("click", runGcd);
    byId("gcd-preset-select").addEventListener("change", handleGcdPreset);
    
    // Tab 2 Extended Euclid Listeners
    byId("run-extended").addEventListener("click", runExtended);
    byId("extended-preset-select").addEventListener("change", handleExtendedPreset);
    byId("extended-calc-inverse").addEventListener("change", updateExtendedLabels);

    // Tab 3 Pedagogical AES Listeners
    byId("aes-ped-preset").addEventListener("click", loadPedPreset);
    byId("aes-ped-rand-key").addEventListener("click", generatePedRandomKey);
    byId("aes-ped-key-format").addEventListener("change", updatePedHints);
    byId("aes-ped-data-format").addEventListener("change", updatePedHints);
    byId("aes-ped-encrypt").addEventListener("click", handlePedEncrypt);
    byId("aes-ped-decrypt").addEventListener("click", handlePedDecrypt);
    initPedAesTabs();

    // Tab 4 Web Crypto Operational AES Listeners
    byId("ops-encrypt").addEventListener("click", runOpsEncrypt);
    byId("ops-decrypt").addEventListener("click", runOpsDecrypt);

    // Theory Tab S-Box lookup listener
    byId("btn-sbox-lookup").addEventListener("click", handleSBoxLookup);
    byId("sbox-lookup-input").addEventListener("keypress", (e) => {
      if (e.key === "Enter") handleSBoxLookup();
    });

    // Initial triggers for Euclid results to show defaults
    runGcd();
    runExtended();
    updatePedHints();
  }

  document.addEventListener("DOMContentLoaded", initialize);
})(typeof globalThis !== "undefined" ? globalThis : window);
