# Catálogos de formularios AZ
# Este archivo contiene toda la configuración de formularios de forma unificada

MODULOS = ["PRODUCCION", "RUTA", "LIMPIEZA", "CALIDAD"]

ASIGNACION_PERSONAL = {
    "R-41": {"responsables": ["Domingo Vazquez"], "supervisores": ["Genesis Lopez", "Estefany Pirir"]},
    "R-27": {"responsables": ["Domingo Vazquez"], "supervisores": ["Harlet Carbajal"]},
    "R-43": {"responsables": ["Domingo Vazquez"], "supervisores": ["Angel Reyes"]},
    "R-67": {"responsables": ["Domingo Vazquez"], "supervisores": ["Genesis Lopez"]},
    "R-38": {"responsables": ["Domingo Vazquez"], "supervisores": ["Genesis Lopez"]},
    "R-71": {"responsables": ["Sarai Balan"], "supervisores": ["Angel Reyes"]},
    "R-07": {"responsables": ["Angel Reyes"], "supervisores": ["Genesis Lopez"]},
    "R-39": {"responsables": ["Cristian Paz", "Josue Jimenez"], "supervisores": ["Sarai Balan"]},
    "R-42": {"responsables": ["Yolanda Mejia", "Petronila Lopez"], "supervisores": ["Gladys Perez"]},
    "R-36": {"responsables": ["Gladys Perez", "Victoria Garcia", "Astrid Ajanel"], "supervisores": ["Genesis Lopez"]},
    "R-05": {"responsables": ["Yolanda Mejia", "Petronila Lopez", "Victoria Garcia"], "supervisores": ["Gladys Perez"]},
    "R-10": {"responsables": ["Gladys Perez", "Victoria Garcia", "Astrid Ajanel"], "supervisores": ["Genesis Lopez"]},
    "R-21": {"responsables": ["Gladys Perez"], "supervisores": ["Genesis Lopez"]},
    "R-61": {"responsables": ["Leandro Miranda"], "supervisores": ["Genesis Lopez"]},
    "R-12": {"responsables": ["Genesis Lopez"], "supervisores": ["Leandro Miranda"]},
    "R-03": {"responsables": ["Genesis Lopez"], "supervisores": ["Leandro Miranda"]},
    "R-02": {"responsables": ["Genesis Lopez"], "supervisores": ["Leandro Miranda"]},
    "R-01": {"responsables": ["Genesis Lopez"], "supervisores": ["Leandro Miranda"]},
    "R-11": {"responsables": ["Genesis Lopez"], "supervisores": ["Leandro Miranda"]},
    "R-28": {"responsables": ["Genesis Lopez"], "supervisores": ["Leandro Miranda"]},
    "R-50": {"responsables": ["Genesis Lopez"], "supervisores": ["Leandro Miranda"]},
    "R-53": {"responsables": ["Genesis Lopez"], "supervisores": []},
    "R-74": {"responsables": ["Leandro Miranda"], "supervisores": []},
}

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
        "ubicacion_opciones": [
            "Baño de Hombres",
            "Baño de Mujeres",
            "Baño de Oficina",
        ],
        "columnas": [
            {"nombre": "Papel toalla", "codigo": "PT", "icono": "papel_toalla_r41"},
            {"nombre": "Jabon liquido", "codigo": "JL", "icono": "jabon_liquido_r41"},
            {"nombre": "Papel higienico", "codigo": "PH", "icono": "papel_higienico_r41"},
            {"nombre": "Inodoro", "codigo": "IN", "icono": "inodoro_r41"},
            {"nombre": "Lavamanos", "codigo": "LV", "icono": "lavamanos_r41"},
            {"nombre": "Pared / Ducha", "codigo": "PD", "icono": "pared_ducha_r41"},
            {"nombre": "Basurero", "codigo": "BA", "icono": "basurero_r41"},
            {"nombre": "Ventana", "codigo": "VE", "icono": "ventana_r41"},
        ],
        "notas": [
            "Marque con un (✔) si cumple y con una (x) si no cumple.",
        ],
    },
}

