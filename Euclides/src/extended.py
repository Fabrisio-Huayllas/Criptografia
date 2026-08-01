from __future__ import annotations


def obtener_divisiones(a: int, b: int) -> list[tuple[int, int, int, int]]:
    """
    Devuelve todas las divisiones del algoritmo de Euclides.
    Cada tupla contiene: (dividendo, divisor, cociente, residuo)
    """
    divisiones: list[tuple[int, int, int, int]] = []

    while b != 0:
        q = a // b
        r = a % b
        divisiones.append((a, b, q, r))
        a, b = b, r

    return divisiones


def euclides_extendido(a: int, b: int) -> tuple[int, int, int]:
    """
    Función matemática pura.
    Devuelve: MCD, x, y (donde a*x + b*y = MCD)
    """
    if b == 0:
        return a, 1, 0

    mcd, x1, y1 = euclides_extendido(b, a % b)

    x = y1
    y = x1 - (a // b) * y1

    return mcd, x, y


def generar_pasos_euclides(a: int, b: int) -> list[str]:
    """
    Genera la explicacion paso a paso del algoritmo.
    """
    pasos = ["--- ETAPA 1: IDA ---"]
    divisiones = obtener_divisiones(a, b)

    if not divisiones:
        pasos.append(f"Base: MCD = {a}")
        pasos.append("")
        pasos.append("--- ETAPA 2: VUELTA ---")
        pasos.append(f"{a} = {a}*1 + 0")
        return pasos

    ecuaciones: dict[int, tuple[int, int, int]] = {}

    for dividendo, divisor, cociente, residuo in divisiones:
        pasos.append(f"{dividendo} = {divisor}*{cociente} + {residuo}")

        if residuo != 0 and cociente != 0:
            ecuaciones[residuo] = (dividendo, cociente, divisor)

    mcd = divisiones[-1][1]

    pasos.append(f"Base: MCD = {mcd}")
    pasos.append("")
    pasos.append("--- ETAPA 2: VUELTA ---")

    if mcd not in ecuaciones:
        return pasos

    a0, q0, b0 = ecuaciones[mcd]
    expresion = f"{mcd} = {a0} - {q0}*({b0})"
    pasos.append(expresion)

    sustituidos: set[int] = set()

    while True:
        hubo_cambio = False

        for residuo in sorted(ecuaciones.keys(), reverse=True):
            if residuo in sustituidos:
                continue

            texto = f"({residuo})"
            if texto not in expresion:
                continue

            aa, qq, bb = ecuaciones[residuo]
            reemplazo = f"({aa} - {qq}*({bb}))"

            expresion = expresion.replace(texto, reemplazo, 1)
            pasos.append(expresion)
            sustituidos.add(residuo)
            hubo_cambio = True
            break

        if not hubo_cambio:
            break

    return pasos
