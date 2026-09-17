# Catálogos de formularios AZ
# Este archivo contiene toda la configuración de formularios de forma unificada

MODULOS = ["PRODUCCION", "RUTA", "LIMPIEZA", "CALIDAD"]

DIAS_SEMANA = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]

MESES_ES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
            "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]

RESPONSABLE_LIMPIEZA_DEFECTO = "DOMINGO VAZQUEZ"

SUPERVISOES_LIMPIEZA = ["Genesis Lopez", "Leandro Miranda", "Angel Reyes", "Estefany Pirir", "Sarai Balan"]

# ============================================================================
# 1. CATALOGO (GRID / LIMPIEZA)
# ============================================================================
CATALOGO = {
    "R-41": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de limpieza",
        "titulo_linea2": "SERVICIOS SANITARIOS",
        "edicion": "Edicion 7",
        "fecha_edicion": "Septiembre 2025",
        "columnas": [
            {"nombre": "Papel toalla", "codigo": "PT", "icono": "papel_toalla"},
            {"nombre": "Jabon liquido", "codigo": "JL", "icono": "jabon_liquido"},
            {"nombre": "Papel higienico", "codigo": "PH", "icono": "papel_higienico"},
            {"nombre": "Inodoro", "codigo": "IN", "icono": "inodoro"},
            {"nombre": "Lavamanos", "codigo": "LV", "icono": "lavamanos"},
            {"nombre": "Pared / Ducha", "codigo": "PD", "icono": "pared_ducha"},
            {"nombre": "Basurero", "codigo": "BA", "icono": "basurero"},
            {"nombre": "Ventana", "codigo": "VE", "icono": "ventana"},
        ],
    },
}

# ============================================================================
# 2. CATALOGO MEDICION
# ============================================================================
CATALOGO_MEDICION = {
    "R-61": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de Control de concentracion",
        "titulo_linea2": "de productos desinfectantes",
        "edicion": "Edicion 6",
        "fecha_edicion": "Junio 2026",
    },
}

# ============================================================================
# 3. CATALOGO TABLA
# ============================================================================
CATALOGO_TABLA = {
    "R-42": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de temperaturas de productos",
        "titulo_linea2": "en proceso",
        "edicion": "Edicion 5",
        "fecha_edicion": "Junio 2026",
    },
}

# ============================================================================
# 4. CATALOGO MONITOREO (puntos fijos + rango valido)
# ============================================================================
CATALOGO_MONITOREO = {
    "R-01": {
        "modulo": "CALIDAD",  # AJUSTAR si en tu app este registro va en otro módulo
        "titulo_linea1": "Registro de control de cloro residual",
        "titulo_linea2": "en agua",
        "edicion": "Edicion 6",
        "fecha_edicion": "Septiembre 2024",
        "puntos_monitoreo": [
            "Ingreso producción",
            "Lavamanos Queso",
            "Lavadero Jamones",
        ],
        "rango_valido": {"min": 0.5, "max": 1.0, "unidad": "ppm"},
        "frecuencia_llenado": "variable",  # 3 veces/semana; diario si hay desviacion
        "columnas": [
            {"nombre": "Fecha"},
            {"nombre": "Punto de monitoreo"},
            {"nombre": "Resultado"},
            {"nombre": "Firma Responsable"},
            {"nombre": "Vo.Bo. Supervisor"},
            {"nombre": "Observaciones"},
        ],
        "notas": [
            "El valor debe estar entre 0.5 y 1.0 ppm.",
            "Se realiza tres veces por semana; si hay desviación, se realiza todos los días de la semana.",
            "Si el valor se aproxima a 1 ppm, verificar a diario hasta que sea inferior a 1 ppm.",
            "Si el valor es inferior a 0.5, revisar indicaciones del POE-01.",
        ],
    }
}

# ============================================================================
# 5. CATALOGO PERSONAL (Aquí se unifican R-12 y R-03 de Calidad)
# ============================================================================
CATALOGO_PERSONAL = {
    "R-12": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de BPM's de personal",
        "titulo_linea2": "",
        "edicion": "Edicion 06",
        "fecha_edicion": "jul-26",
        "personal_fijo": [
            "Astrid Ajanel",
            "Yolanda Mejia",
            "Petronila Lopez",
            "Isabel Garcia",
            "Leandro Miranda",
            "Sara Balan",
            "Gladys Pérez",
        ],
        "columnas_generales_izquierda": [
            {"nombre": "Fecha"},
            {"nombre": "Nombre"},
        ],
        "columnas": [
            {"nombre": "Manos/Uñas", "codigo": "MU"},
            {"nombre": "Cabello", "codigo": "CB"},
            {"nombre": "Uniforme", "codigo": "UN"},
            {"nombre": "Bolsillos", "codigo": "BO"},
            {"nombre": "Maquillaje", "codigo": "MQ"},
            {"nombre": "Joyas", "codigo": "JO"},
            {"nombre": "Heridas cubiertas", "codigo": "HC"},
            {"nombre": "Lavado de botas", "codigo": "LB"},
            {"nombre": "Lavado de manos", "codigo": "LM"},
        ],
        "columnas_generales_derecha": [
            {"nombre": "Observaciones"},
            {"nombre": "Nombre del Responsable"},
            {"nombre": "Firma de responsable"},
            {"nombre": "Firma verificación"},
        ],
    },
    "R-03": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro y BPM's de visitas",
        "titulo_linea2": "o proveedores al área de producción",
        "edicion": "Edición 04",
        "fecha_edicion": "Marzo 2025",
        "columnas": [
            {"nombre": "DPI"},
            {"nombre": "Nombre completo"},
            {"nombre": "Empresa y/o institución"},
            {"nombre": "Herramientas (SI/NO)"},
            {"nombre": "Cantidad de herramientas"},
            {"nombre": "Objetivo de la visita"},
            {"nombre": "Hora entrada"},
            {"nombre": "Hora salida"},
            {"nombre": "Firma"},
            {"nombre": "Firma de enterado"},
        ],
    }
}

