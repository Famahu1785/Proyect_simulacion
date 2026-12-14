from database import almacen


def test_historial_y_preferencias_persisten(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "test.sqlite"))
    almacen.inicializar()
    almacen.guardar_ejercicio("2+2", "aritmetica", {"valor": 4})
    almacen.guardar_preferencia("tema", "Claro")
    assert almacen.listar_historial()[0]["consulta"] == "2+2"
    assert almacen.obtener_preferencias()["tema"] == "Claro"


def test_intentos_practica_relacionados(tmp_path, monkeypatch):
    monkeypatch.setenv("NUMLAB_DB_PATH", str(tmp_path / "test.sqlite"))
    almacen.inicializar()
    almacen.guardar_ejercicio_practica("Aritmética", "Básico", "1+1", "2", "suma")
    ejercicio = almacen.listar_ejercicios_practica()[0]
    almacen.guardar_intento(ejercicio["id"], "2", True)
    assert almacen.listar_ejercicios_practica()[0]["pregunta"] == "1+1"