# ============================================================================
# 2. CATALOGO MEDICION
# ============================================================================
CATALOGO_MEDICION = {
    "R-61": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro de Control de concentracion",
        "titulo_linea2": "de productos desinfectantes",
        "edicion": "Edicion 6",
        "fecha_edicion": "Junio 2026",
        "campos": [
            "Fecha",
            "Verificacion",
            "Resultado ingreso previo",
            "Resultado atomizador",
            "Cumple (si/no)",
            "Observaciones",
        ],
        "notas": [
            "El registro se llena una vez por semana.",
            "Verificar que la concentracion cumpla con el rango establecido.",
        ],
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
        "notas": [
            "El valor debe estar entre 0.5 y 1.0 ppm.",
            "Se realiza tres veces por semana; si hay desviación, se realiza todos los días de la semana.",
            "Si el valor se aproxima a 1 ppm, verificar a diario hasta que sea inferior a 1 ppm.",
            "Si el valor es inferior a 0.5, revisar indicaciones del POE-01.",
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
        "modulo": "CALIDAD",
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
        "filas": 5,
        "columnas": [
            {"nombre": "DPI", "codigo": "dpi"},
            {"nombre": "Nombre completo", "codigo": "nombre"},
            {"nombre": "Empresa y/o institución", "codigo": "empresa"},
            {"nombre": "Herramientas (SI/NO)", "codigo": "herramientas"},
            {"nombre": "Cantidad de herramientas", "codigo": "cantidad"},
            {"nombre": "Objetivo de la visita", "codigo": "objetivo"},
            {"nombre": "Hora entrada", "codigo": "hora_entrada"},
            {"nombre": "Hora salida", "codigo": "hora_salida"},
            {"nombre": "Firma", "codigo": "firma"},
            {"nombre": "Firma de enterado", "codigo": "firma_enterado"},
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
            {"nombre": "Pila", "codigo": "PL", "icono": "r67_img_03"},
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
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro de inspeccion",
        "titulo_linea2": "preoperativa",
        "edicion": "Edicion 8",
        "fecha_edicion": "Agosto 2026",
        "secciones_r02": [
            {"nombre": "QUÍMICOS", "aspectos": [
                "El dosificador de químicos cuenta con suficiente producto.",
                "El dosificador se encuentra funcionando con normalidad.",
                "Los productos químicos de limpieza están resguardados, almacenados correctamente e identificados.",
                "No se encuentra producto no autorizado.",
            ]},
            {"nombre": "INSTALACIONES Y SUMINISTROS", "aspectos": [
                "Área de despacho libre de residuos o contaminantes.",
                "Baños limpios y ordenados; espejos, ventanas y acrílicos para registros en buen estado.",
                "Ventanas y puerta trasera cerradas.", "Lámpara UV funcionando.",
                "Dosificador de químicos en buen estado.", "Cortinas plásticas limpias.",
                "Dispensadores de jabón y alcohol gel con suficiente producto.",
                "Dispensadores de jabón y alcohol gel en buen estado.",
                "Toallas de papel para secado de manos o secador en buen estado.",
                "Estaciones de lavado de manos y lavatrastos en buen estado.",
                "Lámparas de corte, empaque, bodegas refrigeradas, alistamiento y despacho en buen estado.",
                "Botes de basura limpios.", "Botes de basura en buen estado y ubicados en áreas de proceso.",
                "Cuartos fríos funcionando con regularidad y temperatura establecida.",
                "Ecofiltro en buen estado.", "Puertas de ingreso, elevador y botiquín en buen estado.",
                "Cobertura acrílica de estación de manguera contra incendios en buen estado.",
                "Ventana de persiana en buen estado.", "Acrílicos de registros en buen estado.",
            ]},
            {"nombre": "ALISTAMIENTO", "aspectos": [
                "Pisos limpios.", "Pisos en buen estado.", "Drenajes limpios y en buen estado.",
                "Mesas limpias y ordenadas.", "Equipo en buen estado.", "Cajillas del color del área (azul).",
            ]},
            {"nombre": "CF01", "aspectos": [
                "Piso en buen estado.", "Pisos limpios.", "Producto ordenado.", "Producto identificado.",
                "Cajilla de arrastre cuando aplica.", "No hay producto abierto almacenado.",
                "Estantes y cajillas en buen estado.",
            ]},
            {"nombre": "ÁREA DE CORTE Y EMPAQUE DE QUESOS", "aspectos": [
                "Piso en buen estado.", "Limpieza y balanzas.", "Pisos limpios.", "Drenajes limpios.",
                "Mesas en buen estado.", "Mesas limpias.", "Equipo y utensilios ordenados.",
                "Cuchillos íntegros.", "Tablas limpias.", "Selladora Multivac limpia y en buen estado.",
                "Ausencia de plásticos sobre mesas o termoformadoras.",
            ]},
            {"nombre": "ÁREA DE CORTE Y EMPAQUE EMBUTIDOS Y JAMONES", "aspectos": [
                "Piso en buen estado.", "Limpieza de balanzas.", "Pisos limpios.", "Drenajes limpios.",
                "Mesas en buen estado.", "Mesas limpias.", "Equipo y utensilios ordenados.",
                "Cuchillos íntegros.", "Bizerba en buen estado.", "Bizerba y piezas limpias.",
                "Cortadoras manuales en buen estado.", "Cortadoras manuales limpias.", "Discos íntegros.",
                "Termoformadora en buen estado.", "Termoformadora limpia.", "Ausencia de equipos descompuestos.",
                "Muebles ordenados.", "Ausencia de plásticos.", "Acrílicos de registros en buen estado.",
                "Termómetros en buen estado.",
            ]},
            {"nombre": "CF02", "aspectos": [
                "Piso en buen estado.", "Pisos limpios.", "Estanterías en buen estado.",
                "Producto ordenado y rotulado.", "Integridad del producto.",
                "Estibas rotuladas con advertencia de alérgeno.",
            ]},
            {"nombre": "CF03", "aspectos": [
                "Piso en buen estado.", "Pisos limpios.", "Estanterías en buen estado.",
                "Producto ordenado y rotulado.", "Integridad del producto.",
                "Estibas rotuladas con advertencia de alérgeno.",
            ]},
        ],
    },

    "R-36": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de control de limpieza",
        "titulo_linea2": "de areas de corte, empaque y alistamiento",
        "edicion": "Edicion 3",
        "fecha_edicion": "Septiembre 2025",
        "ubicacion_opciones": ["CCF Embutidos", "CCF Quesos", "Alistamiento"],
        "columnas": [
            {"nombre": "Dispensador de toalla", "codigo": "DT", "icono": "dispensador_toalla_r36"},
            {"nombre": "Papel toalla (rollo)", "codigo": "PT", "icono": "papel_toalla_rollo_r36"},
            {"nombre": "Alcohol gel", "codigo": "AG", "icono": "alcohol_gel_r36"},
            {"nombre": "Lavado de manos", "codigo": "LM", "icono": "tabla_cuchillos_r36"},
            {"nombre": "Lavamanos", "codigo": "LV", "icono": "lavado_manos_r36"},
            {"nombre": "Tabla y cuchillos", "codigo": "TC", "icono": "lavamanos_r36"},
            {"nombre": "Cortadora", "codigo": "CO", "icono": "cortadora_r36"},
            {"nombre": "Selladora", "codigo": "SE", "icono": "selladora_r36"},
            {"nombre": "Mesa de trabajo", "codigo": "MT", "icono": "mesa_trabajo_r36"},
            {"nombre": "Equipo", "codigo": "EQ", "icono": "equipo_r36"},
            {"nombre": "Basurero", "codigo": "BA", "icono": "basurero_r36"},
            {"nombre": "Piso", "codigo": "PI", "icono": "piso_r36"},
            {"nombre": "Pared", "codigo": "PA", "icono": "pared_r36"},
            {"nombre": "Cortina plastica", "codigo": "CP", "icono": "cortina_plastica_r36"},
            {"nombre": "Techo", "codigo": "TE", "icono": "techo_r36"},
            {"nombre": "Ventana", "codigo": "VE", "icono": "ventana_r36"},
            {"nombre": "Puerta", "codigo": "PU", "icono": "puerta_r36"},
            {"nombre": "Pediluvio", "codigo": "PL", "icono": "pediluvio_r36"},
            {"nombre": "Cepillo", "codigo": "CE", "icono": "cepillo_r36"},
        ],
    },
}

