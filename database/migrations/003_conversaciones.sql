CREATE TABLE IF NOT EXISTS conversaciones (
    id TEXT PRIMARY KEY,
    titulo TEXT NOT NULL DEFAULT 'Nueva conversación',
    creada TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    actualizada TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS mensajes_chat (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversacion_id TEXT NOT NULL REFERENCES conversaciones(id) ON DELETE CASCADE,
    rol TEXT NOT NULL CHECK(rol IN ('user','assistant','system')),
    contenido TEXT NOT NULL,
    ejercicio_id TEXT,
    fecha TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS resoluciones_chat (
    id TEXT PRIMARY KEY,
    conversacion_id TEXT NOT NULL REFERENCES conversaciones(id) ON DELETE CASCADE,
    enunciado TEXT NOT NULL,
    modalidad TEXT NOT NULL,
    resultado_json TEXT NOT NULL,
    progreso_json TEXT NOT NULL DEFAULT '{}',
    fecha TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    FOREIGN KEY(conversacion_id) REFERENCES conversaciones(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_mensajes_chat_conversacion
ON mensajes_chat(conversacion_id, id);
CREATE INDEX IF NOT EXISTS idx_resoluciones_chat_conversacion
ON resoluciones_chat(conversacion_id, fecha);

INSERT OR IGNORE INTO schema_migrations(version,nombre)
VALUES(3,'Conversaciones, mensajes y resoluciones locales');
