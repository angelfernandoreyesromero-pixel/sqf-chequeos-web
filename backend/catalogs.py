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
# 4. CATALOGO PERSONAL (Aquí se unifican R-12 y R-03 de Calidad)
# ============================================================================
CATALOGO_PERSONAL = {
    "R-12": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de BPM's de personal",
        "titulo_linea2": "",
        "edicion": "Edicion 06",
        "fecha_edicion": "jul-26",
    },
    "R-03": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro y BPM's de visitas",
        "titulo_linea2": "o proveedores al área de producción",
        "edicion": "Edición 04",
        "fecha_edicion": "Marzo 2025",
    }
}

# ============================================================================
# 5. CATALOGO SECCIONES (Aquí se unifican R-02 y tu nuevo R-36)
# ============================================================================
CATALOGO_SECCIONES = {
    "R-02": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de inspeccion",
        "titulo_linea2": "preoperativa",
        "edicion": "Edicion 8",
        "fecha_edicion": "Agosto 2026",
    },
    
    "R-05": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de limpieza intermedia",
        "titulo_linea2": "",
        "edicion": "Edicion 1",
        "fecha_edicion": "Septiembre 2024",
        "ubicacion_opciones": ["CCF Embutidos", "CCF Quesos"],
        "tiene_dia": False,
        "tiene_hora": True,
        "campo_extra_nombre": "Producto anterior / Producto nuevo",
        "columnas": [
            {"nombre": "Lavamanos", "codigo": "LV", "icono": "lavamanos_r05"},
            {"nombre": "Tabla y cuchillos", "codigo": "TC", "icono": "tabla_cuchillos_r05"},
            {"nombre": "Cortadora", "codigo": "CO", "icono": "cortadora_r05"},
            {"nombre": "Selladora", "codigo": "SE", "icono": "selladora_r05"},
            {"nombre": "Mesa de trabajo", "codigo": "MT", "icono": "mesa_trabajo_r05"},
            {"nombre": "Equipo", "codigo": "EQ", "icono": "equipo_r05"},
            {"nombre": "Basurero", "codigo": "BA", "icono": "basurero_r05"},
            {"nombre": "Piso", "codigo": "PI", "icono": "piso_r05"},
        ],
    },
    "R-43": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de limpieza",
        "titulo_linea2": "BODEGA SECA",
        "edicion": "Edicion 6",
        "fecha_edicion": "Agosto 2026",
        "ubicacion_opciones": ["Bodega Seca"],
        "tiene_dia": True,
        "tiene_hora": False,
        "campo_extra_nombre": None,
        "columnas": [
            {"nombre": "Pisos", "codigo": "PI", "icono": "r43_pisos"},
            {"nombre": "Paredes", "codigo": "PA", "icono": "r43_paredes"},
            {"nombre": "Racks", "codigo": "RA", "icono": "r43_racks"},
            {"nombre": "Tarimas", "codigo": "TA", "icono": "r43_tarimas"},
        ],
    },
    "R-67": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de limpieza",
        "titulo_linea2": "AREA DE LAVADO",
        "edicion": "Edicion 2",
        "fecha_edicion": "Julio 2026",
        "ubicacion_opciones": ["Area de Lavado"],
        "tiene_dia": True,
        "tiene_hora": False,
        "campo_extra_nombre": None,
        "columnas": [
            {"nombre": "Tarima", "codigo": "TA", "icono": "r67_tarima"},
            {"nombre": "Banco", "codigo": "BN", "icono": "r67_banco"},
            {"nombre": "Canasta", "codigo": "CA", "icono": "r67_canasta"},
            {"nombre": "Piso", "codigo": "PI", "icono": "r67_piso"},
            {"nombre": "Basurero", "codigo": "BA", "icono": "r67_basurero"},
        ],
    },
    "R-27": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de Limpieza de areas",
        "titulo_linea2": "COMEDOR",
        "edicion": "Edicion 5",
        "fecha_edicion": "septiembre 2025",
        "ubicacion_opciones": ["Comedor AZ"],
        "tiene_dia": True,
        "tiene_hora": False,
        "campo_extra_nombre": None,
        "columnas": [
            {"nombre": "Mesas", "codigo": "ME", "icono": "r27_mesas"},
            {"nombre": "Estantes", "codigo": "ES", "icono": "r27_estantes"},
            {"nombre": "Lavamanos", "codigo": "LV", "icono": "r27_lavamanos"},
            {"nombre": "Piso", "codigo": "PI", "icono": "r27_piso"},
            {"nombre": "Basurero", "codigo": "BA", "icono": "r27_basurero"},
            {"nombre": "Ventana", "codigo": "VE", "icono": "r27_ventana"},
            {"nombre": "Puerta", "codigo": "PU", "icono": "r27_puerta"},
        ],
    },
}

