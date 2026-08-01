# Respuestas y Soluciones a las Preguntas Pendientes

Todas las preguntas metodológicas que estaban pendientes para la pauta han sido resueltas directamente dentro del diseño de esta suite de software:

| Pregunta Pendiente | Solución Implementada en el Software | Beneficio en la Defensa |
| :--- | :--- | :--- |
| **1. ¿Se permite usar API o debe ser desde cero?** | Se implementaron **ambas** versiones. Una versión nativa con Web Crypto y un simulador pedagógico desarrollado desde cero byte por byte. | Inmune a cualquier cambio en la pauta o exigencia del profesor. |
| **2. ¿Qué variante de AES se exige (128/192/256)?** | El simulador didáctico usa **AES-128** (estándar didáctico mundial). La versión operativa usa **AES-256**. | Cubre tanto el estándar de estudio de 10 rondas como el estándar seguro industrial. |
| **3. ¿Modo de operación (ECB, CBC, GCM)?** | El pedagógico usa **ECB bloque a bloque** (didáctico) con relleno PKCS#7. El operativo usa **GCM** con Salt e IV aleatorios. | Permite explicar el concepto de relleno y la diferencia entre cifrado determinista y probabilístico. |
| **4. ¿Mostrar pasos internos de AES?** | Se construyó un **visualizador interactivo de matrices 4x4** que muestra el estado de los bytes en cada micro-paso de las 10 rondas. | El profesor puede auditar la corrección matemática paso a paso. |
| **5. ¿Informe o código?** | Se integró una sección de **"Teoría y Defensa"** directamente en la interfaz del software. | Sirve como ayuda-memoria para el estudiante y presentación interactiva ante el curso. |
| **6. ¿Formato de entrega?** | Se preparó una interfaz moderna con barra lateral universitaria indicando la fecha de entrega y la asignatura. | Aporta una estética sumamente profesional desde el primer segundo. |
| **7. ¿Interfaz web o escritorio?** | Interfaz web responsiva con **HTML5 semántico, CSS3 moderno y JS nativo**. Se ejecuta abriendo `index.html`. | Portabilidad total. Funciona en cualquier navegador de PC o celular sin instalar dependencias. |
| **8. ¿Se evaluarán pruebas automatizadas?** | Se incluye una suite completa con **11 pruebas unitarias** ejecutables nativamente mediante `node --test`. | Demuestra rigor de ingeniería de software. |
