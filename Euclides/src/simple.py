def euclides(a: int, b: int, steps: list[str] | None = None) -> int:
    """
    Calcula el máximo común divisor de a y b
    usando el algoritmo de Euclides recursivo.

    Registra los pasos del algoritmo.
    """
    if b == 0:
        if steps is not None:
            steps.append(f"MCD = {a}")
        return a

    if steps is not None:
        # Cociente
        q = a // b

        # Residuo
        r = a % b
        steps.append(f"{a} = {b}*{q} + {r}")

    return euclides(b, a % b, steps)
