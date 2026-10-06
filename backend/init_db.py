"""Initialize the database before starting the production web server."""

import os

from app import app, crear_usuarios_prueba, db, migrar_esquema
from models import Usuario


with app.app_context():
    db.create_all()
    migrar_esquema()

    if Usuario.query.count() == 0:
        variables_requeridas = (
            'BOOTSTRAP_ADMIN_PASSWORD',
            'BOOTSTRAP_SUPERVISOR_PASSWORD',
            'BOOTSTRAP_OPERARIO_PASSWORD',
        )
        faltantes = [nombre for nombre in variables_requeridas if not os.getenv(nombre)]
        if faltantes:
            raise RuntimeError(
                'Configura estas variables de entorno para crear los usuarios iniciales: '
                + ', '.join(faltantes)
            )

    crear_usuarios_prueba()
