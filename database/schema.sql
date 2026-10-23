-- Schema para SQF Chequeos Web

CREATE TABLE usuarios (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    nombre_completo VARCHAR(120) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    rol VARCHAR(20) DEFAULT 'operario',
    modulo VARCHAR(100),
    formularios_permitidos TEXT,
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE formularios (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(10) NOT NULL,
    tipo VARCHAR(20) NOT NULL,
    modulo VARCHAR(20) NOT NULL,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    datos_json TEXT NOT NULL,
    pdf_url VARCHAR(255),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE formatos_personalizados (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    titulo VARCHAR(120) NOT NULL,
    modulo VARCHAR(20),
    archivo_pdf BYTEA NOT NULL,
    nombre_archivo VARCHAR(255) NOT NULL,
    campos_json TEXT NOT NULL DEFAULT '[]',
    responsables_json TEXT NOT NULL DEFAULT '[]',
    supervisores_json TEXT NOT NULL DEFAULT '[]',
    activo BOOLEAN NOT NULL DEFAULT FALSE,
    creado_por_id INTEGER NOT NULL REFERENCES usuarios(id),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE auditorias (
    id SERIAL PRIMARY KEY,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    accion VARCHAR(50) NOT NULL,
    tabla VARCHAR(50) NOT NULL,
    id_registro INTEGER,
    cambios TEXT,
    ip_address VARCHAR(50),
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_formularios_usuario ON formularios(usuario_id);
CREATE INDEX idx_formularios_codigo ON formularios(codigo);
CREATE INDEX idx_auditorias_usuario ON auditorias(usuario_id);
CREATE INDEX idx_auditorias_fecha ON auditorias(fecha);