# ============================================================================
# 6. CATALOGO CHECKLIST NUMERADO (checklist de cumplimiento por categorias)
# ============================================================================
CATALOGO_CHECKLIST_NUMERADO = {
    "R-03-B": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro y BPM's de visitas",
        "titulo_linea2": "o proveedores al área de producción (Incumplimiento)",
        "edicion": "Edicion 04",
        "fecha_edicion": "Marzo 2025",
        "categorias": [
            {
                "nombre": "Condiciones de salud",
                "items": [
                    {"num": 1, "texto": "No presenta síntomas de enfermedades respiratorias"},
                    {"num": 2, "texto": "No presenta lesiones en la piel o heridas descubiertas"},
                    {"num": 3, "texto": "No refiere síntomas enfermedades gastrointestinales"},
                    {"num": 4, "texto": "No síntomas de otras enfermedades (indicar cuál en ACCION TOMADA)"},
                ],
            },
            {
                "nombre": "Requisitos de higiene",
                "items": [
                    {"num": 5, "texto": "Lavado de manos"},
                    {"num": 6, "texto": "Uñas cortas y limpias"},
                    {"num": 7, "texto": "Sin barba ni bigote"},
                    {"num": 8, "texto": "Cabello corto y/o recogido"},
                    {"num": 9, "texto": "Uso adecuado del uniforme de protección"},
                    {"num": 10, "texto": "No utilizar joyas (anillos, relojes, aretes, etc.)"},
                    {"num": 11, "texto": "No ingresar celular"},
                    {"num": 12, "texto": "No ingresar alimentos y medicamentos"},
                ],
            },
            {
                "nombre": "Uniforme",
                "items": [
                    {"num": 13, "texto": "Zapatos limpios y cerrados"},
                    {"num": 14, "texto": "Uniforme limpio y completo"},
                    {"num": 15, "texto": "Botones del uniforme asegurados"},
                ],
            },
            {
                "nombre": "Herramientas",
                "items": [
                    {"num": 16, "texto": "Kit de herramientas desinfectado y únicamente con los instrumentos de trabajo necesarios"},
                ],
            },
        ],
        "columnas_extra": [
            {"nombre": "Accion tomada"},
            {"nombre": "Firma evaluador"},
            {"nombre": "Firma de verificacion"},
        ],
    }
}

# ============================================================================
# 7. CATALOGO ITEMS NUMERADOS (grid semanal por item numerado, no por dia)
# ============================================================================
CATALOGO_ITEMS_NUMERADOS = {
    "R-11": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de Limpieza de casilleros",
        "titulo_linea2": "",
        "edicion": "Edición 1",
        "fecha_edicion": "Agosto 2024",
        "frecuencia_llenado": "semanal",  # CONFIRMAR: el PDF dice "se llena una vez todas las semanas"
        "items": [f"L{n}" for n in range(1, 26)],  # L1 ... L25
        "campos_por_bloque": ["Fecha", "Observaciones", "Firma"],
        "leyenda": {
            "check": "Realizó la limpieza",
            "x": "No realizó la limpieza",
        },
        "notas": [
            "Limpieza: Marque con un (✔) si realizó la limpieza y con una (x) si no la realizó.",
            "El registro se llena una vez todas las semanas.",
        ],
    }
}

