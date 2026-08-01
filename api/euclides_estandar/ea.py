from __future__ import annotations
from dataclasses import dataclass
from typing import Literal

@dataclass(frozen=True)
class EAStep:
    """Una fila de la traza del algoritmo de Euclides clásico."""
    i: int                 # Número de iteración
    dividend: int          # Dividendo (r_prev2)
    divisor: int           # Divisor (r_prev1)
    q: int                 # Cociente
    r: int                 # Residuo
    explanation: str       # Narración del paso

@dataclass(frozen=True)
class EAResult:
    """Resultados del Algoritmo de Euclides estándar."""
    steps: list[EAStep]
    gcd: int
    r0: int
    r1: int
    swapped: bool
    conclusion: str

def run_ea(r0: int, r1: int) -> EAResult:
    """
    Ejecuta el Algoritmo de Euclides estándar sobre enteros positivos.
    """
    if r0 <= 0 or r1 <= 0:
        raise ValueError("Ambos valores deben ser enteros estrictamente positivos.")

    # Precondición: el primer número debe ser mayor o igual al segundo
    swapped = r0 < r1
    if swapped:
        r0, r1 = r1, r0

    steps: list[EAStep] = []
    
    # Variables iterativas
    a, b = r0, r1
    i = 1

    while True:
        # División entera: a = q * b + r
        q = a // b
        r = a % b
        
        explanation = (
            f"Iteración i = {i}: Dividimos {a} ÷ {b}. "
            f"La división entera nos da un cociente q = {q} y un residuo r = {r} "
            f"({a} = {q}·{b} + {r})."
        )
        
        steps.append(EAStep(
            i=i, dividend=a, divisor=b, q=q, r=r, explanation=explanation
        ))
        
        if r == 0:
            break
            
        # Desplazamiento para la siguiente iteración
        a, b = b, r
        i += 1

    # El MCD es el último divisor (b) que produjo un residuo de 0
    gcd_val = b
    
    conclusion = (
        f"Como el residuo de la iteración {i} es 0, el algoritmo se detiene. "
        f"El Máximo Común Divisor (MCD) es el último residuo distinto de cero "
        f"(o el divisor de la última operación), por lo tanto mcd({r0}, {r1}) = {gcd_val}."
    )

    return EAResult(
        steps=steps,
        gcd=gcd_val,
        r0=r0,
        r1=r1,
        swapped=swapped,
        conclusion=conclusion
    )