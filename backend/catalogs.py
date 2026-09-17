# Catálogos de formularios AZ
# Este archivo contiene toda la configuración de formularios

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

CATALOGO_MEDICION = {
    "R-61": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de Control de concentracion",
        "titulo_linea2": "de productos desinfectantes",
        "edicion": "Edicion 6",
        "fecha_edicion": "Junio 2026",
    },
}

CATALOGO_TABLA = {
    "R-42": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de temperaturas de productos",
        "titulo_linea2": "en proceso",
        "edicion": "Edicion 5",
        "fecha_edicion": "Junio 2026",
    },
}

CATALOGO_PERSONAL = {
    "R-12": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de BPM's de personal",
        "titulo_linea2": "",
        "edicion": "Edicion 06",
        "fecha_edicion": "jul-26",
    },
}

CATALOGO_SECCIONES = {
    "R-02": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de inspeccion",
        "titulo_linea2": "preoperativa",
        "edicion": "Edicion 8",
        "fecha_edicion": "Agosto 2026",
    },
}

# ... (Mantén tus otros catálogos intactos arriba)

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
            {"nombre": "Cepillo", "codigo": "CE", "icono": "cepillo"}
        ]
    }
} # <-- Esta llave cierra formalmente CATALOGO_SECCIONES al ras del margen izquierdo

CATALOGO_SECCIONES = {
    "R-02": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de inspeccion",
        "titulo_linea2": "preoperativa",
        "edicion": "Edicion 8",
        "fecha_edicion": "Agosto 2026",
    }
} # Asegúrate de que cierre correctamente el diccionario general

MODULOS = ["PRODUCCION", "RUTA", "LIMPIEZA", "CALIDAD"]   
DIAS_SEMANA = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]
MESES_ES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
            "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
RESPONSABLE_LIMPIEZA_DEFECTO = "DOMINGO VAZQUEZ"
SUPERVISOES_LIMPIEZA = ["Genesis Lopez", "Leandro Miranda", "Angel Reyes", "Estefany Pirir", "Sarai Balan"]
