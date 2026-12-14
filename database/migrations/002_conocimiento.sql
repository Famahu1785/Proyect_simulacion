CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL,
    aplicada TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS conocimiento (
    id TEXT PRIMARY KEY,
    tipo TEXT NOT NULL CHECK(tipo IN ('tema','concepto','formula','teorema','metodo','modelo','regla','ejemplo','pregunta','pista')),
    titulo TEXT NOT NULL,
    contenido TEXT NOT NULL,
    etiquetas TEXT NOT NULL DEFAULT '',
    metadata_json TEXT NOT NULL DEFAULT '{}',
    fuente TEXT NOT NULL DEFAULT '',
    estado TEXT NOT NULL DEFAULT 'pendiente_revision',
    version INTEGER NOT NULL DEFAULT 1,
    creado TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE INDEX IF NOT EXISTS idx_conocimiento_tipo ON conocimiento(tipo,estado);

INSERT OR IGNORE INTO schema_migrations(version,nombre)
VALUES(1,'Esquema local inicial: historial, preferencias y práctica');
INSERT OR IGNORE INTO schema_migrations(version,nombre)
VALUES(2,'Biblioteca de conocimiento matemático local');
