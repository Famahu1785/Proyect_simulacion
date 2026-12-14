"""Persistencia local de conversaciones y resoluciones matemáticas."""
from __future__ import annotations

import json
from pathlib import Path

from database.almacen import conectar


def inicializar_conversaciones():
    migration=Path(__file__).resolve().parent/"migrations"/"003_conversaciones.sql"
    with conectar() as db:
        db.executescript(migration.read_text(encoding="utf-8"))


def crear_conversacion(identificador,titulo="Nueva conversación"):
    with conectar() as db:
        db.execute("INSERT OR IGNORE INTO conversaciones(id,titulo) VALUES(?,?)",(str(identificador),str(titulo)))


def guardar_mensaje(conversacion_id,rol,contenido,ejercicio_id=None):
    if rol not in {"user","assistant","system"}:
        raise ValueError("Rol de mensaje no admitido.")
    with conectar() as db:
        cur=db.execute("INSERT INTO mensajes_chat(conversacion_id,rol,contenido,ejercicio_id) VALUES(?,?,?,?)",
                       (str(conversacion_id),rol,str(contenido),str(ejercicio_id) if ejercicio_id is not None else None))
        db.execute("UPDATE conversaciones SET actualizada=datetime('now','localtime') WHERE id=?",(str(conversacion_id),))
        if rol=="user":
            db.execute("UPDATE conversaciones SET titulo=? WHERE id=? AND titulo='Nueva conversación'",(str(contenido).strip().replace("\n"," ")[:64] or "Nueva conversación",str(conversacion_id)))
        return cur.lastrowid


def guardar_resolucion(conversacion_id,ejercicio_id,enunciado,modalidad,resultado,progreso=None):
    with conectar() as db:
        db.execute("""INSERT INTO resoluciones_chat(id,conversacion_id,enunciado,modalidad,resultado_json,progreso_json)
            VALUES(?,?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET modalidad=excluded.modalidad,
            resultado_json=excluded.resultado_json,progreso_json=excluded.progreso_json,fecha=datetime('now','localtime')""",
            (str(ejercicio_id),str(conversacion_id),str(enunciado),str(modalidad),
             json.dumps(resultado,ensure_ascii=False,default=str),json.dumps(progreso or {},ensure_ascii=False,default=str)))


def cargar_conversacion(conversacion_id):
    with conectar() as db:
        messages=[dict(row) for row in db.execute("SELECT id,rol,contenido,ejercicio_id,fecha FROM mensajes_chat WHERE conversacion_id=? ORDER BY id",(str(conversacion_id),))]
        rows=db.execute("SELECT id,enunciado,modalidad,resultado_json,progreso_json FROM resoluciones_chat WHERE conversacion_id=? ORDER BY rowid",(str(conversacion_id),)).fetchall()
    exercises={}
    for row in rows:
        exercise=dict(row)
        exercise["resultado"]=json.loads(exercise.pop("resultado_json"))
        exercise["progreso"]=json.loads(exercise.pop("progreso_json"))
        exercises[exercise["id"]]=exercise
    return messages,exercises


def ultima_conversacion():
    with conectar() as db:
        row=db.execute("SELECT id FROM conversaciones ORDER BY actualizada DESC,creada DESC LIMIT 1").fetchone()
    return row["id"] if row else None


def listar_conversaciones(limite=50):
    with conectar() as db:
        return [dict(row) for row in db.execute("SELECT id,titulo,creada,actualizada FROM conversaciones ORDER BY actualizada DESC LIMIT ?",(max(1,min(int(limite),200)),))]

\n