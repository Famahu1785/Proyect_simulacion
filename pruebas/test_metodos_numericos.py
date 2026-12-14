import math

import pytest
import sympy as sp
from utilidades.expresiones import x
from utilidades.expresiones import configurar_unidad_angular, interpretar_expresion

from metodos.numericos import (
    ajuste_exponencial, ajuste_lineal, convertir_base, diferencias_divididas,
    falsa_posicion, interpolacion_lagrange, newton_raphson, secante,
    sistema_no_lineal, taylor, analizar_error, redondear_significativas, gauss_pivoteo,
)


@pytest.mark.parametrize("solver, args", [
    (newton_raphson, ("x^2-2", 1.0)),
    (secante, ("x^2-2", 1.0, 2.0)),
])
def test_metodos_abiertos_resuelven_raiz(solver, args):
    result = solver(*args)
    assert result["convergencia"]
    assert result["raiz"] == pytest.approx(math.sqrt(2), abs=1e-7)
    assert result["tabla"]


def test_falsa_posicion_y_rechazo_intervalo():
    result = falsa_posicion("x^2-2", 1, 2)
    assert result["raiz"] == pytest.approx(math.sqrt(2), abs=1e-7)
    assert result["cota_error"] is None
    assert result["error_aproximado"] is not None
    no_converge=falsa_posicion("x^2-2",1,2,max_iteraciones=1)
    assert not no_converge["convergencia"]
    with pytest.raises(ValueError):
        falsa_posicion("x^2+1", -1, 1)


def test_taylor_maclaurin():
    r = taylor("exp(x)", grado=4, punto=0.1)
    assert r["valor_aproximado"] == pytest.approx(1.1051708333)
    assert r["polinomio"].subs(x, 0) == 1


def test_interpolacion_y_diferencias():
    puntos = [(0, 1), (1, 3), (2, 5)]
    assert float(interpolacion_lagrange(puntos)["polinomio"].subs(x, 3)) == pytest.approx(7)
    r = diferencias_divididas(puntos)
    assert float(r["polinomio"].subs(x, 3)) == pytest.approx(7)


def test_ajustes_lineal_y_exponencial():
    r = ajuste_lineal([(0, 1), (1, 3), (2, 5)])
    assert r["intercepto"] == pytest.approx(1)
    assert r["pendiente"] == pytest.approx(2)
    assert r["r2"] == pytest.approx(1)
    e = ajuste_exponencial([(0, 2), (1, 2*math.e), (2, 2*math.e**2)])
    assert e["a"] == pytest.approx(2)
    assert e["b"] == pytest.approx(1)
    with pytest.raises(ValueError):
        ajuste_exponencial([(0, 0), (1, 1)])


def test_conversion_base():
    assert convertir_base("101101", 2, 10) == "45"
    assert convertir_base("-FF", 16, 2) == "-11111111"
    with pytest.raises(ValueError):
        convertir_base("2", 2, 10)


def test_newton_sistema_no_lineal():
    r = sistema_no_lineal(["x^2+y^2-5", "x-y-1"], [2, 1])
    assert r["convergencia"]
    assert r["solucion"] == pytest.approx([2, 1])


def test_error_redondeo_y_gauss():
    e=analizar_error(10,9.8)
    assert e["error_absoluto"] == pytest.approx(.2)
    assert e["error_porcentual"] == pytest.approx(2)
    assert analizar_error(0,.1)["error_relativo"] is None
    assert redondear_significativas(1234.56,3)["resultado"] == pytest.approx(1230)
    assert redondear_significativas(1234.56,3,"truncamiento")["resultado"] == pytest.approx(1230)
    assert gauss_pivoteo([[0,1],[2,1]],[1,3])["solucion"] == pytest.approx([1,1])
    with pytest.raises(ValueError):
        gauss_pivoteo([[1,2],[2,4]],[1,2])


def test_unidad_angular_persistible_en_parser():
    configurar_unidad_angular("Grados")
    assert float(interpretar_expresion("sin(90)")) == pytest.approx(1)
    assert float(interpretar_expresion("asin(1)")) == pytest.approx(90)
    configurar_unidad_angular("Radianes")