# Formularios diarios pendientes de conexión con los formatos existentes.
# Aunque algunos PDF originales son semanales o mensuales, aquí se registran
# como un chequeo independiente por cada día de llenado.
CATALOGO_DIARIO = {
    "R-01": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro de control de cloro residual en agua",
        "titulo_linea2": "Puntos de monitoreo",
        "edicion": "Edición 6",
        "fecha_edicion": "Septiembre 2024",
        "puntos_monitoreo": [
            "Ingreso producción",
            "Lavamanos Queso",
            "Lavadero Jamones",
        ],
        "campos": ["Ingreso producción", "Lavamanos Queso", "Lavadero Jamones"],
        "unidad": "ppm",
        "rango": "0.5 a 1.0 ppm",
        "notas": [
            "El valor debe estar entre 0.5 y 1.0 ppm.",
            "Se realiza tres veces por semana; si hay desviación, se realiza todos los días de la semana.",
            "Si el valor se aproxima a 1 ppm, verificar a diario hasta que sea inferior a 1 ppm.",
            "Si el valor es inferior a 0.5, revisar indicaciones del POE-01.",
        ],
    },
    "R-05": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de limpieza intermedia",
        "titulo_linea2": "CCF Embutidos / CCF Quesos",
        "edicion": "Edición 1",
        "fecha_edicion": "Septiembre 2024",
        "ubicacion_opciones": ["CCF Embutidos", "CCF Quesos"],
        "producto_label": "Producto nuevo",
        "campos": ["Lavamanos", "Tabla y cuchillos", "Cortadora", "Selladora", "Mesa de trabajo", "Equipo", "Basurero", "Pisos"],
        "iconos": ["r05_img_01", "r05_img_05", "r05_img_06", "r05_img_07", "r05_img_08", "r05_img_03", "r05_img_02", "r05_img_04"],
    },
    "R-10": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de control de temperatura",
        "titulo_linea2": "Cuartos fríos y áreas de proceso",
        "edicion": "Edición 11",
        "fecha_edicion": "Junio 2025",
        "ubicacion_label": "No. de Cuarto / área",
        "ubicacion_opciones": ["CF01", "CF02", "CF03", "Ambiente Embutido", "Ambiente Queso", "Ambiente Ingreso", "CF04", "CF05"],
        "campos": ["Temperatura", "Observaciones"],
        "horarios": ["07:30", "12:30", "15:30"],
        "notas": [
            "Verificar y registrar la temperatura en cada horario.",
            "Registrar cualquier desviación en observaciones.",
        ],
    },
    "R-11": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro de limpieza de casilleros",
        "titulo_linea2": "Chequeo diario",
        "edicion": "Edición 1",
        "fecha_edicion": "Agosto 2024",
        "campos": [f"L{numero}" for numero in range(1, 26)],
        "notas": [
            "Limpieza: Marque con un (✔) si realizó la limpieza y con una (x) si no la realizó.",
            "El registro se llena una vez todas las semanas.",
        ],
    },
    "R-27": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de limpieza de áreas",
        "titulo_linea2": "Comedor",
        "edicion": "Edición 5",
        "fecha_edicion": "Septiembre 2025",
        "campos": ["Mesas", "Paredes", "Lavaplatos", "Pisos", "Basureros", "Ventanas", "Puertas"],
        "iconos": ["r27_img_03", "r27_img_06", "r27_img_07", "r27_img_02", "r27_img_01", "r27_img_04", "r27_img_05"],
    },
    "R-38": {
        "modulo": "RUTA",
        "titulo_linea1": "Registro de limpieza",
        "titulo_linea2": "Área de alistamiento, vehículos refrigerados y hieleras",
        "edicion": "Edición 7",
        "fecha_edicion": "Febrero 2024",
        "campos": ["C-442 BQJ", "C-603 BVF", "Hieleras"],
        "iconos": ["r38_img_01", "r38_img_01", "r38_img_02"],
    },
    "R-71": {
        "modulo": "RUTA",
        "titulo_linea1": "Registro de revisión de ruta",
        "titulo_linea2": "Chequeo de vehículos, entrega y recorrido",
        "edicion": "Edición 1",
        "fecha_edicion": "Septiembre 2026",
        "secciones": [
            {
                "titulo": "Cabina",
                "items": [
                    "No se encuentran residuos físicos dentro de la cabina.",
                    "Limpieza y orden.",
                    "Útiles de emergencia en buen estado y completos.",
                    "Tienen todos los insumos de entrega de productos.",
                    "Llantas en buen estado / infladas.",
                    "Llanta de repuesto.",
                    "Vigencia de tarjeta de circulación y calcomanía.",
                    "2 retrovisores.",
                    "No cuenta con daños externos.",
                    "Cuenta con candado.",
                    "Producto tiende cercanas al frente.",
                    "Producto tiende lejanas al fondo.",
                    "Producto en atmosfera en una cajilla aparte.",
                    "El camión cumple con la temperatura de carga (4 a 8 grados).",
                    "Cuenta con los documentos de conteo.",
                    "Cuentan con redecilla.",
                    "El producto se encuentra en cajillas rotuladas con cajilla de arrastre.",
                ],
            },
            {
                "titulo": "Control de temperatura",
                "modo": "texto",
                "items": [
                    "Temperatura del camión al salir.",
                    "Hora de salida.",
                    "Temperatura del camión de retorno.",
                    "Hora de llegada.",
                ],
            },
            {
                "titulo": "Personal",
                "items": [
                    "Uniforme completo.",
                    "Uñas cortas.",
                    "No accesorios externos (reloj, cadenas, pulseras, anillos etc).",
                    "Validación de licencia.",
                ],
            },
            {
                "titulo": "Furgón",
                "items": [
                    "No se encuentran residuos físicos dentro.",
                    "Limpieza y orden.",
                    "No tiene imperfecciones.",
                ],
            },
            {
                "titulo": "Inspección general del camión de retorno",
                "items": [
                    "Llantas en buen estado / infladas.",
                    "Llanta de repuesto.",
                    "2 retrovisores.",
                    "No cuenta con daños externos.",
                    "Cuenta con candado.",
                ],
            },
        ],
        "notas": [
            "Este formato corresponde a una revisión completa del recorrido y la entrega.",
            "Se debe validar el vehículo, la ruta, la salida, la llegada, la entrega y cualquier incidencia.",
            "Las observaciones generales deben registrarse al final del chequeo.",
        ],
    },
    "R-07": {
        "modulo": "RUTA",
        "titulo_linea1": "Registro de control de ingreso de productos",
        "titulo_linea2": "y material de empaque",
        "edicion": "Edición 3",
        "fecha_edicion": "Abril 2024",
        "modo": "ingreso_productos",
        "filas_producto": 5,
        "campos_recepcion": [
            "Proveedor",
            "Origen",
            "Bodega receptora",
            "Encargado de recepción",
            "Fecha de recepción",
            "Nombre de verificación",
            "Temperatura de la unidad (contenedor)",
            "Observaciones",
        ],
        "secciones_control": [
            {
                "titulo": "Contaminantes",
                "items": [
                    "Contenedor libre de contaminantes físicos",
                    "Contenedor libre de contaminantes químicos",
                    "Contenedor cumple con temperatura",
                    "No presenta olores extraños",
                ],
            },
            {
                "titulo": "Documentación",
                "items": [
                    "Cuenta con Certificado de Calidad",
                    "Cuenta con ficha técnica",
                    "Cuenta con documento de trazabilidad",
                ],
            },
        ],
        "notas": ["Clave: C=Cumple; NC=No Cumple; NA=No Aplica."],
    },
    "R-39": {
        "modulo": "RUTA",
        "titulo_linea1": "Registro de Control Temperatura Camión",
        "titulo_linea2": "refrigerado",
        "edicion": "Edición 2",
        "fecha_edicion": "Febrero 2024",
        "modo": "temperatura_semanal",
        "dias": ["LUNES", "MARTES", "MIÉRCOLES", "JUEVES", "VIERNES", "SÁBADO"],
        "notas": [
            "Registrar la temperatura tomada al inicio y al final del recorrido.",
            "Registrar la hora de inicio y la hora final del recorrido.",
        ],
    },
    "R-21": {
        "modulo": "PRODUCCION",
        "titulo_linea1": "Registro de liberación o rechazo de productos",
        "titulo_linea2": "",
        "edicion": "Edición 3",
        "fecha_edicion": "Junio 2025",
        "modo": "liberacion_rechazo",
        "filas": 10,
        "notas": [
            "Criterios para evaluar: Presentación, vacío, fecha, lote, logo o etiqueta y presencia de algún contaminante.",
            "Si algún criterio evaluado no cumple, se revisará el lote completo y se establecerá si el producto se reprocesa o se descarta.",
        ],
    },
    "R-43": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de limpieza",
        "titulo_linea2": "Bodega seca",
        "edicion": "Edición 6",
        "fecha_edicion": "Agosto 2026",
        "campos": ["Pisos", "Paredes", "Racks", "Tarimas"],
        "iconos": ["r43_img_01", "r43_img_02", "r43_img_03", "r43_img_04"],
        "notas": [
            "Limpieza: Marque con un (✔) si realizó la limpieza y con una (x) si no la realizó.",
            "Las Tarimas se deben de limpiar al menos 1 vez al mes.",
        ],
    },
    "R-67": {
        "modulo": "LIMPIEZA",
        "titulo_linea1": "Registro de limpieza",
        "titulo_linea2": "Área de lavado",
        "edicion": "Edición 2",
        "fecha_edicion": "Julio 2026",
        "campos": ["Tarimas", "Pila", "Canastas", "Rejillas", "Basureros"],
        "iconos": ["r67_img_04", "r67_img_03", "r67_img_05", "r67_img_02", "r67_img_01"],
        "notas": [
            "Limpieza: Marque con un (✔) si cumple y con una (x) si no cumple.",
            "Existencia: Marcar con un (✔) si cumple y con una (x) si no cumple.",
        ],
    },
    "R-28": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro de accidentes Laborales",
        "titulo_linea2": "",
        "edicion": "Edición 2",
        "fecha_edicion": "Sep/2026",
        "modo": "accidente_laboral",
        "notas": [
            "Documentar todos los accidentes ocurridos dentro de la planta de empaque de productos cárnicos curados.",
            "Completar este formulario inmediatamente después de que ocurra un accidente.",
        ],
    },
    "R-50": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro de Control de Limpieza, Desinfección y Rotulación de cuartos",
        "titulo_linea2": "",
        "edicion": "Edición 3",
        "fecha_edicion": "junio 2025",
        "modo": "limpieza_cuartos",
        "secciones_limpieza": [
            {"codigo": "cf1", "titulo": "CF1", "descripcion": "Cuarto Frío Paquetería"},
            {"codigo": "cf2", "titulo": "CF2", "descripcion": "Cuarto Frío"},
            {"codigo": "cf3", "titulo": "CF3", "descripcion": "Cuarto Congelado"},
        ],
        "semanas": 5,
        "controles_limpieza": ["Techo", "Paredes", "Estanterías", "Drenajes", "Piso"],
        "aspectos_verificacion": [
            "El área se encuentra limpia y libre de residuos visibles",
            "Se ha realizado la limpieza según el procedimiento establecido",
            "Los utensilios de limpieza están en buen estado y almacenados adecuadamente",
            "Se registró la actividad de limpieza en el formato correspondiente R-50",
            "Las superficies (paredes, pisos, techos) están íntegras y sin acumulación de suciedad",
            "Las trampas de agua y drenajes están limpias y funcionan correctamente",
            "Cada estiba se encuentra marquillada con el nombre, lote y consumo preferente del producto almacenado",
            "Los registros R-50 están correctamente completados y al día",
            "Se archivan y conservan los formatos R-50 de forma ordenada y accesible para su revisión",
            "El área asegura la segregación de productos con alérgenos.",
            "Hay una marquilla visible que indique claramente la presencia de alérgenos por estiba",
        ],
        "notas": [
            "Marcar con un (✓) si la limpieza fue adecuada y con una (x) si no fue adecuada.",
            "La limpieza profunda de techo, paredes y estanterías se realiza únicamente 1 vez al mes, pero debe revisarse 1 vez a la semana si hay suciedad que necesite limpieza inmediata.",
        ],
    },
    "R-53": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro de verificación de equipos de medición",
        "titulo_linea2": "",
        "edicion": "Edición 02",
        "fecha_edicion": "Junio 2026",
        "modo": "verificacion_medicion",
        "filas": 10,
        "equipos": [
            ("AZ-001", "Hanna Instruments", "HI151-1", "Rojo"),
            ("AZ-002", "Hanna Instruments", "HI151-3", "Amarillo"),
            ("AZ-003", "WINCO", "TMT-DG4", "Blanco"),
        ],
        "notas": [
            "Rangos de aceptación: Termómetro T ≤ ±1 °C.",
            "SI CUMPLE / NO CUMPLE.",
        ],
    },
    "R-74": {
        "modulo": "CALIDAD",
        "titulo_linea1": "Registro de Lavado de Manos",
        "titulo_linea2": "",
        "edicion": "Edición 02",
        "fecha_edicion": "Marzo 2026",
        "modo": "lavado_manos",
        "bloques": 6,
        "horarios": ["8:00 a. m.", "10:00 a. m.", "12:00 a. m.", "2:00 p. m.", "4:00 p. m."],
        "colaboradores": ["Astrid Ajanel", "Yolanda Mejía", "Petronila Lopez", "Isabel García", "Gladys Perez", "Sara Balán"],
        "notas": [
            "Marque según corresponda: ✓ Cumple, X No Cumple, N/A No Aplica.",
        ],
    },
}