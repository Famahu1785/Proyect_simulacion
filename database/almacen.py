from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path


def ruta_base_datos():
    ruta = os.environ.get("NUMLAB_DB_PATH")
    return Path(ruta) if ruta else Path(__file__).resolve().parent / "numlab.sqlite3"


def conectar():
    ruta = ruta_base_datos()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(ruta, timeout=10)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys=ON")
    return conexion


def inicializar():
    with conectar() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS ejercicios (
            id INTEGER PRIMARY KEY, fecha TEXT NOT NULL DEFAULT (datetime('now','localtime')),
            consulta TEXT NOT NULL, metodo TEXT NOT NULL, resultado TEXT NOT NULL,
            exitoso INTEGER NOT NULL DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS preferencias (
            clave TEXT PRIMARY KEY, valor TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS ejercicios_practica (
            id INTEGER PRIMARY KEY, tema TEXT NOT NULL, dificultad TEXT NOT NULL,
            pregunta TEXT NOT NULL, respuesta TEXT NOT NULL, explicacion TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS intentos_practica (
            id INTEGER PRIMARY KEY, ejercicio_id INTEGER NOT NULL REFERENCES ejercicios_practica(id),
            respuesta TEXT NOT NULL, correcta INTEGER NOT NULL,
            fecha TEXT NOT NULL DEFAULT (datetime('now','localtime'))
        );
        CREATE INDEX IF NOT EXISTS idx_ejercicios_fecha ON ejercicios(fecha DESC);
        CREATE INDEX IF NOT EXISTS idx_ejercicios_metodo ON ejercicios(metodo);
        CREATE INDEX IF NOT EXISTS idx_intentos_ejercicio ON intentos_practica(ejercicio_id);
        """)


def guardar_ejercicio(consulta, metodo, resultado, exitoso=True):
    with conectar() as db:
        cur = db.execute("INSERT INTO ejercicios(consulta, metodo, resultado, exitoso) VALUES(?,?,?,?)",
                         (str(consulta), str(metodo), json.dumps(resultado, ensure_ascii=False, default=str), int(exitoso)))
        return cur.lastrowid


def listar_historial(limite=200):
    with conectar() as db:
        return [dict(r) for r in db.execute("SELECT * FROM ejercicios ORDER BY id DESC LIMIT ?", (int(limite),))]


def borrar_historial():
    with conectar() as db:
        db.execute("DELETE FROM ejercicios")


def borrar_ejercicio(ejercicio_id):
    with conectar() as db:
        db.execute("DELETE FROM ejercicios WHERE id=?", (int(ejercicio_id),))


def obtener_preferencias():
    with conectar() as db:
        return {r["clave"]: json.loads(r["valor"]) for r in db.execute("SELECT * FROM preferencias")}


def guardar_preferencia(clave, valor):
    with conectar() as db:
        db.execute("INSERT INTO preferencias(clave,valor) VALUES(?,?) ON CONFLICT(clave) DO UPDATE SET valor=excluded.valor",
                   (clave, json.dumps(valor, ensure_ascii=False)))


def restaurar_preferencias():
    with conectar() as db:
        db.execute("DELETE FROM preferencias")


def guardar_ejercicio_practica(tema, dificultad, pregunta, respuesta, explicacion):
    with conectar() as db:
        db.execute("INSERT INTO ejercicios_practica(tema,dificultad,pregunta,respuesta,explicacion) VALUES(?,?,?,?,?) ON CONFLICT DO NOTHING",
                   (tema, dificultad, pregunta, respuesta, explicacion))


def listar_ejercicios_practica(tema=None, dificultad=None):
    query = "SELECT * FROM ejercicios_practica WHERE 1=1"
    args = []
    if tema:
        query += " AND tema=?"; args.append(tema)
    if dificultad:
        query += " AND dificultad=?"; args.append(dificultad)
    with conectar() as db:
        return [dict(r) for r in db.execute(query + " ORDER BY id", args)]


def guardar_intento(ejercicio_id, respuesta, correcta):
    with conectar() as db:
        db.execute("INSERT INTO intentos_practica(ejercicio_id,respuesta,correcta) VALUES(?,?,?)",
                   (int(ejercicio_id), respuesta, int(correcta)))
