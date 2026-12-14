from streamlit.testing.v1 import AppTest
from pathlib import Path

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
