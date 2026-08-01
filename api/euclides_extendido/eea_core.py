"""
eea_core.py — Núcleo del Algoritmo de Euclides Extendido (EEA).

Implementa fielmente el pseudocódigo del EEA:

    Input:  enteros positivos r0 y r1 con r0 > r1
    Output: gcd(r0, r1), y coeficientes s, t tales que gcd(r0, r1) = s·r0 + t·r1

Además de calcular, este módulo GENERA UNA EXPLICACIÓN NARRADA de cada
paso (inicialización, cada iteración y la condición de parada), de modo
que cualquier interfaz (escritorio o web) pueda mostrar el procedimiento
completo con fines educativos.

Invariante clave (identidad de Bézout por fila):
    En toda fila i se cumple  s_i·r0 + t_i·r1 = r_i
Esta propiedad se verifica programáticamente en cada iteración.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

# Tipo del rol de cada fila de la traza
StepKind = Literal["init", "iter", "stop"]

# Tabla de dígitos Unicode para subíndices (0-9) usados en la narración
_SUBSCRIPTS: dict[str, str] = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def _sub(n: int) -> str:
    """Convierte un entero a subíndice Unicode (2 → '₂') para la narración."""
    return str(n).translate(_SUBSCRIPTS)


@dataclass(frozen=True)
class EEAStep:
    """Una fila completa de la traza del EEA, con su explicación narrada."""

    i: int                 # Índice de la iteración
    r: int                 # Residuo r_i
    q: int | None          # Cociente q_{i-1} (None en filas de inicialización)
    s: int                 # Coeficiente de Bézout s_i
    t: int                 # Coeficiente de Bézout t_i
    kind: StepKind         # Rol de la fila: "init", "iter" o "stop"
    explanation: str       # Narración en lenguaje natural de lo que ocurrió


@dataclass(frozen=True)
class EEAResult:
    """Encapsula todos los resultados del EEA tras su ejecución completa."""

    steps: list[EEAStep]          # Traza completa (incluye filas iniciales)
    gcd: int                      # Máximo Común Divisor
    s: int                        # Coeficiente s tal que gcd = s·r0 + t·r1
    t: int                        # Coeficiente t tal que gcd = s·r0 + t·r1
    r0: int                       # Entrada r0 (módulo; Φ(n) en contexto RSA)
    r1: int                       # Entrada r1 (valor a invertir; e en RSA)
    swapped: bool                 # True si las entradas se intercambiaron
    inverse_exists: bool          # True si gcd == 1 (el inverso modular existe)
    modular_inverse: int | None   # Inverso positivo de r1 mod r0 (si existe)
    conclusion: list[str] = field(default_factory=list)  # Narración final

    @property
    def bezout_equation(self) -> str:
        """Identidad de Bézout lista para mostrar: 's·r0 + t·r1 = gcd'."""
        t_str = f"({self.t})" if self.t < 0 else str(self.t)
        s_str = f"({self.s})" if self.s < 0 else str(self.s)
        return f"{s_str}·{self.r0} + {t_str}·{self.r1} = {self.gcd}"


def _fmt(n: int) -> str:
    """Envuelve los negativos en paréntesis para narraciones legibles."""
    return f"({n})" if n < 0 else str(n)


def _explain_init(i: int, value: int, s: int, t: int, r0: int, r1: int) -> str:
    """Narración de las filas de inicialización (i = 0 e i = 1)."""
    return (
        f"Inicialización (fila i = {i}): colocamos r{_sub(i)} = {value} con "
        f"coeficientes s{_sub(i)} = {s} y t{_sub(i)} = {t}, porque se cumple "
        f"trivialmente que {value} = {s}·{r0} + {t}·{r1}. "
        "Estas filas son el punto de partida de la identidad de Bézout."
    )


def _explain_iter(
    i: int, r_prev2: int, r_prev1: int, q: int, r_i: int,
    s_prev2: int, s_prev1: int, s_i: int,
    t_prev2: int, t_prev1: int, t_i: int,
    r0: int, r1: int,
) -> str:
    """Narración de una iteración estándar del bucle."""
    return (
        f"Iteración i = {i}: dividimos los dos residuos anteriores, "
        f"r{_sub(i - 2)} ÷ r{_sub(i - 1)} = {r_prev2} ÷ {r_prev1}. "
        f"La división entera da {r_prev2} = {q}·{r_prev1} + {r_i}, "
        f"por lo tanto el cociente es q{_sub(i - 1)} = {q} y el nuevo residuo es "
        f"r{_sub(i)} = {r_i}.  "
        f"Actualizamos los coeficientes de Bézout con la recurrencia "
        f"«dos filas atrás menos cociente por una fila atrás»:  "
        f"s{_sub(i)} = s{_sub(i - 2)} − q·s{_sub(i - 1)} = "
        f"{_fmt(s_prev2)} − {q}·{_fmt(s_prev1)} = {_fmt(s_i)};   "
        f"t{_sub(i)} = t{_sub(i - 2)} − q·t{_sub(i - 1)} = "
        f"{_fmt(t_prev2)} − {q}·{_fmt(t_prev1)} = {_fmt(t_i)}.  "
        f"Verificación de la identidad: {_fmt(s_i)}·{r0} + {_fmt(t_i)}·{r1} = {r_i} ✓"
    )


def _explain_stop(i: int, r_prev2: int, r_prev1: int, q: int) -> str:
    """Narración de la fila de parada (residuo = 0)."""
    return (
        f"Iteración i = {i}: dividimos {r_prev2} ÷ {r_prev1} y obtenemos "
        f"{r_prev2} = {q}·{r_prev1} + 0. El residuo llegó a CERO "
        f"(r{_sub(i)} = 0), que es la condición de parada del algoritmo. "
        f"El resultado NO está en esta fila, sino en la anterior: el MCD es el "
        f"último residuo distinto de cero, r{_sub(i - 1)} = {r_prev1}, y los "
        f"coeficientes finales son s{_sub(i - 1)} y t{_sub(i - 1)}."
    )


def _build_conclusion(
    result_gcd: int, s: int, t: int, r0: int, r1: int,
    swapped: bool, inverse: int | None, last_i: int,
) -> list[str]:
    """Construye la narración final (conclusiones) del algoritmo."""
    lines: list[str] = []
    if swapped:
        lines.append(
            f"Nota: las entradas se intercambiaron automáticamente para "
            f"cumplir r₀ > r₁, quedando r₀ = {r0} y r₁ = {r1}."
        )
    lines.append(
        f"MCD: el último residuo distinto de cero es r{_sub(last_i - 1)} = "
        f"{result_gcd}, por lo tanto mcd({r0}, {r1}) = {result_gcd}."
    )
    lines.append(
        f"Identidad de Bézout: {_fmt(s)}·{r0} + {_fmt(t)}·{r1} = {result_gcd}. "
        f"Es decir, s = {s} y t = {t} expresan el MCD como combinación lineal "
        f"de las entradas."
    )
    if inverse is not None:
        norm = (
            f"Como t = {t} es negativo, se normaliza sumando el módulo: "
            f"{t} + {r0} = {inverse}. "
            if t < 0
            else f"Como t = {t} ya es positivo y menor que {r0}, no requiere ajuste. "
        )
        lines.append(
            f"Inverso modular: mcd = 1 garantiza que {r1} es una unidad del "
            f"anillo ℤ{_sub(r0)}, y su inverso es el coeficiente t. {norm}"
            f"Conclusión: {r1}⁻¹ ≡ {inverse} (mod {r0}). "
            f"Verificación: {r1}·{inverse} mod {r0} = {(r1 * inverse) % r0} ✓. "
            f"En RSA, este valor corresponde a la clave privada d."
        )
    else:
        lines.append(
            f"Inverso modular: como mcd({r1}, {r0}) = {result_gcd} ≠ 1, los "
            f"números NO son primos relativos y {r1} no es una unidad del "
            f"anillo ℤ{_sub(r0)}. Por lo tanto, el inverso multiplicativo de "
            f"{r1} módulo {r0} NO EXISTE. En RSA esto obligaría a elegir otro "
            f"exponente e coprimo con Φ(n)."
        )
    return lines


def run_eea(r0: int, r1: int) -> EEAResult:
    """
    Ejecuta el Algoritmo de Euclides Extendido sobre enteros positivos.

    Sigue el pseudocódigo paso a paso:
      1.1  i = i + 1
      1.2  r_i = r_{i-2} mod r_{i-1}
      1.3  q_{i-1} = (r_{i-2} - r_i) / r_{i-1}
      1.4  s_i = s_{i-2} - q_{i-1}·s_{i-1}
      1.5  t_i = t_{i-2} - q_{i-1}·t_{i-1}
      WHILE r_i ≠ 0

    Args:
        r0: primer entero positivo (módulo; Φ(n) en contexto RSA).
        r1: segundo entero positivo (valor a invertir; e en RSA).
            Si r0 < r1 se intercambian automáticamente.

    Returns:
        EEAResult con la traza completa, cada fila narrada, el MCD,
        los coeficientes de Bézout, el inverso modular (si existe)
        y la narración de conclusiones.

    Raises:
        ValueError: si alguna entrada no es estrictamente positiva.
    """
    # ── Validación defensiva ──
    if r0 <= 0 or r1 <= 0:
        raise ValueError("Ambos valores deben ser enteros estrictamente positivos.")

    # ── Asegurar r0 >= r1 (precondición del pseudocódigo) ──
    swapped = r0 < r1
    if swapped:
        r0, r1 = r1, r0

    # ── Inicialización (filas i = 0 e i = 1) ──
    # s0=1, t0=0 significa: r0 = 1·r0 + 0·r1
    # s1=0, t1=1 significa: r1 = 0·r0 + 1·r1
    steps: list[EEAStep] = [
        EEAStep(i=0, r=r0, q=None, s=1, t=0, kind="init",
                explanation=_explain_init(0, r0, 1, 0, r0, r1)),
        EEAStep(i=1, r=r1, q=None, s=0, t=1, kind="init",
                explanation=_explain_init(1, r1, 0, 1, r0, r1)),
    ]

    # Registros de estado de las dos iteraciones anteriores
    r_prev2, r_prev1 = r0, r1
    s_prev2, s_prev1 = 1, 0
    t_prev2, t_prev1 = 0, 1
    i = 1  # el bucle DO incrementa a 2 en la primera vuelta

    # ── Bucle principal del EEA ──
    while True:
        i += 1                                    # Paso 1.1
        r_i = r_prev2 % r_prev1                   # Paso 1.2
        q_prev = (r_prev2 - r_i) // r_prev1       # Paso 1.3 (división exacta)
        s_i = s_prev2 - q_prev * s_prev1          # Paso 1.4
        t_i = t_prev2 - q_prev * t_prev1          # Paso 1.5

        # Verificación programática del invariante de Bézout por fila
        assert s_i * r0 + t_i * r1 == r_i, "Invariante de Bézout violado"

        if r_i == 0:
            # Condición de parada (WHILE): esta fila cierra el algoritmo
            steps.append(EEAStep(
                i=i, r=0, q=q_prev, s=s_i, t=t_i, kind="stop",
                explanation=_explain_stop(i, r_prev2, r_prev1, q_prev),
            ))
            break

        steps.append(EEAStep(
            i=i, r=r_i, q=q_prev, s=s_i, t=t_i, kind="iter",
            explanation=_explain_iter(
                i, r_prev2, r_prev1, q_prev, r_i,
                s_prev2, s_prev1, s_i,
                t_prev2, t_prev1, t_i,
                r0, r1,
            ),
        ))

        # Desplazamiento de registros para la siguiente iteración
        r_prev2, r_prev1 = r_prev1, r_i
        s_prev2, s_prev1 = s_prev1, s_i
        t_prev2, t_prev1 = t_prev1, t_i

    # ── Extracción de resultados (RETURN del pseudocódigo) ──
    # La penúltima fila (la anterior a r_i = 0) contiene el MCD y los
    # coeficientes finales: gcd = r_{i-1}, s = s_{i-1}, t = t_{i-1}
    final_step = steps[-2]
    gcd_val, s_final, t_final = final_step.r, final_step.s, final_step.t

    # ── Inverso modular positivo (solo si mcd == 1) ──
    inverse_exists = gcd_val == 1
    modular_inverse: int | None = None
    if inverse_exists:
        # t es el coeficiente de r1, luego t·r1 ≡ 1 (mod r0).
        # Se normaliza al rango [0, r0) para obtener el valor positivo.
        modular_inverse = t_final % r0

    return EEAResult(
        steps=steps,
        gcd=gcd_val,
        s=s_final,
        t=t_final,
        r0=r0,
        r1=r1,
        swapped=swapped,
        inverse_exists=inverse_exists,
        modular_inverse=modular_inverse,
        conclusion=_build_conclusion(
            gcd_val, s_final, t_final, r0, r1,
            swapped, modular_inverse, steps[-1].i,
        ),
    )
