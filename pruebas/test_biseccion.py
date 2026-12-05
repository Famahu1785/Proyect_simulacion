import math
import pytest

from metodos.biseccion import biseccion


def test_raiz_cuadrada_cinco():

    resultado = biseccion(
        "x^2 - 5",
        2,
        3,
        0.0001
    )

    assert resultado["convergencia"]

    assert abs(
        resultado["raiz"] - math.sqrt(5)
    ) <= 0.0001


def test_ejercicio_taller_tres():

    resultado = biseccion(
        "x - 2^(-x)",
        0,
        1,
        0.00001
    )

    assert resultado["convergencia"]

    assert resultado["iteraciones"] == 17

    assert resultado["cota_error"] <= 0.00001

    assert abs(
        resultado["raiz"] - 0.6411857445
    ) <= 0.00001


def test_intervalo_sin_cambio_signo():

    with pytest.raises(ValueError):

        biseccion(
            "x^2 + 1",
            0,
            2
        )


def test_intervalo_invalido():

    with pytest.raises(ValueError):

        biseccion(
            "x^2 - 5",
            3,
            2
        )


def test_tolerancia_invalida():

    with pytest.raises(ValueError):

        biseccion(
            "x^2 - 5",
            2,
            3,
            0
        )


def test_raiz_en_extremo():

    resultado = biseccion(
        "x - 2",
        2,
        4
    )

    assert resultado["raiz"] == 2
    assert resultado["convergencia"]
    assert resultado["cota_error"] == 0


def test_limite_iteraciones():

    resultado = biseccion(
        "x^2 - 5",
        2,
        3,
        0.00000001,
        max_iteraciones=2
    )

    assert resultado["iteraciones"] == 2
    assert not resultado["convergencia"]