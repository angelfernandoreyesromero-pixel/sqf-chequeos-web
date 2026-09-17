"""
Generador de PDFs para AZ Chequeos
Usa FPDF2 para replicar el formato de los registros originales.
"""

import os
import json
from datetime import datetime
from fpdf import FPDF

# Carpeta donde se guardan los PDFs generados
CARPETA_PDFS = os.path.join(os.path.dirname(__file__), 'static', 'pdfs')
os.makedirs(CARPETA_PDFS, exist_ok=True)

# Ruta al logo (ajusta si tu logo tiene otro nombre/ubicación)
RUTA_LOGO = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static', 'img', 'logo.png')


class PDFBase(FPDF):
    """Clase base con el encabezado estándar de Comercializadora AZ (logo | título | edición)."""

    def __init__(self, entry, codigo):
        super().__init__(orientation='L', unit='mm', format='A4')  # horizontal, como las tablas originales
        self.entry = entry
        self.codigo = codigo
        self.set_auto_page_break(auto=True, margin=15)
        self.add_page()

    def header(self):
        alto_header = 20
        ancho_pagina = self.w - 2 * self.l_margin

        x_inicio = self.l_margin
        y_inicio = self.get_y()

        # Caja logo + nombre empresa (izquierda)
        ancho_logo_box = 60
        self.rect(x_inicio, y_inicio, ancho_logo_box, alto_header)
        if os.path.exists(RUTA_LOGO):
            self.image(RUTA_LOGO, x_inicio + 2, y_inicio + 2, 16, 16)
            self.set_xy(x_inicio + 20, y_inicio)
        else:
            self.set_xy(x_inicio + 2, y_inicio)
        self.set_font('Helvetica', 'B', 10)
        self.multi_cell(ancho_logo_box - 20, alto_header, "Comercializadora AZ", align='L')

        # Caja título (centro)
        ancho_titulo_box = ancho_pagina - ancho_logo_box - 45
        self.set_xy(x_inicio + ancho_logo_box, y_inicio)
        self.rect(x_inicio + ancho_logo_box, y_inicio, ancho_titulo_box, alto_header)
        self.set_font('Helvetica', 'B', 12)
        titulo = self.entry.get('titulo_linea1', '')
        if self.entry.get('titulo_linea2'):
            titulo += " " + self.entry['titulo_linea2']
        self.set_xy(x_inicio + ancho_logo_box, y_inicio + 4)
        self.multi_cell(ancho_titulo_box, 6, titulo, align='C')

        # Caja edición (derecha)
        x_edicion = x_inicio + ancho_logo_box + ancho_titulo_box
        ancho_edicion_box = ancho_pagina - ancho_logo_box - ancho_titulo_box
        self.rect(x_edicion, y_inicio, ancho_edicion_box, alto_header)
        self.set_xy(x_edicion, y_inicio + 2)
        self.set_font('Helvetica', '', 9)
        self.multi_cell(
            ancho_edicion_box, 5,
            f"{self.codigo}\n{self.entry.get('edicion', '')}\n{self.entry.get('fecha_edicion', '')}",
            align='C'
        )

        self.set_y(y_inicio + alto_header + 5)


def _valor(datos, clave, default=""):
    return datos.get(clave, default) or default


def generar_pdf_personal(entry, codigo, datos, ruta_salida):
    """
    Genera el PDF del tipo 'personal' (ej. R-12).
    'datos' es el diccionario proveniente de request.form (guardado en datos_json).
    """
    pdf = PDFBase(entry, codigo)

    # --- Datos generales ---
    pdf.set_font('Helvetica', '', 9)
    pdf.cell(0, 6, f"Fecha: {_valor(datos, 'fecha')}    Responsable: {_valor(datos, 'responsable')}", ln=1)
    pdf.ln(2)

    columnas = entry.get('columnas', [])
    personal_fijo = entry.get('personal_fijo', [])

    # --- Anchos de tabla ---
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    ancho_nombre = 35
    ancho_obs = 45
    ancho_aspecto = (ancho_pagina - ancho_nombre - ancho_obs) / max(len(columnas), 1)
    alto_fila = 8

    # --- Encabezado de tabla ---
    pdf.set_font('Helvetica', 'B', 7)
    pdf.set_fill_color(230, 230, 230)
    pdf.cell(ancho_nombre, alto_fila, "Nombre", border=1, align='C', fill=True)
    for col in columnas:
        pdf.cell(ancho_aspecto, alto_fila, col.get('nombre', ''), border=1, align='C', fill=True)
    pdf.cell(ancho_obs, alto_fila, "Observaciones", border=1, align='C', fill=True)
    pdf.ln(alto_fila)

    # --- Filas por persona ---
    pdf.set_font('Helvetica', '', 7)
    for idx, persona in enumerate(personal_fijo):
        pdf.cell(ancho_nombre, alto_fila, persona, border=1)
        for col in columnas:
            campo = f"persona_{idx}_{col.get('codigo', '')}"
            valor = _valor(datos, campo, "-")
            simbolo = "OK" if valor == "CUMPLE" else ("X" if valor == "NO CUMPLE" else valor)
            pdf.cell(ancho_aspecto, alto_fila, simbolo, border=1, align='C')
        obs = _valor(datos, f"persona_{idx}_observaciones", "")
        pdf.cell(ancho_obs, alto_fila, obs, border=1)
        pdf.ln(alto_fila)

    # --- Firmas ---
    pdf.ln(10)
    y_firmas = pdf.get_y()
    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, "Firma de responsable: ______________________", border=0)
    pdf.cell(ancho_pagina / 2, 6, "Firma verificación: ______________________", border=0, ln=1)

    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf(codigo, tipo, entry, datos):
    """
    Punto de entrada único. Dispatcha según el tipo de formulario.
    Devuelve la ruta relativa del PDF generado (para guardar en pdf_url).
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    nombre_archivo = f"{codigo}_{timestamp}.pdf"
    ruta_absoluta = os.path.join(CARPETA_PDFS, nombre_archivo)

    if tipo == 'personal':
        generar_pdf_personal(entry, codigo, datos, ruta_absoluta)
    else:
        # TODO: implementar generar_pdf_grid, generar_pdf_medicion,
        # generar_pdf_tabla, generar_pdf_secciones (mismo patrón que arriba)
        raise NotImplementedError(f"Generador de PDF para tipo '{tipo}' aún no implementado")

    # Ruta relativa para servir el archivo vía Flask (static/pdfs/archivo.pdf)
    return f"pdfs/{nombre_archivo}"