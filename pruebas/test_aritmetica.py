import pytest

from matematicas.aritmetica import resolver_aritmetica


def test_suma():

    resultado = resolver_aritmetica("15 + 8")

    assert resultado["resultado_exacto"] == "23"


def test_resta():

    resultado = resolver_aritmetica("20 - 7")

    assert resultado["resultado_exacto"] == "13"


def test_multiplicacion():

    resultado = resolver_aritmetica("8 * 9")

    assert resultado["resultado_exacto"] == "72"


def test_division():

    resultado = resolver_aritmetica("25 / 4")

    assert resultado["resultado_exacto"] == "25/4"

    assert resultado["resultado_decimal"] == 6.25


def test_fracciones():

    resultado = resolver_aritmetica("1/2 + 3/4")

    assert resultado["resultado_exacto"] == "5/4"


def test_potencia():

    resultado = resolver_aritmetica("2^8")

    assert resultado["resultado_exacto"] == "256"


def test_raiz_cuadrada():

    resultado = resolver_aritmetica("sqrt(144)")

    assert resultado["resultado_exacto"] == "12"


def test_valor_absoluto():

    resultado = resolver_aritmetica("abs(-15)")

    assert resultado["resultado_exacto"] == "15"


def test_jerarquia_operaciones():

    resultado = resolver_aritmetica("2 + 3 * 4")

    assert resultado["resultado_exacto"] == "14"


def test_parentesis():

    resultado = resolver_aritmetica("(2 + 3) * 4")

    assert resultado["resultado_exacto"] == "20"


def test_operacion_combinada():

    resultado = resolver_aritmetica(
        "8 + 2 * (5^2 - 3)"
    )

    assert resultado["resultado_exacto"] == "52"

    assert resultado["cantidad_pasos"] == 4


def test_seno():

    resultado = resolver_aritmetica("sen(pi/2)")

    assert resultado["resultado_exacto"] == "1"


def test_coseno():

    resultado = resolver_aritmetica("cos(0)")

    assert resultado["resultado_exacto"] == "1"


def test_logaritmo():

    resultado = resolver_aritmetica("ln(e)")

    assert resultado["resultado_exacto"] == "1"


def test_division_entre_cero():

    with pytest.raises(ValueError):

        resolver_aritmetica("10/0")


def test_raiz_negativa():

    with pytest.raises(ValueError):

        resolver_aritmetica("sqrt(-4)")


def test_variable_no_permitida():

    with pytest.raises(ValueError):

        resolver_aritmetica("x + 5")


def test_expresion_invalida():

    with pytest.raises(ValueError):

        resolver_aritmetica("2 + * 3")


def test_potencia_excesiva():

    with pytest.raises(ValueError):

        resolver_aritmetica("2^100000")


def test_expresion_vacia():

    with pytest.raises(ValueError):

        resolver_aritmetica("")