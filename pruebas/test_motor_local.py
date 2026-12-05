from asistente.motor_local import resolver_local


def test_operacion_directa():

    resultado = resolver_local("15 + 8")

    assert resultado["exito"]

    assert resultado["metodo"] == "aritmetica"

    assert resultado["resultado"]["resultado_exacto"] == "23"


def test_consulta_natural():

    resultado = resolver_local(
        "¿Cuánto es 8 + 2 * (5^2 - 3)?"
    )

    assert resultado["exito"]

    assert resultado["resultado"]["resultado_exacto"] == "52"


def test_raiz_cuadrada_texto():

    resultado = resolver_local(
        "Calcula la raíz cuadrada de 144"
    )

    assert resultado["exito"]

    assert resultado["resultado"]["resultado_exacto"] == "12"


def test_fracciones():

    resultado = resolver_local(
        "Calcula 1/2 + 3/4"
    )

    assert resultado["exito"]

    assert resultado["resultado"]["resultado_exacto"] == "5/4"


def test_trigonometria():

    resultado = resolver_local(
        "Calcula sen(pi/2)"
    )

    assert resultado["exito"]

    assert resultado["resultado"]["resultado_exacto"] == "1"


def test_biseccion_integrada():

    resultado = resolver_local(
        "Utilice el método de bisección "
        "para resolver f(x) = x - 2^(-x) = 0 "
        "en el intervalo [0,1], "
        "con tolerancia de 10^(-5)."
    )

    assert resultado["exito"]

    assert resultado["metodo"] == "biseccion"

    assert resultado["resultado"]["convergencia"]

    assert resultado["resultado"]["iteraciones"] == 17


def test_division_entre_cero():

    resultado = resolver_local(
        "Calcula 10/0"
    )

    assert not resultado["exito"]


def test_metodo_no_implementado():

    resultado = resolver_local(
        "Calcula la derivada de x^2"
    )

    assert not resultado["exito"]


def test_consulta_no_reconocida():

    resultado = resolver_local(
        "Hola, cómo estás"
    )

    assert not resultado["exito"]


def test_biseccion_incompleta():

    resultado = resolver_local(
        "Resuelve por bisección f(x) = x^2 - 5"
    )

    assert not resultado["exito"]