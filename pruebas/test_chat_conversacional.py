from streamlit.testing.v1 import AppTest
from pathlib import Path
import pytest

APP=Path(__file__).resolve().parents[1]/"app.py"


def test_dos_ejercicios_permanecen_visibles_y_se_pueden_recuperar(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "chat-app.sqlite"))
    at=AppTest.from_file(APP,default_timeout=30)
    at.session_state["pagina"]="Resolver ejercicios"
    at.session_state["modalidad"]="Respuesta inmediata"
    at.run()
    at.chat_input[0].set_value("Calcula 2 + 2").run()
    assert not at.exception
    at.chat_input[0].set_value("Resuelve x^2 - 2 = 0 en [1,2]").run()
    assert not at.exception
    assert any("Resultado: 4" in item.value for item in at.success)
    assert any("1.414" in item.value for item in at.success)

    reabierta=AppTest.from_file(APP,default_timeout=30)
    reabierta.session_state["pagina"]="Resolver ejercicios"
    reabierta.run()
    assert not reabierta.exception
    assert any("Calcula 2 + 2" in item.value for item in reabierta.markdown)


def test_cambio_inmediata_directa_guiada_y_regreso(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "modalidades.sqlite"))
    at=AppTest.from_file(APP,default_timeout=30)
    at.session_state["pagina"]="Resolver ejercicios"
    at.session_state["modalidad"]="Respuesta inmediata"
    at.run()
    at.chat_input[0].set_value("Resuelve x^2 - 2 = 0 en [1,2]").run()
    direct=next(button for button in at.button if button.label=="Ver procedimiento completo")
    direct.click().run()
    assert not at.exception
    guided=next(button for button in at.button if button.label=="Continuar con tutoría guiada")
    guided.click().run()
    assert not at.exception
    assert any("Paso 1" in item.value for item in at.subheader)
    immediate=next(button for button in at.button if button.label=="Ver respuesta inmediata")
    immediate.click().run()
    assert not at.exception
    assert any("x ≈" in item.value for item in at.success)


def test_ejercicio_guiado_pendiente_no_revela_resultado_al_iniciar_otro(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "sin-filtracion.sqlite"))
    at=AppTest.from_file(APP,default_timeout=30)
    at.session_state["pagina"]="Resolver ejercicios"
    at.session_state["modalidad"]="Solución guiada"
    at.run()
    at.chat_input[0].set_value("Resuelve x^2 - 2 = 0 en [1,2]").run()
    assert not at.exception
    primer_id=at.session_state["ejercicio_actual"]["chat_id"]
    assert not at.session_state["ejercicios_chat"][primer_id]["resultado_revelado"]
    next(button for button in at.button if button.label=="Sí, ya lo sé").click().run()
    assert at.session_state["conocimiento_previo"] is True
    at.chat_input[0].set_value("Resuelve x^2 - 3 = 0 en [1,2]").run()
    assert not at.exception
    visible="\n".join(
        [item.value for item in at.markdown]
        + [item.value for item in at.success]
        + [item.value for item in at.info]
    )
    assert "Resultado guardado: x ≈ 1.414" not in visible
    assert "1.414213" not in visible
    assert "Este ejercicio guiado sigue pendiente" in visible
    assert at.session_state["ejercicios_chat"][primer_id]["resultado"]["raiz"] == pytest.approx(2**0.5, abs=1e-6)
    assert at.session_state["ejercicios_chat"][primer_id]["_progreso"]["conocimiento_previo"] is True
    reabierta=AppTest.from_file(APP,default_timeout=30)
    reabierta.session_state["pagina"]="Resolver ejercicios"
    reabierta.run()
    assert not reabierta.exception
    visible_reabierto="\n".join(
        [item.value for item in reabierta.markdown]
        + [item.value for item in reabierta.success]
        + [item.value for item in reabierta.info]
    )
    assert "1.414213" not in visible_reabierto
    assert "Este ejercicio guiado sigue pendiente" in visible_reabierto
    next(button for button in at.button if button.label=="Retomar guiado").click().run()
    assert at.session_state["ejercicio_actual"]["chat_id"] == primer_id
    assert at.session_state["conocimiento_previo"] is True


def test_todas_las_secciones_abren_sin_excepciones(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "secciones.sqlite"))
    for pagina in (
        "Inicio", "Resolver ejercicios", "Repasar y practicar",
        "Calculadora numérica", "Visualizador 2D y 3D", "Material de apoyo",
        "Biblioteca matemática", "Historial", "Ajustes y accesibilidad",
    ):
        at=AppTest.from_file(APP,default_timeout=30)
        at.session_state["pagina"]=pagina
        at.run()
        assert not at.exception, f"Error al abrir {pagina}: {at.exception}"


def test_visualizador_dibuja_varias_funciones_desde_la_interfaz(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "visualizador.sqlite"))
    at=AppTest.from_file(APP,default_timeout=30)
    at.session_state["pagina"]="Visualizador 2D y 3D"
    at.run()
    at.text_area[0].set_value("sin(x)\ncos(x)").run()
    next(button for button in at.button if button.label=="Graficar").click().run()
    assert not at.exception
    assert len(at.get("plotly_chart")) == 1


def test_cambiar_tolerancia_recalcula_y_conserva_el_resultado_previo(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "tolerancia-chat.sqlite"))
    at=AppTest.from_file(APP,default_timeout=30)
    at.session_state["pagina"]="Resolver ejercicios"
    at.session_state["modalidad"]="Respuesta inmediata"
    at.run()
    at.chat_input[0].set_value("Paracaidista de 80 kg alcanza 40 m/s después de 10 segundos").run()
    assert not at.exception
    anterior=at.session_state["ejercicio_actual"]
    anterior_id=anterior["chat_id"]
    raiz_anterior=anterior["resultado"]["raiz"]
    at.chat_input[0].set_value("Cambia la tolerancia a 10^-9").run()
    assert not at.exception
    actualizado=at.session_state["ejercicio_actual"]
    assert actualizado["problema"]["tolerancia"] == pytest.approx(1e-9)
    assert actualizado["resultado"]["iteraciones"] > anterior["resultado"]["iteraciones"]
    assert anterior_id in at.session_state["ejercicios_chat"]
    assert at.session_state["ejercicios_chat"][anterior_id]["resultado"]["raiz"] == raiz_anterior
