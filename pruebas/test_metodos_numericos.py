import math

import pytest
import sympy as sp
from utilidades.expresiones import x
from utilidades.expresiones import configurar_unidad_angular, interpretar_expresion
from metodos.biseccion import biseccion

from metodos.numericos import (
    ajuste_exponencial, ajuste_lineal, convertir_base, diferencias_divididas,
    falsa_posicion, interpolacion_lagrange, newton_raphson, secante,
    sistema_no_lineal, taylor, analizar_error, redondear_significativas, gauss_pivoteo,
    _raiz,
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


@pytest.mark.parametrize("solver", [biseccion, lambda expr, a, b, tol: _raiz(expr, a, b, tol, metodo="biseccion")])
def test_biseccion_rechaza_cambio_de_signo_por_discontinuidad(solver):
    with pytest.raises(ValueError, match="continua"):
        solver("1/(x-1.1)", 0, 2, 1e-6)


def test_falsa_posicion_rechaza_cambio_de_signo_por_discontinuidad():
    with pytest.raises(ValueError, match="continua"):
        falsa_posicion("1/(x-1.1)", 0, 2, 1e-6)


def test_biseccion_de_aceptacion_informa_cota_y_convergencia():
    resultado=biseccion("x^2-5",2,3,1e-6)
    assert resultado["convergencia"] is True
    assert resultado["raiz"] == pytest.approx(math.sqrt(5),abs=1e-6)
    assert resultado["cota_error"] <= 1e-6
    assert resultado["iteraciones"] == 20


def test_taylor_maclaurin():
    r = taylor("exp(x)", grado=4, punto=0.1)
    assert r["valor_aproximado"] == pytest.approx(1.1051708333)
    assert r["polinomio"].subs(x, 0) == 1


def test_interpolacion_y_diferencias():
    puntos = [(0, 1), (1, 3), (2, 7)]
    polinomio=interpolacion_lagrange(puntos)["polinomio"]
    assert sp.expand(polinomio-(x**2+x+1)) == 0
    assert [float(polinomio.subs(x,v)) for v,_ in puntos] == pytest.approx([y for _,y in puntos])
    r = diferencias_divididas(puntos)
    assert [float(r["polinomio"].subs(x,v)) for v,_ in puntos] == pytest.approx([y for _,y in puntos])


def test_ajustes_lineal_y_exponencial():
    r = ajuste_lineal([(1,3),(2,5),(3,7),(4,9),(5,11)])
    assert r["intercepto"] == pytest.approx(1)
    assert r["pendiente"] == pytest.approx(2)
    assert r["r2"] == pytest.approx(1)
    assert r["solucion_ecuaciones_normales"] == pytest.approx([1,2])
    assert r["sumatorias"]["rmse"] < 1e-7
    e = ajuste_exponencial([(0,2),(1,4),(2,8),(3,16)])
    assert e["a"] == pytest.approx(2)
    assert e["b"] == pytest.approx(math.log(2))
    assert e["r2"] == pytest.approx(1)
    assert e["r2_log"] == pytest.approx(1)
    with pytest.raises(ValueError):
        ajuste_exponencial([(0, 0), (1, 1)])


def test_r_cuadrado_no_se_informa_si_la_varianza_es_cero():
    assert ajuste_lineal([(0, 4), (1, 4), (2, 4)])["r2"] is None
    assert ajuste_exponencial([(0, 4), (1, 4), (2, 4)])["r2"] is None


def test_conversion_base():
    assert convertir_base("101101", 2, 10) == "45"
    assert convertir_base("-FF", 16, 2) == "-11111111"
    with pytest.raises(ValueError):
        convertir_base("2", 2, 10)


def test_newton_sistema_no_lineal():
    r = sistema_no_lineal(["x^2+y^2-5", "x-y-1"], [2, 1])
    assert r["convergencia"]
    assert r["solucion"] == pytest.approx([2, 1])


def test_derivada_simbólica_de_aceptación():
    funcion=interpretar_expresion("3*x^4-2*x^2+5")
    assert sp.diff(funcion,x) == 12*x**3-4*x


def test_sistema_lineal_de_aceptación_por_gauss():
    resultado=gauss_pivoteo([[2,1],[1,3]],[5,5])
    assert resultado["solucion"] == pytest.approx([2,1])
    assert resultado["residuo"] == pytest.approx(0,abs=1e-12)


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
