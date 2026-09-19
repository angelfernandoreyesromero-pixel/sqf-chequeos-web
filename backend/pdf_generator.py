"""
Generador de PDFs para AZ Chequeos
Usa FPDF2 para replicar el formato de los registros originales.
"""

import os
import json
import base64
import binascii
import tempfile
from datetime import datetime
from fpdf import FPDF
from PIL import Image
from time_utils import ahora_guatemala

# Carpeta donde se guardan los PDFs generados
CARPETA_PDFS = os.path.join(os.path.dirname(__file__), 'static', 'pdfs')
os.makedirs(CARPETA_PDFS, exist_ok=True)

RUTAS_LOGO = (
    os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static', 'img', 'logo.png'),
    os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static', 'img', 'logo.jpg'),
    os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static', 'logo.png'),
)
CARPETA_IMAGENES_CATALOGO = os.path.join(
    os.path.dirname(__file__), '..', 'frontend', 'static', 'img', 'catalogos'
)
CARPETA_STATIC = os.path.join(os.path.dirname(__file__), '..', 'frontend', 'static')
RUTA_FUENTE_ESTADOS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def _ruta_logo():
    return next((ruta for ruta in RUTAS_LOGO if os.path.isfile(ruta)), None)


class PDFBase(FPDF):
    """Clase base con el encabezado estándar de Comercializadora AZ (logo | título | edición)."""

    def __init__(self, entry, codigo, orientation='L'):
        super().__init__(orientation=orientation, unit='mm', format='A4')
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
        ruta_logo = _ruta_logo()
        if ruta_logo:
            try:
                self.image(ruta_logo, x_inicio + 2, y_inicio + 2, 16, 16)
            except (OSError, RuntimeError, ValueError):
                pass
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


def _etiqueta_firma(datos, etiqueta, clave):
    """Construye la etiqueta de firma incluyendo el nombre capturado."""
    return f"{etiqueta}: {_valor(datos, clave)}"


def _simbolo_estado(valor):
    """Normaliza los estados del formulario para el PDF."""
    estados = {
        'CUMPLE': '✓',
        'NO CUMPLE': 'X',
        'N/C': 'N/C',
        'N/A': 'N/C',
    }
    return estados.get(valor, valor or 'X')


def _configurar_fuente_estados(pdf):
    """Usa una fuente Unicode para imprimir el símbolo de cumplimiento."""
    if os.path.exists(RUTA_FUENTE_ESTADOS):
        pdf.add_font('DejaVu', '', RUTA_FUENTE_ESTADOS, uni=True)
        pdf.add_font('DejaVu', 'B', RUTA_FUENTE_ESTADOS, uni=True)
        pdf.set_font('DejaVu', '', 7)


def _ruta_imagen_catalogo(icono):
    """Busca la imagen de catálogo usando el nombre configurado en catalogs.py."""
    if not icono:
        return None

    for extension in ('.png', '.jpg', '.jpeg', '.webp'):
        ruta = os.path.join(CARPETA_IMAGENES_CATALOGO, f'{icono}{extension}')
        if os.path.isfile(ruta):
            return ruta
    return None


def _celda_encabezado_catalogo(pdf, columna, ancho, alto=18):
    """Dibuja una celda de columna con su imagen de catálogo, si está disponible."""
    x = pdf.get_x()
    y = pdf.get_y()
    pdf.rect(x, y, ancho, alto)

    ruta_imagen = _ruta_imagen_catalogo(columna.get('icono'))
    alto_imagen = max(alto - 8, 0)
    if ruta_imagen and alto_imagen > 0:
        try:
            with Image.open(ruta_imagen) as imagen:
                imagen_ancho, imagen_alto = imagen.size
            if imagen_ancho > 0 and imagen_alto > 0:
                escala = min((ancho - 2) / imagen_ancho, alto_imagen / imagen_alto)
                imagen_pdf_ancho = imagen_ancho * escala
                imagen_pdf_alto = imagen_alto * escala
                imagen_x = x + (ancho - imagen_pdf_ancho) / 2
                imagen_y = y + 1 + (alto_imagen - imagen_pdf_alto) / 2
                pdf.image(
                    ruta_imagen,
                    x=imagen_x,
                    y=imagen_y,
                    w=imagen_pdf_ancho,
                    h=imagen_pdf_alto,
                )
        except (OSError, RuntimeError, ValueError):
            pass

    pdf.set_xy(x + 1, y + alto - 6)
    pdf.set_font('Helvetica', 'B', 6)
    pdf.multi_cell(ancho - 2, 3, columna.get('nombre', ''), align='C')
    pdf.set_xy(x + ancho, y)


