"""Repositorio de conocimiento local; los registros nunca ejecutan código."""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from database.almacen import conectar


def inicializar_conocimiento():
    with conectar() as db:
        migration=Path(__file__).resolve().parent/"migrations"/"002_conocimiento.sql"
        db.executescript(migration.read_text(encoding="utf-8"))
        try:
            db.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS conocimiento_fts USING fts5(
                id UNINDEXED, titulo, etiquetas, contenido, tokenize='unicode61 remove_diacritics 2'
            )""")
            db.executescript("""
                CREATE TRIGGER IF NOT EXISTS conocimiento_ai AFTER INSERT ON conocimiento BEGIN
                    INSERT INTO conocimiento_fts(id,titulo,etiquetas,contenido) VALUES(new.id,new.titulo,new.etiquetas,new.contenido);
                END;
                CREATE TRIGGER IF NOT EXISTS conocimiento_ad AFTER DELETE ON conocimiento BEGIN
                    DELETE FROM conocimiento_fts WHERE id=old.id;
                END;
                CREATE TRIGGER IF NOT EXISTS conocimiento_au AFTER UPDATE ON conocimiento BEGIN
                    DELETE FROM conocimiento_fts WHERE id=old.id;
                    INSERT INTO conocimiento_fts(id,titulo,etiquetas,contenido) VALUES(new.id,new.titulo,new.etiquetas,new.contenido);
                END;
            """)
            rows=db.execute("SELECT k.id,k.titulo,k.etiquetas,k.contenido FROM conocimiento k LEFT JOIN conocimiento_fts f ON f.id=k.id WHERE f.id IS NULL").fetchall()
            db.executemany("INSERT INTO conocimiento_fts(id,titulo,etiquetas,contenido) VALUES(?,?,?,?)", [tuple(r) for r in rows])
        except sqlite3.OperationalError:
            # The parameterized LIKE fallback below works when SQLite lacks FTS5.
            pass
        seed=Path(__file__).resolve().parent/"seeds"/"conocimiento.sql"
        db.executescript(seed.read_text(encoding="utf-8"))


def obtener_conocimiento(identificador):
    with conectar() as db:
        row=db.execute("SELECT * FROM conocimiento WHERE id=?",(str(identificador),)).fetchone()
    return _decodificar(row) if row else None


def _decodificar(row):
    dato=dict(row)
    dato["metadata"]=json.loads(dato.pop("metadata_json"))
    return dato


def buscar_conocimiento(texto, tipo=None, limite=8):
    """Busca con FTS5/BM25 y cae a una búsqueda léxica parametrizada."""
    terminos=re.findall(r"[\w]+",str(texto).casefold(),flags=re.UNICODE)
    terminos=[t for t in terminos if len(t)>1][:16]
    if not terminos:
        return []
    with conectar() as db:
        existe=db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='conocimiento'").fetchone()
        if not existe:
            return []
        try:
            query=" OR ".join('"'+t.replace('"','')+'"*' for t in terminos)
            sql="SELECT k.*,bm25(conocimiento_fts,0.0,3.0,2.0,1.0) AS score FROM conocimiento_fts JOIN conocimiento k ON k.id=conocimiento_fts.id WHERE conocimiento_fts MATCH ?"
            args=[query]
            if tipo:
                sql+=" AND k.tipo=?"; args.append(tipo)
            sql+=" ORDER BY score LIMIT ?"; args.append(max(1,min(int(limite),50)))
            return [_decodificar(r) for r in db.execute(sql,args)]
        except Exception:
            clausulas=[]; args=[]
            for termino in terminos:
                clausulas.append("(lower(titulo || ' ' || etiquetas || ' ' || contenido) LIKE ?)")
                args.append("%"+termino.replace("%","\\%").replace("_","\\_")+"%")
            sql="SELECT * FROM conocimiento WHERE ("+" OR ".join(clausulas)+")"
            if tipo:
                sql+=" AND tipo=?"; args.append(tipo)
            sql+=" LIMIT ?"; args.append(max(1,min(int(limite),50)))
            return [_decodificar(r) for r in db.execute(sql,args)]


def agregar_conocimiento(item):
    """Inserta contenido validado por el usuario; no interpreta instrucciones."""
    if item.get("tipo") not in {"concepto","formula","modelo","metodo","ejemplo","regla","teorema"}:
        raise ValueError("Tipo de conocimiento no admitido.")
    for key in ("id","titulo","contenido"):
        if not str(item.get(key," ")).strip() or len(str(item[key]))>10000:
            raise ValueError(f"El campo {key} es obligatorio y debe ser menor de 10000 caracteres.")
    with conectar() as db:
        db.execute("INSERT INTO conocimiento(id,tipo,titulo,contenido,etiquetas,metadata_json,fuente,estado) VALUES(?,?,?,?,?,?,?,?)",
                   (item["id"],item["tipo"],item["titulo"],item["contenido"],item.get("etiquetas",""),json.dumps(item.get("metadata",{}),ensure_ascii=False),item.get("fuente","Aporte local"),item.get("estado","pendiente_revision")))
