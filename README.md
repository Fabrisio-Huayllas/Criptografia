# CryptoSuite: Euclides, Euclides Extendido y AES

**CryptoSuite** es una aplicación web interactiva desarrollada para la asignatura de **Criptografía** (Entrega: Miércoles 15/07/2026). El software sirve tanto como herramienta práctica de cálculo como plataforma didáctica de apoyo visual para exposiciones académicas.

La suite incluye la visualización detallada del Algoritmo de Euclides, Euclides Extendido (con cálculo del Inverso Modular), un simulador de caja abierta de AES-128 con matrices de estado interactivas y una implementación segura de AES-256-GCM.

---

## 🌟 Características Principales

### 1. 📐 Algoritmo de Euclides (MCD)
* Calcula el Máximo Común Divisor entre dos enteros de longitud arbitraria.
* Desglosa el procedimiento en una **línea de tiempo de ecuaciones sucesivas** del tipo $a = q \cdot b + r$ y muestra la tabla detallada de dividendos, divisores y restos intermedios.

### 2. 🧮 Euclides Extendido e Inverso Modular
* Obtiene los coeficientes de la identidad de Bézout ($x$ e $y$) tales que $a \cdot x + b \cdot y = \text{MCD}(a, b)$.
* **Cálculo del Inverso Modular:** Resuelve el inverso multiplicativo de $A \pmod M$ ($A^{-1} \pmod M$). Ideal para explicar la generación de llaves en RSA.
* Muestra las iteraciones en una tabla interactiva con columnas destacadas para restos y coeficientes.

### 🔐 3. AES-128 Paso a Paso (ECB Didáctico)
* **Simulador Didáctico desde Cero:** Cifra y descifra textos (con relleno PKCS#7) o bloques hexadecimales puros.
* **Matrices de Estado Interactivas ($4 \times 4$):** Inspecciona el estado del bloque de bytes en cada una de las 10 rondas de AES y en cada micro-paso (`SubBytes`, `ShiftRows`, `MixColumns`, `AddRoundKey`).
* **Expansión de Claves (Key Schedule):** Muestra cómo se derivan las 11 claves de ronda y detalla la matemática del cálculo (`RotWord`, `SubWord`, `Rcon`).
* **Presets FIPS:** Carga con un solo clic los vectores de prueba oficiales FIPS-197 para validación matemática en directo ante el profesor.

### ⚙️ 4. Tabla S-Box Interactiva de Rijndael
* Una cuadrícula interactiva de $16 \times 16$ bytes de la S-Box de AES.
* Al pasar el cursor sobre la tabla o escribir un byte hex (00-FF), se destaca la celda y muestra los valores de sustitución directa e inversa instantáneamente.

### 🛡️ 5. AES-256-GCM Operativo (Producción)
* Utiliza la API nativa **Web Crypto** del navegador para un cifrado de alto rendimiento.
* Realiza derivación de claves mediante **PBKDF2-SHA256**, generando salt e IV aleatorios por cada cifrado.
* Sirve como punto de defensa ante el docente: *En entornos reales se prefiere utilizar APIs nativas y auditadas del procesador para prevenir ataques de canal lateral.*

### 🌓 6. Conmutador de Temas (Modo Claro / Modo Oscuro)
* Un switch Sol/Luna persistente mediante `localStorage`. El modo claro de alto contraste asegura la legibilidad de las matrices en proyectores de salas de clases.

---

## 📂 Estructura del Repositorio

```text
.
├── index.html                  # Interfaz gráfica responsiva y dashboard por pestañas
├── package.json                # Configuración de scripts para desarrollo y pruebas
├── README.md                   # Documentación principal del repositorio
├── docs/
│   ├── aes-escenarios.md       # Justificaciones de diseño para la defensa académica
│   └── preguntas-pendientes.md # Respuestas implementadas para la pauta del profesor
├── src/
│   ├── app.js                  # Lógica del controlador e interactividad visual
│   ├── styles.css              # Hoja de estilos con variables de tema claro/oscuro
│   └── algorithms/
│       ├── euclid.js           # Lógica de Euclides, Euclides Extendido e Inverso Modular
│       ├── aes-pedagogical.js  # Simulación didáctica de AES-128 con registro de estados
│       └── aes-webcrypto.js    # Cifrado seguro nativo AES-256-GCM
└── tests/
    ├── euclid.test.js          # Tests de Euclides e inverso modular
    ├── aes-pedagogical.test.js # Tests de operaciones de bloque y GF(2^8) de AES
    └── aes-webcrypto.test.js   # Tests del comportamiento cifrado con Web Crypto
```

---

## 🚀 Cómo Ejecutar la Aplicación

### Opción 1: Apertura Directa
Puedes simplemente hacer doble clic o abrir el archivo `index.html` en cualquier navegador web moderno.

### Opción 2: Servidor Local
Si deseas evitar restricciones de seguridad de archivos locales en navegadores estrictos, inicia el servidor incluido:
```bash
npm run serve
# o python -m http.server 8080
```
Luego accede a: [http://localhost:8080](http://localhost:8080)

---

## 🧪 Pruebas Automatizadas

La aplicación cuenta con **12 pruebas unitarias** que validan la matemática y correctitud de todos los algoritmos (Euclides, Bézout, Inverso Modular, Multiplicación de Galois, Expansión de Clave y Cifrado AES).

Para ejecutar los tests nativamente con Node.js, corre:
```bash
node --test tests/euclid.test.js tests/aes-webcrypto.test.js tests/aes-pedagogical.test.js
# o simplemente: npm test
```

---

## 🎓 Defensa Académica del Software
Durante tu presentación o informe, asegúrate de destacar los siguientes puntos:
1. **Separación de Entornos:** La existencia de un AES didáctico (caja abierta, para ver la matemática) y un AES de producción (caja negra auditada con Web Crypto, para seguridad real).
2. **Propiedades de AES:** Explica cómo `SubBytes` introduce no-linealidad (confusión), `ShiftRows` y `MixColumns` difunden la influencia de los bits, y `AddRoundKey` introduce la clave.
3. **El Inverso Modular:** Explica que el Algoritmo de Euclides Extendido es clave para RSA porque permite resolver $e \cdot d \equiv 1 \pmod{\phi(n)}$, donde $d$ es la clave privada a calcular.
