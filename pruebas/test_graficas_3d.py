import pytest

from modelado.graficas_3d import graficar_superficie
from modelado.graficas_2d import graficar_biseccion_interactiva
from metodos.biseccion import biseccion


def test_superficie_3d_generada():
    fig = graficar_superficie("x^2+y^2", muestras=12)
    assert len(fig.data) == 1
    assert fig.data[0].z.shape == (12, 12)


def test_superficie_rechaza_sintaxis_arbitraria():
    with pytest.raises(ValueError):
        graficar_superficie("__import__('os').system('echo bad')")


def test_grafica_biseccion_muestra_marco_por_iteracion():
    resultado=biseccion("x^3 + 4*x^2 - 10",1,2,1e-6)
    fig=graficar_biseccion_interactiva("x^3 + 4*x^2 - 10",resultado)
    assert len(fig.frames)==resultado["iteraciones"]
    assert len(fig.layout.sliders[0].steps)==resultado["iteraciones"]
    assert len(fig.data)>=3
