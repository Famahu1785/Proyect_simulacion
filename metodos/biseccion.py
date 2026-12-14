import math

from utilidades.expresiones import crear_funcion, validar_continuidad_intervalo


def evaluar_funcion(funcion, valor):

    resultado = float(funcion(valor))

    if not math.isfinite(resultado):
        raise ValueError(
            "La función no tiene un valor real finito."
        )

    return resultado


def biseccion(
    expresion,
    a,
    b,
    tolerancia=0.00001,
    max_iteraciones=1000
):

    # ======================================
    # 1. VALIDAR DATOS
    # ======================================

    a = float(a)
    b = float(b)
    tolerancia = float(tolerancia)

    if not all(map(math.isfinite, [a, b, tolerancia])):
        raise ValueError("Los datos deben ser valores finitos.")

    if a >= b:
        raise ValueError("El límite a debe ser menor que b.")

    if tolerancia <= 0:
        raise ValueError("La tolerancia debe ser positiva.")

    if max_iteraciones < 1:
        raise ValueError(
            "Debe permitirse al menos una iteración."
        )

    # ======================================
    # 2. CREAR LA FUNCIÓN
    # ======================================

    expresion_simbolica, funcion = crear_funcion(expresion)

    a_inicial = a
    b_inicial = b

    fa = evaluar_funcion(funcion, a)
    fb = evaluar_funcion(funcion, b)

    fa_inicial = fa
    fb_inicial = fb

    # ======================================
    # 3. CALCULAR ITERACIONES TEÓRICAS
    # ======================================

    iteraciones_teoricas = max(
        1,
        math.ceil(
            math.log2((b - a) / tolerancia)
        )
    )

    # Estructura general del resultado

    resultado = {
        "metodo": "Bisección",
        "funcion": str(expresion_simbolica),
        "a_inicial": a_inicial,
        "b_inicial": b_inicial,
        "fa_inicial": fa_inicial,
        "fb_inicial": fb_inicial,
        "tolerancia": tolerancia,
        "iteraciones_teoricas": iteraciones_teoricas,
        "iteraciones": 0,
        "tabla": [],
        "raiz": None,
        "cota_error": None,
        "convergencia": False
    }

    # ======================================
    # 4. VERIFICAR EL INTERVALO
    # ======================================

    if fa == 0 or fb == 0:

        resultado["raiz"] = a if fa == 0 else b
        resultado["cota_error"] = 0
        resultado["convergencia"] = True
        resultado["iteraciones_teoricas"] = 0

        return resultado

    if (fa > 0) == (fb > 0):

        raise ValueError(
            "No existe un cambio de signo "
            "entre los extremos del intervalo."
        )

    validar_continuidad_intervalo(expresion_simbolica, a, b)

    # ======================================
    # 5. EJECUTAR EL MÉTODO
    # ======================================

    p_anterior = None

    for n in range(1, max_iteraciones + 1):

        p = a + (b - a) / 2

        fp = evaluar_funcion(funcion, p)

        cota_error = (b - a) / 2

        error_absoluto = None
        error_relativo = None

        if p_anterior is not None:

            error_absoluto = abs(p - p_anterior)

            if p != 0:

                error_relativo = abs(
                    (p - p_anterior) / p
                )

        # Guardar información de la iteración

        resultado["tabla"].append({
            "n": n,
            "a": a,
            "b": b,
            "p": p,
            "f(a)": fa,
            "f(b)": fb,
            "f(p)": fp,
            "error_absoluto": error_absoluto,
            "error_relativo": error_relativo,
            "cota_error": cota_error
        })

        resultado["raiz"] = p
        resultado["iteraciones"] = n
        resultado["cota_error"] = cota_error

        # ==================================
        # 6. CRITERIO DE PARADA
        # ==================================

        if fp == 0:

            resultado["cota_error"] = 0
            resultado["convergencia"] = True

            break

        if cota_error <= tolerancia:

            resultado["convergencia"] = True

            break

        # Detectar límite de precisión numérica
        if p == a or p == b:
            break

        # ==================================
        # 7. ACTUALIZAR EL INTERVALO
        # ==================================

        if (fa > 0) != (fp > 0):

            b = p
            fb = fp

        else:

            a = p
            fa = fp

        p_anterior = p

    return resultado