# ============================================================================
# 8. CATALOGO LIMPIEZA SEMANAL (grid por dia L,M,M,J,V,S con iconos)
#    Se llenan POR DIA en el sistema, pero el PDF final se agrupa en bloques
#    semanales IDENTICOS al formato original.
# ============================================================================
CATALOGO_LIMPIEZA_SEMANAL = {
    "R-43": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de limpieza",
        "titulo_linea2": "BODEGA SECA",
        "edicion": "Edición 6",
        "fecha_edicion": "Agosto 2026",
        "ubicacion_fija": "Bodega Seca",
        "responsable_fijo": "Domingo Vasquez",
        "supervisor_fijo": "Ángel Reyes",
        "frecuencia_llenado": "diaria",
        "dias_bloque": ["L", "M", "M", "J", "V", "S"],  # orden EXACTO del PDF (6 dias, sin domingo)
        "orden_columnas_header": ["Fecha", "Dia"],
        "columnas": [
            {"nombre": "Pisos", "codigo": "PI", "icono": "pisos_r43"},
            {"nombre": "Paredes", "codigo": "PA", "icono": "paredes_r43"},
            {"nombre": "Racks", "codigo": "RA", "icono": "racks_r43"},
            {"nombre": "Tarimas", "codigo": "TA", "icono": "tarimas_r43"},
        ],
        "columnas_extra": [
            {"nombre": "Firma responsable"},
            {"nombre": "Firma supervisor"},
            {"nombre": "Observaciones"},
        ],
        "notas": [
            "Limpieza: Marque con un (✔) si realizó la limpieza y con una (x) si no la realizó.",
            "Las Tarimas se deben de limpiar al menos 1 vez al mes.",
        ],
    },
    "R-67": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de limpieza",
        "titulo_linea2": "AREA DE LAVADO",
        "edicion": "Edición 2",
        "fecha_edicion": "Julio 2026",
        "ubicacion_fija": "Area de Lavado",
        "responsable_fijo": "Domingo Vasquez",
        "supervisor_fijo": "",  # va en blanco en el PDF original
        "frecuencia_llenado": "diaria",
        "dias_bloque": ["L", "M", "M", "J", "V", "S"],
        "orden_columnas_header": ["Dia", "Fecha"],  # OJO: orden invertido vs R-43
        "columnas": [
            {"nombre": "Tarimas", "codigo": "TA", "icono": "tarimas_r67"},          # CONFIRMAR nombre real
            {"nombre": "Pala", "codigo": "PL", "icono": "pala_r67"},                # CONFIRMAR nombre real
            {"nombre": "Canastas", "codigo": "CA", "icono": "canastas_r67"},        # CONFIRMAR nombre real
            {"nombre": "Rejillas", "codigo": "RE", "icono": "rejillas_r67"},        # CONFIRMAR nombre real
            {"nombre": "Basureros", "codigo": "BA", "icono": "basureros_r67"},
        ],
        "columnas_extra": [
            {"nombre": "Firma responsable"},
            {"nombre": "Firma supervisor"},
            {"nombre": "Observaciones"},
        ],
        "notas": [
            "Limpieza: Marque con un (✔) si cumple y con una (x) si no cumple.",
            "Existencia: Marcar con un (✔) si cumple y con una (x) si no cumple.",
        ],
    },
}

# ============================================================================
# 9. CATALOGO SECCIONES (Aquí se unifican R-02 y R-36)
# ============================================================================
CATALOGO_SECCIONES = {
    "R-02": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de inspeccion",
        "titulo_linea2": "preoperativa",
        "edicion": "Edicion 8",
        "fecha_edicion": "Agosto 2026",
    },

    "R-36": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de control de limpieza",
        "titulo_linea2": "de areas de corte, empaque y alistamiento",
        "edicion": "Edicion 3",
        "fecha_edicion": "Septiembre 2025",
        "ubicacion_opciones": ["CCF Embutidos", "CCF Quesos", "Alistamiento"],
        "columnas": [
            {"nombre": "Dispensador de toalla", "codigo": "DT", "icono": "dispensador_toalla"},
            {"nombre": "Papel toalla (rollo)", "codigo": "PT", "icono": "papel_toalla_rollo"},
            {"nombre": "Alcohol gel", "codigo": "AG", "icono": "alcohol_gel"},
            {"nombre": "Lavado de manos", "codigo": "LM", "icono": "lavado_manos"},
            {"nombre": "Lavamanos", "codigo": "LV", "icono": "lavamanos_r36"},
            {"nombre": "Tabla y cuchillos", "codigo": "TC", "icono": "tabla_cuchillos"},
            {"nombre": "Cortadora", "codigo": "CO", "icono": "cortadora"},
            {"nombre": "Selladora", "codigo": "SE", "icono": "selladora"},
            {"nombre": "Mesa de trabajo", "codigo": "MT", "icono": "mesa_trabajo"},
            {"nombre": "Equipo", "codigo": "EQ", "icono": "equipo_r36"},
            {"nombre": "Basurero", "codigo": "BA", "icono": "basurero_r36"},
            {"nombre": "Piso", "codigo": "PI", "icono": "piso"},
            {"nombre": "Pared", "codigo": "PA", "icono": "pared"},
            {"nombre": "Cortina plastica", "codigo": "CP", "icono": "cortina_plastica"},
            {"nombre": "Techo", "codigo": "TE", "icono": "techo"},
            {"nombre": "Ventana", "codigo": "VE", "icono": "ventana_r36"},
            {"nombre": "Puerta", "codigo": "PU", "icono": "puerta"},
            {"nombre": "Pediluvio", "codigo": "PL", "icono": "pediluvio"},
            {"nombre": "Cepillo", "codigo": "CE", "icono": "cepillo"},
        ],
    },
}