def _agregar_firma(pdf, datos, clave, x, y, ancho=55, alto=16):
    """Decodifica una firma Data URL y la inserta temporalmente en el PDF."""
    firma = _valor(datos, clave)
    if not firma.startswith('data:image/png;base64,'):
        return

    archivo_temporal = None
    try:
        contenido = base64.b64decode(firma.split(',', 1)[1], validate=True)
        archivo_temporal = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
        archivo_temporal.write(contenido)
        archivo_temporal.close()
        pdf.image(archivo_temporal.name, x=x, y=y, w=ancho, h=alto)
    except (ValueError, binascii.Error):
        return
    finally:
        if archivo_temporal is not None:
            try:
                os.unlink(archivo_temporal.name)
            except OSError:
                pass


def _agregar_notas_formato(pdf, entry, ancho_pagina):
    """Agrega la sección de notas/especificaciones del formato al final del PDF."""
    notas = entry.get('notas') or []
    if not notas:
        return

    pdf.ln(8)
    if os.path.exists(RUTA_FUENTE_ESTADOS):
        pdf.add_font('DejaVu', '', RUTA_FUENTE_ESTADOS, uni=True)
        pdf.add_font('DejaVu', 'B', RUTA_FUENTE_ESTADOS, uni=True)
        pdf.set_font('DejaVu', 'B', 8)
    else:
        pdf.set_font('Helvetica', 'B', 8)
    pdf.cell(ancho_pagina, 6, 'Notas del formato', ln=1)
    if os.path.exists(RUTA_FUENTE_ESTADOS):
        pdf.set_font('DejaVu', '', 7)
    else:
        pdf.set_font('Helvetica', '', 7)
    for nota in notas:
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(ancho_pagina, 4, f'- {nota}')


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
    cantidad_filas = entry.get('filas', len(personal_fijo))
    es_tabla_visitas = bool(entry.get('filas'))

    # --- Anchos de tabla ---
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    ancho_nombre = 0 if es_tabla_visitas else 35
    ancho_obs = 0 if es_tabla_visitas else 45
    ancho_aspecto = (ancho_pagina - ancho_nombre - ancho_obs) / max(len(columnas), 1)
    alto_fila = 8

    # --- Encabezado de tabla ---
    pdf.set_font('Helvetica', 'B', 7)
    pdf.set_fill_color(230, 230, 230)
    if ancho_nombre:
        pdf.cell(ancho_nombre, alto_fila, "Nombre", border=1, align='C', fill=True)
    for col in columnas:
        _celda_encabezado_catalogo(pdf, col, ancho_aspecto, alto_fila)
    pdf.cell(ancho_obs, alto_fila, "Observaciones", border=1, align='C', fill=True)
    pdf.ln(alto_fila)

    # --- Filas por persona ---
    if os.path.exists(RUTA_FUENTE_ESTADOS):
        _configurar_fuente_estados(pdf)
    else:
        pdf.set_font('Helvetica', '', 7)
    for idx in range(cantidad_filas):
        persona = _valor(datos, f'persona_{idx}_nombre') if es_tabla_visitas else personal_fijo[idx]
        if ancho_nombre:
            pdf.cell(ancho_nombre, alto_fila, persona, border=1)
        for col in columnas:
            campo = f"persona_{idx}_{col.get('codigo', '')}"
            valor = _valor(datos, campo, "X")
            if es_tabla_visitas and col.get('codigo') in ('firma', 'firma_enterado'):
                x = pdf.get_x()
                y = pdf.get_y()
                pdf.rect(x, y, ancho_aspecto, alto_fila)
                _agregar_firma(pdf, datos, campo, x + 1, y + 1, ancho_aspecto - 2, alto_fila - 2)
                pdf.set_xy(x + ancho_aspecto, y)
            else:
                simbolo = _simbolo_estado(valor)
                pdf.cell(ancho_aspecto, alto_fila, simbolo, border=1, align='C')
        if ancho_obs:
            obs = _valor(datos, f"persona_{idx}_observaciones", "")
            pdf.cell(ancho_obs, alto_fila, obs, border=1)
        pdf.ln(alto_fila)

    if es_tabla_visitas:
        pdf.output(ruta_salida)
        return ruta_salida

    # --- Firmas ---
    pdf.ln(10)
    y_firmas = pdf.get_y()
    pdf.set_font('Helvetica', '', 8)
    mitad_pagina = ancho_pagina / 2
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, "Firma de responsable", "responsable"), border=0)
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, "Firma verificacion", "supervisor"), border=0, ln=1)
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas + 6)
    _agregar_firma(pdf, datos, 'firma_verificacion', pdf.l_margin + mitad_pagina, y_firmas + 6)

    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_diario(entry, codigo, datos, ruta_salida):
    """Genera el PDF de un formulario diario con iconos opcionales en el encabezado."""
    pdf = PDFBase(entry, codigo)
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    campos = entry.get('campos', [])
    iconos = entry.get('iconos', [])
    ancho_campo = ancho_pagina / max(len(campos), 1)

    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, f"Fecha: {_valor(datos, 'fecha')}")
    pdf.cell(ancho_pagina / 2, 6, f"Responsable: {_valor(datos, 'responsable')}", ln=1)
    if entry.get('ubicacion_opciones'):
        pdf.cell(ancho_pagina, 6, f"Ubicacion: {_valor(datos, 'ubicacion')}", ln=1)
    pdf.cell(ancho_pagina / 2, 6, f"Supervisor: {_valor(datos, 'supervisor')}", ln=1)
    if entry.get('producto_label'):
        pdf.cell(ancho_pagina, 6, f"{entry['producto_label']}: {_valor(datos, 'producto')}", ln=1)
    pdf.ln(3)

    alto_encabezado = 24
    for indice, campo in enumerate(campos):
        columna = {'nombre': campo, 'icono': iconos[indice] if indice < len(iconos) else None}
        _celda_encabezado_catalogo(pdf, columna, ancho_campo, alto_encabezado)
    pdf.ln(alto_encabezado)

    if os.path.exists(RUTA_FUENTE_ESTADOS):
        _configurar_fuente_estados(pdf)
    else:
        pdf.set_font('Helvetica', '', 8)
    for indice, campo in enumerate(campos):
        valor = _valor(datos, f'cumple_{indice}', 'X')
        pdf.cell(ancho_campo, 10, _simbolo_estado(valor), border=1, align='C')
    pdf.ln(12)
    pdf.set_font('Helvetica', '', 8)
    pdf.multi_cell(ancho_pagina, 6, f"Observaciones: {_valor(datos, 'observaciones')}", border=1)
    _agregar_notas_formato(pdf, entry, ancho_pagina)

    y_firmas = pdf.get_y() + 8
    pdf.set_y(y_firmas)
    mitad_pagina = ancho_pagina / 2
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, "Firma de responsable", "responsable"))
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, "Firma supervisor", "supervisor"), ln=1)
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas + 6)
    _agregar_firma(pdf, datos, 'firma_supervisor', pdf.l_margin + mitad_pagina, y_firmas + 6)

    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_r10(entry, codigo, datos, ruta_salida):
    """Genera R-10 incluyendo las fotografías tomadas en cada horario."""
    pdf = PDFBase(entry, codigo, orientation='P')
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    carpeta_static = CARPETA_STATIC

    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, f"Fecha: {_valor(datos, 'fecha')}")
    pdf.cell(ancho_pagina / 2, 6, f"Responsable: {_valor(datos, 'responsable')}", ln=1)
    pdf.cell(ancho_pagina / 2, 6, f"Supervisor: {_valor(datos, 'supervisor')}", ln=1)
    pdf.ln(3)

    for indice, horario in enumerate(entry.get('horarios', [])):
        pdf.set_font('Helvetica', 'B', 9)
        pdf.cell(ancho_pagina, 7, f"Horario: {horario}", border=1, ln=1)
        pdf.set_font('Helvetica', '', 8)
        temperatura = _valor(datos, f'temperatura_{indice}')
        if not temperatura and _valor(datos, f'foto_{indice}'):
            temperatura = 'Ver imagen'
        temperatura = temperatura or 'X'
        pdf.cell(ancho_pagina / 2, 7, f"Temperatura: {temperatura}", border=1)
        pdf.cell(ancho_pagina / 2, 7, f"Observaciones: {_valor(datos, f'observaciones_{indice}')}", border=1, ln=1)

        ruta_foto = _valor(datos, f'foto_{indice}')
        if ruta_foto:
            ruta_absoluta = os.path.join(carpeta_static, ruta_foto)
            if os.path.isfile(ruta_absoluta):
                try:
                    with Image.open(ruta_absoluta) as imagen:
                        imagen_ancho, imagen_alto = imagen.size
                    ancho_max = min(ancho_pagina, 105)
                    alto_max = 42
                    escala = min(ancho_max / imagen_ancho, alto_max / imagen_alto)
                    ancho_foto = imagen_ancho * escala
                    alto_foto = imagen_alto * escala
                    x_foto = pdf.l_margin + (ancho_pagina - ancho_foto) / 2
                    pdf.image(ruta_absoluta, x=x_foto, y=pdf.get_y() + 3, w=ancho_foto, h=alto_foto)
                    pdf.set_y(pdf.get_y() + alto_foto + 6)
                except (OSError, RuntimeError, ValueError):
                    pdf.cell(ancho_pagina, 7, 'Fotografía no disponible', border=1, ln=1)
            else:
                pdf.cell(ancho_pagina, 7, 'Fotografía no disponible', border=1, ln=1)
        else:
            pdf.cell(ancho_pagina, 7, 'Sin fotografía', border=1, ln=1)
        pdf.ln(2)

    _agregar_notas_formato(pdf, entry, ancho_pagina)

    y_firmas = pdf.get_y() + 2
    pdf.set_y(y_firmas)
    pdf.set_font('Helvetica', '', 8)
    mitad_pagina = ancho_pagina / 2
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, 'Firma de responsable', 'responsable'))
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, 'Firma supervisor', 'supervisor'), ln=1)
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas + 6)
    _agregar_firma(pdf, datos, 'firma_supervisor', pdf.l_margin + mitad_pagina, y_firmas + 6)
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_r01(entry, codigo, datos, ruta_salida):
    """Genera R-01 como tabla de puntos de monitoreo."""
    pdf = PDFBase(entry, codigo, orientation='P')
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    anchos = [27, 43, 25, 36, 36, ancho_pagina - 167]
    encabezados = ['Fecha', 'Punto de monitoreo', 'Resultado*', 'Firma Responsable', 'Vo.Bo. Supervisor', 'Observaciones']
    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, f"Responsable: {_valor(datos, 'responsable')}")
    pdf.cell(ancho_pagina / 2, 6, f"Supervisor: {_valor(datos, 'supervisor')}", ln=1)
    pdf.ln(4)
    pdf.set_font('Helvetica', 'B', 7)
    for encabezado, ancho in zip(encabezados, anchos):
        pdf.cell(ancho, 12, encabezado, border=1, align='C')
    pdf.ln(12)
    pdf.set_font('Helvetica', '', 7)
    for indice, punto in enumerate(entry.get('puntos_monitoreo', [])):
        valores = [
            _valor(datos, f'r01_{indice}_fecha'), punto,
            _valor(datos, f'r01_{indice}_resultado', 'X'),
        ]
        for valor, ancho in zip(valores, anchos[:3]):
            pdf.cell(ancho, 14, valor, border=1, align='C')
        for firma, ancho in zip(('responsable', 'supervisor'), anchos[3:5]):
            x, y = pdf.get_x(), pdf.get_y()
            pdf.rect(x, y, ancho, 14)
            _agregar_firma(pdf, datos, f'r01_{indice}_firma_{firma}', x + 1, y + 1, ancho - 2, 12)
            pdf.set_xy(x + ancho, y)
        pdf.cell(anchos[5], 14, _valor(datos, f'r01_{indice}_observaciones'), border=1)
        pdf.ln(14)
    pdf.ln(4)
    pdf.set_font('Helvetica', '', 7)
    pdf.multi_cell(ancho_pagina, 5, 'Rango de referencia: 0.5 a 1.0 ppm', border=1)
    _agregar_notas_formato(pdf, entry, ancho_pagina)
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_grid(entry, codigo, datos, ruta_salida):
    """Genera un PDF básico para formularios grid/checklist."""
    pdf = PDFBase(entry, codigo)
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    columnas = entry.get('columnas', [])
    ancho_columna = ancho_pagina / max(len(columnas), 1)

    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, f"Mes: {_valor(datos, 'mes')}")
    pdf.cell(ancho_pagina / 2, 6, f"Ubicacion: {_valor(datos, 'ubicacion')}", ln=1)
    pdf.cell(ancho_pagina / 2, 6, f"Responsable: {_valor(datos, 'responsable')}")
    pdf.cell(ancho_pagina / 2, 6, f"Supervisor: {_valor(datos, 'supervisor')}", ln=1)
    pdf.cell(ancho_pagina, 6, f"Fecha: {_valor(datos, 'fecha')}", ln=1)
    pdf.ln(3)

    for columna in columnas:
        _celda_encabezado_catalogo(pdf, columna, ancho_columna, 24)
    pdf.ln(24)

    if os.path.exists(RUTA_FUENTE_ESTADOS):
        _configurar_fuente_estados(pdf)
    else:
        pdf.set_font('Helvetica', '', 8)
    for indice, columna in enumerate(columnas, 1):
        valor = _valor(datos, f'item_{indice}', '')
        pdf.cell(ancho_columna, 10, '✓' if valor else 'X', border=1, align='C')
    pdf.ln(12)
    pdf.set_font('Helvetica', '', 8)
    pdf.multi_cell(ancho_pagina, 6, f"Observaciones: {_valor(datos, 'observaciones')}", border=1)
    _agregar_notas_formato(pdf, entry, ancho_pagina)

    y_firmas = pdf.get_y() + 8
    pdf.set_y(y_firmas)
    mitad_pagina = ancho_pagina / 2
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, "Firma de responsable", "responsable"))
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, "Firma supervisor", "supervisor"), ln=1)
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas + 6)
    _agregar_firma(pdf, datos, 'firma_supervisor', pdf.l_margin + mitad_pagina, y_firmas + 6)

    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_secciones(entry, codigo, datos, ruta_salida):
    """Genera el PDF de un checklist de secciones con imágenes de catálogo."""
    pdf = PDFBase(entry, codigo)
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    columnas = entry.get('columnas', [])
    ancho_columna = ancho_pagina / max(len(columnas), 1)

    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, f"Mes: {_valor(datos, 'mes')}")
    pdf.cell(ancho_pagina / 2, 6, f"Ubicacion: {_valor(datos, 'ubicacion')}", ln=1)
    pdf.cell(ancho_pagina / 2, 6, f"Responsable: {_valor(datos, 'responsable')}")
    pdf.cell(ancho_pagina / 2, 6, f"Supervisor: {_valor(datos, 'supervisor')}", ln=1)
    pdf.cell(ancho_pagina, 6, f"Fecha: {_valor(datos, 'fecha')}", ln=1)
    pdf.ln(3)

    for columna in columnas:
        _celda_encabezado_catalogo(pdf, columna, ancho_columna, 24)
    pdf.ln(24)

    if os.path.exists(RUTA_FUENTE_ESTADOS):
        _configurar_fuente_estados(pdf)
    else:
        pdf.set_font('Helvetica', '', 7)
    for indice, columna in enumerate(columnas, 1):
        valor = _valor(datos, f'item_{indice}', '')
        pdf.cell(ancho_columna, 10, '✓' if valor else 'X', border=1, align='C')
    pdf.ln(12)
    pdf.set_font('Helvetica', '', 8)
    pdf.multi_cell(ancho_pagina, 6, f"Observaciones: {_valor(datos, 'observaciones')}", border=1)
    pdf.multi_cell(ancho_pagina, 6, f"Acciones correctivas: {_valor(datos, 'acciones_correctivas')}", border=1)
    _agregar_notas_formato(pdf, entry, ancho_pagina)

    y_firmas = pdf.get_y() + 8
    pdf.set_y(y_firmas)
    mitad_pagina = ancho_pagina / 2
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, "Firma de responsable", "responsable"))
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, "Firma supervisor", "supervisor"), ln=1)
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas + 6)
    _agregar_firma(pdf, datos, 'firma_supervisor', pdf.l_margin + mitad_pagina, y_firmas + 6)

    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_r02(entry, codigo, datos, ruta_salida):
    """Genera el registro preoperativo R-02 con sus secciones y 79 aspectos."""
    pdf = PDFBase(entry, codigo, orientation='P')
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, f"Fecha: {_valor(datos, 'fecha')}")
    pdf.cell(ancho_pagina / 2, 6, f"Responsable: {_valor(datos, 'responsable')}", ln=1)
    pdf.cell(ancho_pagina, 6, f"Verificado por: {_valor(datos, 'supervisor')}", ln=1)
    pdf.ln(2)

    ancho_aspecto = 82
    ancho_estado = 18
    ancho_obs = (ancho_pagina - ancho_aspecto - (2 * ancho_estado)) / 2
    alto_fila = 7
    indice = 0

    def encabezado():
        pdf.set_font('Helvetica', 'B', 6)
        pdf.set_fill_color(230, 230, 230)
        pdf.cell(ancho_aspecto, 10, 'Aspecto por inspeccionar', border=1, align='C', fill=True)
        pdf.cell(ancho_estado, 10, 'Cumple', border=1, align='C', fill=True)
        pdf.cell(ancho_estado, 10, 'No cumple', border=1, align='C', fill=True)
        pdf.cell(ancho_obs, 10, 'Observaciones', border=1, align='C', fill=True)
        pdf.cell(ancho_obs, 10, 'Acciones correctivas (ejecutadas)', border=1, align='C', fill=True)
        pdf.ln(10)

    encabezado()
    for seccion in entry.get('secciones_r02', []):
        if pdf.get_y() > 265:
            pdf.add_page()
            encabezado()
        pdf.set_font('Helvetica', 'B', 8)
        pdf.set_fill_color(210, 220, 210)
        pdf.cell(ancho_pagina, 7, seccion['nombre'], border=1, fill=True)
        pdf.ln(7)
        pdf.set_font('Helvetica', '', 6)
        for aspecto in seccion.get('aspectos', []):
            if pdf.get_y() > 275:
                pdf.add_page()
                encabezado()
            cumple = _valor(datos, f'r02_{indice}_cumple')
            pdf.multi_cell(ancho_aspecto, alto_fila, aspecto, border=1)
            y_inicio = pdf.get_y() - alto_fila
            x_despues = pdf.l_margin + ancho_aspecto
            pdf.set_xy(x_despues, y_inicio)
            pdf.cell(ancho_estado, alto_fila, '✓' if cumple == 'CUMPLE' else 'X', border=1, align='C')
            pdf.cell(ancho_estado, alto_fila, '✓' if cumple == 'NO CUMPLE' else 'X', border=1, align='C')
            pdf.cell(ancho_obs, alto_fila, _valor(datos, f'r02_{indice}_observaciones'), border=1)
            pdf.cell(ancho_obs, alto_fila, _valor(datos, f'r02_{indice}_acciones'), border=1)
            pdf.set_xy(pdf.l_margin, y_inicio + alto_fila)
            indice += 1

    pdf.ln(8)
    _agregar_notas_formato(pdf, entry, ancho_pagina)
    pdf.set_font('Helvetica', '', 8)
    y_firmas = pdf.get_y()
    pdf.cell(ancho_pagina / 2, 6, _etiqueta_firma(datos, 'Firma responsable', 'responsable'))
    pdf.cell(ancho_pagina / 2, 6, _etiqueta_firma(datos, 'Firma verificado por', 'supervisor'), ln=1)
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas + 6)
    _agregar_firma(pdf, datos, 'firma_supervisor', pdf.l_margin + ancho_pagina / 2, y_firmas + 6)
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_medicion(entry, codigo, datos, ruta_salida):
    """Genera R-61 en formato apaisado con una fila de medicion."""
    pdf = PDFBase(entry, codigo, orientation='L')
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, f"Mes: {_valor(datos, 'mes')}")
    pdf.cell(ancho_pagina / 2, 6, f"Año: {_valor(datos, 'anio')}", ln=1)
    pdf.cell(ancho_pagina / 2, 6, f"Responsable: {_valor(datos, 'responsable')}")
    pdf.cell(ancho_pagina / 2, 6, f"Supervisor: {_valor(datos, 'supervisor')}", ln=1)
    pdf.ln(4)

    encabezados = [
        ('Fecha', 'fecha_medicion'),
        ('Verificacion', 'verificacion'),
        ('Resultado ingreso previo', 'resultado_ingreso_previo'),
        ('Resultado atomizador', 'resultado_atomizador'),
        ('Cumple (si/no)', 'cumple'),
        ('Observaciones', 'observaciones'),
    ]
    anchos = [27, 32, 43, 43, 30, ancho_pagina - 175]
    alto = 12
    pdf.set_font('Helvetica', 'B', 6)
    for (titulo, _), ancho in zip(encabezados, anchos):
        pdf.cell(ancho, alto, titulo, border=1, align='C')
    pdf.ln(alto)
    pdf.set_font('Helvetica', '', 7)
    for (_, clave), ancho in zip(encabezados, anchos):
        pdf.cell(ancho, 18, _valor(datos, clave), border=1, align='C')
    pdf.ln(24)
    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, _etiqueta_firma(datos, 'Firma de responsable', 'responsable'))
    pdf.cell(ancho_pagina / 2, 6, _etiqueta_firma(datos, 'Firma supervisor', 'supervisor'), ln=1)
    y_firmas = pdf.get_y()
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas)
    _agregar_firma(pdf, datos, 'firma_supervisor', pdf.l_margin + ancho_pagina / 2, y_firmas)
    pdf.ln(25)
    _agregar_notas_formato(pdf, entry, ancho_pagina)
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf(codigo, tipo, entry, datos):
    """
    Punto de entrada único. Dispatcha según el tipo de formulario.
    Devuelve la ruta relativa del PDF generado (para guardar en pdf_url).
    """
    timestamp = ahora_guatemala().strftime('%Y%m%d_%H%M%S')
    nombre_archivo = f"{codigo}_{timestamp}.pdf"
    ruta_absoluta = os.path.join(CARPETA_PDFS, nombre_archivo)

    if tipo == 'personal':
        generar_pdf_personal(entry, codigo, datos, ruta_absoluta)
    elif tipo == 'diario':
        if codigo == 'R-01':
            generar_pdf_r01(entry, codigo, datos, ruta_absoluta)
        elif codigo == 'R-10':
            generar_pdf_r10(entry, codigo, datos, ruta_absoluta)
        else:
            generar_pdf_diario(entry, codigo, datos, ruta_absoluta)
    elif tipo == 'grid':
        generar_pdf_grid(entry, codigo, datos, ruta_absoluta)
    elif tipo == 'secciones':
        if codigo == 'R-02':
            generar_pdf_r02(entry, codigo, datos, ruta_absoluta)
        else:
            generar_pdf_secciones(entry, codigo, datos, ruta_absoluta)
    elif tipo == 'medicion':
        generar_pdf_medicion(entry, codigo, datos, ruta_absoluta)
    else:
        # TODO: implementar generar_pdf_grid, generar_pdf_medicion,
        # generar_pdf_tabla, generar_pdf_secciones (mismo patrón que arriba)
        raise NotImplementedError(f"Generador de PDF para tipo '{tipo}' aún no implementado")

    # Ruta relativa para servir el archivo vía Flask (static/pdfs/archivo.pdf)
    return f"pdfs/{nombre_archivo}"