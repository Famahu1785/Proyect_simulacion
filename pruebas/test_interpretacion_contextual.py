import pytest

from asistente.ecuaciones import extraer_ecuacion, normalizar_texto_matematico
from asistente.motor_local import resolver_local
from database.conocimiento import buscar_conocimiento, inicializar_conocimiento
from database import almacen
from database.conversaciones import (
    cargar_conversacion,
    crear_conversacion,
    guardar_mensaje,
    guardar_resolucion,
    inicializar_conversaciones,
)


@pytest.mark.parametrize("consulta", [
    "Determine el coeficiente de resistencia del aire para un paracaidista de 80 kg que alcanza 40 m/s después de 10 segundos.",
    "Un paracaidista pesa, en términos de masa, 80 kg. A los 10 segundos su velocidad es de 40 m/s. Halle c mediante bisección.",
    "Utilizando el modelo de caída con resistencia lineal, encuentre c para m=80, t=10, v=40 y g=9.81.",
    "¿Cuánto vale c si la masa es de 80 kilogramos y alcanza una velocidad de 40 metros por segundo en 10 segundos?",
])
def test_variantes_enunciado_paracaidista(consulta):
    resultado = resolver_local(consulta)
    assert resultado["exito"]
    assert resultado["modelo_contextual"]
    assert resultado["resultado"]["raiz"] == pytest.approx(17.387531, abs=1e-5)
    assert resultado["problema"]["intervalo"][0] < resultado["resultado"]["raiz"] < resultado["problema"]["intervalo"][1]
    assert abs(resultado["resultado"]["verificacion_modelo"]["residuo_m_s"]) < 1e-6


def test_notacion_f_x_intervalo_y_tolerancia():
    consulta = "Resuelve f(x) = x - 2^(-x) = 0 en [0,1] con tolerancia 10^(-5)."
    ecuacion = extraer_ecuacion(consulta)
    assert ecuacion is not None
    assert [str(v) for v in ecuacion["variables"]] == ["x"]
    assert "[0,1]" in normalizar_texto_matematico(consulta)
    resultado = resolver_local("Utilice el método de bisección para " + consulta)
    assert resultado["exito"]
    assert resultado["datos"]["a"] == 0
    assert resultado["datos"]["b"] == 1
    assert resultado["resultado"]["raiz"] == pytest.approx(0.6411857, abs=1e-5)


def test_igualdad_explicita_del_modelo_resuelve_coeficiente():
    resultado = resolver_local("Resuelve la ecuación 784.8/c*(1-exp(-c/8)) = 40 mediante bisección, tolerancia 10⁻⁶.")
    assert resultado["exito"]
    assert resultado["resultado"]["raiz"] == pytest.approx(17.387531, abs=1e-6)


def test_contexto_recalcula_si_cambia_la_masa():
    inicial = resolver_local("paracaidista de 80 kg alcanza 40 m/s después de 10 segundos")
    actualizado = resolver_local("Cambia la masa a 100 kg", inicial["problema"])
    assert actualizado["exito"]
    assert actualizado["problema"]["datos"]["m"]["valor"] == 100
    assert actualizado["resultado"]["raiz"] != pytest.approx(inicial["resultado"]["raiz"])


def test_contexto_recalcula_si_cambia_la_tolerancia():
    inicial = resolver_local("paracaidista de 80 kg alcanza 40 m/s después de 10 segundos")
    actualizado = resolver_local("Cambia la tolerancia a 10^-9", inicial["problema"])
    assert actualizado["exito"]
    assert actualizado["problema"]["tolerancia"] == pytest.approx(1e-9)
    assert actualizado["resultado"]["iteraciones"] > inicial["resultado"]["iteraciones"]


def test_migracion_y_busqueda_de_conocimiento_son_repetibles(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "conocimiento.sqlite"))
    inicializar_conocimiento()
    inicializar_conocimiento()
    modelos = buscar_conocimiento("resistencia lineal paracaidista", tipo="modelo")
    assert len(modelos) == 1
    assert modelos[0]["id"] == "modelo.caida_resistencia_lineal"
    with almacen.conectar() as db:
        assert db.execute("SELECT COUNT(*) FROM conocimiento").fetchone()[0] == 92
    inicializar_conocimiento()
    with almacen.conectar() as db:
        assert db.execute("SELECT COUNT(*) FROM conocimiento").fetchone()[0] == 92
    assert any("Maclaurin" in row["titulo"] for row in buscar_conocimiento("Maclaurin seno", limite=20))


def test_sistema_hidraulico_con_variables_auxiliares_sin_modelo_registrado():
    consulta = """Q = (1/n)*A*R^(2/3)*S^(1/2)
A = b*h + z*h^2
P = b + 2*h*sqrt(1+z^2)
R = A/P
Q = 12 m^3/s
n = 0.015
b = 2 m
z = 1.5
S = 0.001
Determine la profundidad h mediante bisección con tolerancia 10^-6."""
    resultado = resolver_local(consulta)
    assert resultado["exito"]
    assert resultado["problema"]["incognita"] == "h"
    assert resultado["resultado"]["raiz"] == pytest.approx(1.4904569, abs=1e-5)


def test_chat_rechaza_intervalo_que_cruza_discontinuidad():
    resultado=resolver_local("Resuelve f(x)=1/(x-1)=0 en [0,2] por bisección")
    assert not resultado["exito"]
    assert "continua" in resultado["mensaje"].lower()


def test_sistema_nuevo_sin_registro_y_restriccion_de_dominio():
    consulta = """U = 3q + 2
W = sqrt(U+4)
F = exp(-q/2) + W
F = 5
Determine q mediante bisección con tolerancia 10^-6 y q >= 1."""
    resultado = resolver_local(consulta)
    assert resultado["exito"]
    assert resultado["problema"]["incognita"] == "q"
    assert resultado["problema"]["intervalo"][0] >= 1
    assert resultado["resultado"]["raiz"] == pytest.approx(6.18254, abs=1e-4)


def test_producto_implicito_de_simbolos_declarados():
    consulta="""F = gm/c
F = 10
g = 2
m = 15
Encuentra c por bisección en [2,4]."""
    resultado=resolver_local(consulta)
    assert resultado["exito"]
    assert resultado["problema"]["incognita"]=="c"
    assert resultado["resultado"]["raiz"]==pytest.approx(3)


def test_sistema_auxiliar_con_dependencia_circular_se_reporta():
    consulta = """A = B + 1
B = A - 1
F = A + q
F = 5
Determine q por bisección."""
    resultado = resolver_local(consulta)
    assert not resultado["exito"]
    assert "circular" in resultado["mensaje"].lower()


def test_conversaciones_y_resoluciones_persisten_en_sqlite_temporal(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "chat.sqlite"))
    almacen.inicializar()
    inicializar_conocimiento()
    inicializar_conversaciones()
    crear_conversacion("conv-1")
    guardar_mensaje("conv-1","user","Resolver x=2")
    resultado=resolver_local("Resuelve x = 2 en [1,3]")
    guardar_resolucion("conv-1","ej-1","Resuelve x=2","Respuesta inmediata",resultado,{"paso_actual":2,"respuesta_validada":True})
    mensajes,ejercicios=cargar_conversacion("conv-1")
    assert mensajes[0]["contenido"]=="Resolver x=2"
    assert ejercicios["ej-1"]["resultado"]["resultado"]["raiz"]==pytest.approx(2)
    assert ejercicios["ej-1"]["progreso"]["paso_actual"]==2
