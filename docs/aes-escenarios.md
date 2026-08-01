# AES: Escenarios Implementados y Defensa Académica

Esta suite de software implementa **ambos escenarios** posibles para el algoritmo AES. Esto permite responder a cualquier exigencia de la pauta y proporciona una excelente base de defensa académica.

---

## Escenario A: Uso de API Criptográfica Confiable (AES-256-GCM)

Usa la API nativa del navegador (`window.crypto.subtle`) y sigue las mejores prácticas de la industria para desarrollo en producción:
- **Primitivas:** AES-256 en modo GCM (Galois/Counter Mode).
- **KDF:** PBKDF2 con SHA-256 y 210,000 iteraciones para derivar la clave simétrica.
- **Seguridad:** Salt aleatorio de 16 bytes e IV aleatorio de 12 bytes por cada cifrado, garantizando que el mismo mensaje cifrado dos veces produzca resultados diferentes (inmunidad ante ataques de reproducción).

### Defensa en la Presentación:
> *"Para software de producción, nunca se debe implementar criptografía propia debido al riesgo de ataques de temporización (timing attacks) y canales laterales. Por ende, la suite contiene este módulo seguro que delega la operación en las bibliotecas del procesador auditadas por el sistema operativo."*

---

## Escenario B: Implementación Pedagógica Desde Cero (AES-128 ECB)

Una implementación de caja abierta escrita en JavaScript puro que calcula y guarda las transformaciones internas del bloque:
- **Rondas:** 10 rondas completas de cifrado y descifrado.
- **Clave:** Clave de 128 bits (16 bytes) con soporte para formato Hexadecimal y ASCII.
- **Estado Interno:** Representación en matriz bidimensional de 4x4 (column-major).
- **Estructura Interna:** Implementación directa de:
  - `KeyExpansion` (Generación de las 11 claves de ronda).
  - `SubBytes` / `InvSubBytes` (Sustitución mediante S-Box de Rijndael).
  - `ShiftRows` / `InvShiftRows` (Desplazamiento de filas).
  - `MixColumns` / `InvMixColumns` (Multiplicación modular en el campo de Galois $\text{GF}(2^8)$).
  - `AddRoundKey` (Operación XOR con la clave de ronda).
- **Relleno:** Relleno estándar PKCS#7 para permitir el cifrado de textos de longitud arbitraria.
- **Inspector Visual:** Muestra de forma interactiva la matriz de estado (State) y la de clave de ronda (Round Key) paso a paso en cada micro-operación.

### Defensa en la Presentación:
> *"Para demostrar el dominio sobre la teoría matemática del estándar AES, construimos un simulador interactivo de caja abierta. Este expone paso a paso la matriz de estado y detalla la aritmética en campos finitos y las permutaciones lineales que ocurren en cada una de las 10 rondas."*