CATALOGO_MEDICION = {
    "R-61": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de Control de concentracion",
        "titulo_linea2": "de productos desinfectantes",
        "edicion": "Edicion 6",
        "fecha_edicion": "Junio 2026",
        "campos_extra": [],
        "mediciones": [
            {"etiqueta": "Ingreso pediluvio", "campos": [
                {"nombre": "resultado_pediluvio", "etiqueta": "Resultado", "tipo": "numero"},
                {"nombre": "test_pediluvio", "etiqueta": "Test", "tipo": "numero"},
            ]},
            {"etiqueta": "Atomizador", "campos": [
                {"nombre": "resultado_atomizador", "etiqueta": "Resultado", "tipo": "numero"},
                {"nombre": "test_atomizador", "etiqueta": "Test", "tipo": "numero"},
            ]},
        ],
        "tiene_cumple": True,
        "num_firmas": 1,
        "nota": "Desinfectante a base de amonio quat (el resultado debe estar entre 400-600 ppm)",
    },
    "R-10": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de",
        "titulo_linea2": "Control de Temperatura",
        "edicion": "Edicion 11",
        "fecha_edicion": "Junio 2025",
        "campos_extra": [
            {"nombre": "cuarto_area", "etiqueta": "No. de Cuarto / area"},
        ],
        "mediciones": [
            {"etiqueta": "7:30", "campos": [
                {"nombre": "foto_730", "etiqueta": "Fotografía en Tiempo Real", "tipo": "imagen_camara", "obligatorio": True},
                {"nombre": "obs_730", "etiqueta": "Observaciones", "tipo": "texto"},
            ]},
            {"etiqueta": "12:30", "campos": [
                {"nombre": "foto_1230", "etiqueta": "Fotografía en Tiempo Real", "tipo": "imagen_camara", "obligatorio": True},
                {"nombre": "obs_1230", "etiqueta": "Observaciones", "tipo": "texto"},
            ]},
            {"etiqueta": "15:30", "campos": [
                {"nombre": "foto_1530", "etiqueta": "Fotografía en Tiempo Real", "tipo": "imagen_camara", "obligatorio": True},
                {"nombre": "obs_1530", "etiqueta": "Observaciones", "tipo": "texto"},
            ]},
        ],
        "tiene_cumple": False,
        "num_firmas": 2,
        "nota": "",
    },
    "R-01": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro de control de cloro residual en",
        "titulo_linea2": "agua",
        "edicion": "Edicion 6",
        "fecha_edicion": "Septiembre 2024",
        "campos_extra": [],
        "mediciones": [
            {"etiqueta": "Ingreso produccion", "campos": [
                {"nombre": "resultado_ingreso", "etiqueta": "Resultado", "tipo": "numero"},
            ]},
            {"etiqueta": "Lavamanos Queso", "campos": [
                {"nombre": "resultado_lavamanos", "etiqueta": "Resultado", "tipo": "numero"},
            ]},
            {"etiqueta": "Lavadero Jamones", "campos": [
                {"nombre": "resultado_lavadero", "etiqueta": "Resultado", "tipo": "numero"},
            ]},
        ],
        "tiene_cumple": False,
        "num_firmas": 2,
        "nota": "El valor debe estar entre 0.5 y 1.0 ppm.",
    },
}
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
            {"nombre": "Cepillo", "codigo": "CE", "icono": "cepillo"}
        ]
    }
} # Asegúrate de que cierre correctamente el diccionario general

MODULOS = ["PRODUCCION", "RUTA", "LIMPIEZA", "CALIDAD"]   
DIAS_SEMANA = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]
MESES_ES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
            "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
RESPONSABLE_LIMPIEZA_DEFECTO = "DOMINGO VAZQUEZ"
SUPERVISOES_LIMPIEZA = ["Genesis Lopez", "Leandro Miranda", "Angel Reyes", "Estefany Pirir", "Sarai Balan"]
