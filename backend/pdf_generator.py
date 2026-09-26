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


def generar_pdf_r71(entry, codigo, datos, ruta_salida):
    """Genera un chequeo de revisión de ruta con todas las secciones del formato."""
    pdf = PDFBase(entry, codigo)
    ancho_pagina = pdf.w - 2 * pdf.l_margin

    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, f"Fecha: {_valor(datos, 'fecha')}")
    pdf.cell(ancho_pagina / 2, 6, f"Responsable: {_valor(datos, 'responsable')}", ln=1)
    pdf.cell(ancho_pagina / 2, 6, f"Supervisor: {_valor(datos, 'supervisor')}", ln=1)
    pdf.ln(3)

    for seccion_idx, seccion in enumerate(entry.get('secciones', [])):
        titulo = seccion.get('titulo') or seccion.get('nombre') or 'Sección'
        items = seccion.get('items', [])
        if not items:
            continue

        pdf.set_font('Helvetica', 'B', 8)
        pdf.set_fill_color(220, 220, 220)
        pdf.cell(ancho_pagina, 8, titulo, border=1, fill=True, ln=1)

        ancho_num = 12
        ancho_item = ancho_pagina - ancho_num - 38 - 38 - 110
        ancho_estado = 38
        ancho_obs = 110
        alto_fila = 9

        pdf.set_font('Helvetica', 'B', 7)
        pdf.cell(ancho_num, alto_fila, '#', border=1, align='C')
        pdf.cell(ancho_item, alto_fila, 'Aspecto por inspeccionar', border=1, align='C')
        if seccion.get('modo') == 'texto':
            pdf.cell(ancho_estado * 2, alto_fila, 'Valor', border=1, align='C')
        else:
            pdf.cell(ancho_estado, alto_fila, 'Cumple', border=1, align='C')
            pdf.cell(ancho_estado, alto_fila, 'No cumple', border=1, align='C')
        pdf.cell(ancho_obs, alto_fila, 'Observaciones', border=1, align='C')
        pdf.ln(alto_fila)

        if os.path.exists(RUTA_FUENTE_ESTADOS):
            _configurar_fuente_estados(pdf)
        else:
            pdf.set_font('Helvetica', '', 7)
        for fila, item in enumerate(items):
            estado = _valor(datos, f'r71_{seccion_idx}_{fila}_estado', '')
            valor = _valor(datos, f'r71_{seccion_idx}_{fila}_valor', '')
            obs = _valor(datos, f'r71_{seccion_idx}_{fila}_observaciones', '')

            pdf.cell(ancho_num, alto_fila, str(fila + 1), border=1, align='C')
            pdf.cell(ancho_item, alto_fila, item, border=1)
            if seccion.get('modo') == 'texto':
                pdf.cell(ancho_estado * 2, alto_fila, valor, border=1, align='C')
            else:
                pdf.cell(ancho_estado, alto_fila, '✓' if estado == 'CUMPLE' else '', border=1, align='C')
                pdf.cell(ancho_estado, alto_fila, 'X' if estado == 'NO CUMPLE' else '', border=1, align='C')
            pdf.cell(ancho_obs, alto_fila, obs, border=1)
            pdf.ln(alto_fila)

        pdf.ln(4)

    pdf.set_font('Helvetica', '', 8)
    pdf.multi_cell(ancho_pagina, 6, f"Observaciones generales: {_valor(datos, 'observaciones')}", border=1)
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


def generar_pdf_r07(entry, codigo, datos, ruta_salida):
    """Genera el formato de ingreso de productos y material de empaque R-07."""
    pdf = PDFBase(entry, codigo)
    ancho_pagina = pdf.w - 2 * pdf.l_margin

    pdf.set_font('Helvetica', 'B', 8)
    campos_recepcion = entry.get('campos_recepcion', [])
    anchos_recepcion = [ancho_pagina / 3] * 3
    for indice, campo in enumerate(campos_recepcion):
        if indice % 3 == 0:
            if indice:
                pdf.ln(7)
            pdf.set_x(pdf.l_margin)
        ancho = anchos_recepcion[indice % 3]
        pdf.cell(ancho * 0.42, 10, campo, border=1, align='C', fill=True)
        pdf.cell(ancho * 0.58, 10, _valor(datos, f'r07_recepcion_{indice}'), border=1)
        if indice % 3 == 2:
            pdf.ln(10)
    if len(campos_recepcion) % 3:
        pdf.ln(10)
    pdf.ln(4)

    pdf.set_font('Helvetica', 'B', 8)
    encabezados = ['Producto', 'Proveedor', 'Vencimiento', 'Lote', 'Presentación', 'Peso total', 'Unidades totales']
    anchos = [58, 31, 28, 28, 35, 38, ancho_pagina - 218]
    for encabezado, ancho in zip(encabezados, anchos):
        pdf.cell(ancho, 12, encabezado, border=1, align='C', fill=True)
    pdf.ln(12)
    pdf.set_font('Helvetica', '', 7)
    for fila in range(entry.get('filas_producto', 0)):
        for columna, ancho in enumerate(anchos):
            pdf.cell(ancho, 12, _valor(datos, f'r07_producto_{fila}_{columna}'), border=1)
        pdf.ln(12)

    pdf.ln(8)
    for seccion_idx, seccion in enumerate(entry.get('secciones_control', [])):
        pdf.set_font('Helvetica', 'B', 8)
        pdf.cell(ancho_pagina, 7, seccion.get('titulo', ''), border=1, fill=True, ln=1)
        anchos_control = [ancho_pagina - 108, 18, 22, 22, 46]
        for encabezado, ancho in zip(['Aspecto', 'C', 'NC', 'NA', 'Observaciones'], anchos_control):
            pdf.cell(ancho, 8, encabezado, border=1, align='C', fill=True)
        pdf.ln(8)
        pdf.set_font('Helvetica', '', 7)
        for fila, item in enumerate(seccion.get('items', [])):
            estado = _valor(datos, f'r07_control_{seccion_idx}_{fila}_estado')
            observaciones = _valor(datos, f'r07_control_{seccion_idx}_{fila}_observaciones')
            pdf.cell(anchos_control[0], 10, item, border=1)
            for opcion, ancho in zip(['C', 'NC', 'NA'], anchos_control[1:4]):
                pdf.cell(ancho, 10, 'X' if estado == opcion else '', border=1, align='C')
            pdf.cell(anchos_control[4], 10, observaciones, border=1)
            pdf.ln(10)
        pdf.ln(4)

    pdf.set_font('Helvetica', 'B', 8)
    pdf.multi_cell(ancho_pagina, 6, 'Clave: C=Cumple; NC=No Cumple; NA=No Aplica.', border=1)
    pdf.multi_cell(ancho_pagina, 6, f"Observaciones generales: {_valor(datos, 'observaciones')}", border=1)
    y_firmas = pdf.get_y() + 8
    pdf.set_y(y_firmas)
    mitad_pagina = ancho_pagina / 2
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, 'Firma de responsable', 'responsable'))
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, 'Firma supervisor', 'supervisor'), ln=1)
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas + 6)
    _agregar_firma(pdf, datos, 'firma_supervisor', pdf.l_margin + mitad_pagina, y_firmas + 6)
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_r39(entry, codigo, datos, ruta_salida):
    """Genera el registro semanal de temperatura del camión refrigerado R-39."""
    pdf = PDFBase(entry, codigo)
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 7, f"Mes: {_valor(datos, 'r39_mes')}", border=1)
    pdf.cell(ancho_pagina / 2, 7, f"Placas del camión: {_valor(datos, 'r39_placas')}", border=1, ln=1)
    pdf.cell(ancho_pagina / 2, 7, f"Responsable: {_valor(datos, 'responsable')}", border=1)
    pdf.cell(ancho_pagina / 2, 7, f"Supervisor: {_valor(datos, 'supervisor')}", border=1, ln=1)
    pdf.ln(5)

    encabezados = ['Día', 'Fecha', 'Temperatura tomada inicio', 'Hora inicio', 'Temperatura tomada final', 'Hora final', 'Firma responsable', 'Firma de verificación']
    anchos = [24, 25, 31, 23, 31, 23, 35, ancho_pagina - 192]
    pdf.set_font('Helvetica', 'B', 6)
    for encabezado, ancho in zip(encabezados, anchos):
        pdf.multi_cell(ancho, 8, encabezado, border=1, align='C', max_line_height=3)
        pdf.set_xy(pdf.get_x() + ancho, pdf.get_y() - 8)
    pdf.ln(8)
    pdf.set_font('Helvetica', '', 6)
    for fila, dia in enumerate(entry.get('dias', [])):
        valores = [
            dia, _valor(datos, f'r39_fecha_{fila}'),
            _valor(datos, f'r39_temp_inicio_{fila}'),
            _valor(datos, f'r39_hora_inicio_{fila}'), _valor(datos, f'r39_temp_final_{fila}'),
            _valor(datos, f'r39_hora_final_{fila}'),
        ]
        for valor, ancho in zip(valores, anchos):
            pdf.cell(ancho, 13, valor, border=1, align='C')
        for clave, ancho in (
            (f'r39_firma_responsable_{fila}', anchos[6]),
            (f'r39_firma_verificacion_{fila}', anchos[7]),
        ):
            x, y = pdf.get_x(), pdf.get_y()
            pdf.rect(x, y, ancho, 13)
            _agregar_firma(pdf, datos, clave, x + 1, y + 1, ancho - 2, 11)
            pdf.set_xy(x + ancho, y)
        pdf.ln(13)
    _agregar_notas_formato(pdf, entry, ancho_pagina)
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_r21(entry, codigo, datos, ruta_salida):
    """Genera las dos páginas del registro de liberación o rechazo R-21."""
    pdf = PDFBase(entry, codigo, orientation='L')
    ancho_pagina = pdf.w - 2 * pdf.l_margin
    pdf.set_font('Helvetica', '', 8)
    pdf.multi_cell(ancho_pagina, 5, 'Objetivo: Garantizar la calidad e inocuidad de los productos procesados y empacados en Comercializadora AZ por medio de la revisión aleatoria basado en la tabla militar de monitoreo.')
    pdf.cell(ancho_pagina / 2, 7, f"Fecha: {_valor(datos, 'r21_fecha')}", border=1)
    pdf.cell(ancho_pagina / 2, 7, f"Nombre del responsable: {_valor(datos, 'r21_responsable')}", border=1, ln=1)
    pdf.ln(4)
    encabezados = ['Fecha', 'Producto', 'Cantidad producidas', 'Cantidad monitoreada', 'Errores encontrados', 'Detalle de error', 'Acción correctiva', 'Liberación o rechazo del lote']
    anchos = [20, 55, 28, 30, 28, 45, 38, ancho_pagina - 244]
    pdf.set_font('Helvetica', 'B', 7)
    for encabezado, ancho in zip(encabezados, anchos):
        pdf.multi_cell(ancho, 7, encabezado, border=1, align='C', max_line_height=3)
        pdf.set_xy(pdf.get_x() + ancho, pdf.get_y() - 7)
    pdf.ln(7)
    pdf.set_font('Helvetica', '', 7)
    for fila in range(entry.get('filas', 0)):
        for columna, ancho in enumerate(anchos):
            pdf.cell(ancho, 12, _valor(datos, f'r21_fila_{fila}_{columna}'), border=1)
        pdf.ln(12)
    pdf.ln(5)
    mitad = ancho_pagina / 2
    pdf.cell(mitad, 6, 'Firma de responsable', border=1)
    pdf.cell(mitad, 6, 'Nombre y firma de verificación', border=1, ln=1)
    y = pdf.get_y()
    for clave, x in [('r21_firma_responsable', pdf.l_margin), ('r21_firma_verificacion', pdf.l_margin + mitad)]:
        pdf.rect(x, y, mitad, 22)
        _agregar_firma(pdf, datos, clave, x + 2, y + 2, mitad - 4, 18)
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 11)
    pdf.cell(ancho_pagina, 8, 'Tabla nivel de calidad aceptable', align='C', ln=1)
    encabezados_nca = ['Rango de muestreo', 'Tamaño de la muestra', 'Aceptación', 'Rechazo', 'Acción si se rechaza']
    filas_nca = [('0 - 25', '1', '', '', 'revisar todo el lote'), ('26 - 50', '3', '3', '1', 'revisar todo el lote'), ('51 - 75', '4', '4', '1', 'revisar todo el lote'), ('76 - 100', '5', '5', '1', 'revisar todo el lote'), ('101 - 200', '10', '10', '1', 'revisar todo el lote'), ('201 - 500', '25', '25', '1', 'revisar todo el lote'), ('501 - 1000', '50', '50', '1', 'revisar todo el lote'), ('1001 - 3500', '175', '175', '1', 'revisar todo el lote')]
    anchos_nca = [55, 55, 45, 45, ancho_pagina - 200]
    pdf.set_font('Helvetica', 'B', 7)
    for encabezado, ancho in zip(encabezados_nca, anchos_nca):
        pdf.cell(ancho, 9, encabezado, border=1, align='C')
    pdf.ln(9)
    pdf.set_font('Helvetica', '', 8)
    for fila in filas_nca:
        for valor, ancho in zip(fila, anchos_nca):
            pdf.cell(ancho, 8, valor, border=1, align='C')
        pdf.ln(8)
    pdf.ln(5)
    pdf.multi_cell(ancho_pagina, 6, 'Criterios para evaluar: Presentación, vacío, fecha, lote, logo o etiqueta y presencia de algún contaminante.')
    pdf.multi_cell(ancho_pagina, 6, 'Si algún criterio evaluado no cumple, se revisará el lote completo y se establecerá si el producto se reprocesa o se descarta.')
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_r28(entry, codigo, datos, ruta_salida):
    """Genera el registro de accidentes laborales R-28 en tres páginas."""
    pdf = PDFBase(entry, codigo, orientation='P')
    ancho = pdf.w - 2 * pdf.l_margin
    fuente = 'Helvetica'

    def titulo(texto):
        pdf.set_font(fuente, 'B', 10)
        pdf.cell(ancho, 7, texto, ln=1)

    def texto(label, clave, alto=18):
        pdf.set_font(fuente, '', 8)
        pdf.multi_cell(ancho, 5, f'{label}: {_valor(datos, clave)}', border=1)
        pdf.ln(alto - 5)

    pdf.set_font(fuente, '', 8)
    pdf.multi_cell(ancho, 5, 'Objetivo: Documentar todos los accidentes ocurridos dentro de la planta de empaque de productos cárnicos curados, asegurando que se lleven a cabo las acciones correctivas necesarias y se mantenga un entorno de trabajo seguro.')
    pdf.ln(5)
    pdf.cell(ancho / 2, 7, f"Responsable: {_valor(datos, 'responsable')}", border=1)
    pdf.cell(ancho / 2, 7, f"Supervisor: {_valor(datos, 'supervisor')}", border=1, ln=1)
    titulo('Datos del Accidente')
    pdf.cell(ancho / 3, 7, f"Fecha: {_valor(datos, 'r28_fecha_accidente')}", border=1)
    pdf.cell(ancho / 3, 7, f"Hora: {_valor(datos, 'r28_hora_accidente')}", border=1)
    pdf.cell(ancho / 3, 7, f"Ubicación: {_valor(datos, 'r28_ubicacion')}", border=1, ln=1)
    titulo('Tipo de Accidente')
    tipos = [valor for clave, valor in datos.items() if clave.startswith('r28_tipo_') and valor]
    pdf.multi_cell(ancho, 6, ', '.join(tipos) or 'No especificado', border=1)
    pdf.add_page()
    titulo('Descripción del Accidente')
    texto('Descripción', 'r28_descripcion', 40)
    titulo('Información del Personal Afectado')
    pdf.multi_cell(ancho, 7, f"Nombre del Empleado: {_valor(datos, 'r28_empleado')}\nDepartamento: {_valor(datos, 'r28_departamento')}\nDescripción de la Lesión: {_valor(datos, 'r28_lesion')}", border=1)
    pdf.ln(8)
    titulo('Acciones Inmediatas Tomadas')
    texto('Acciones inmediatas', 'r28_acciones_inmediatas', 35)
    pdf.multi_cell(ancho, 7, f"Primeros auxilios: {_valor(datos, 'r28_primeros_auxilios')}    Emergencias: {_valor(datos, 'r28_emergencias')}    Número: {_valor(datos, 'r28_numero_emergencias')}", border=1)
    pdf.add_page()
    titulo('Limpieza y Desinfección')
    texto('Acciones de limpieza y desinfección', 'r28_limpieza', 35)
    titulo('Evaluación y Acción Correctiva')
    texto('Evaluación del supervisor', 'r28_evaluacion', 35)
    pdf.cell(ancho, 7, f"¿Se identificaron causas raíz?: {_valor(datos, 'r28_causas_raiz')}", border=1, ln=1)
    texto('Medidas correctivas implementadas', 'r28_medidas_correctivas', 35)
    pdf.ln(5)
    mitad = ancho / 2
    pdf.cell(mitad, 7, 'Firma del Empleado Afectado', border=1)
    pdf.cell(mitad, 7, 'Firma del Supervisor', border=1, ln=1)
    y = pdf.get_y()
    for clave, x in [('r28_firma_empleado', pdf.l_margin), ('r28_firma_supervisor', pdf.l_margin + mitad)]:
        pdf.rect(x, y, mitad, 22)
        _agregar_firma(pdf, datos, clave, x + 2, y + 2, mitad - 4, 18)
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_r50(entry, codigo, datos, ruta_salida):
    """Genera las dos páginas del control de limpieza y verificación R-50."""
    pdf = PDFBase(entry, codigo, orientation='L')
    ancho = pdf.w - 2 * pdf.l_margin
    pdf.set_font('Helvetica', '', 7)
    pdf.cell(ancho / 2, 6, f"Responsable: {_valor(datos, 'responsable')}", border=1)
    pdf.cell(ancho / 2, 6, f"Supervisor: {_valor(datos, 'supervisor')}", border=1, ln=1)
    pdf.cell(ancho, 6, 'El empleado firma cada casilla cuando haya finalizado la tarea.', ln=1)

    for seccion in entry.get('secciones_limpieza', []):
        pdf.set_font('Helvetica', 'B', 8)
        pdf.cell(ancho, 7, f"{seccion['titulo']}    {seccion['descripcion']}    Limpieza y Desinfección", border=1, ln=1)
        encabezados = ['Semana', 'Fecha'] + entry.get('controles_limpieza', []) + ['Firma empleado', 'Vo.Bo. supervisor', 'Observaciones y soluciones']
        anchos = [18, 25, 18, 21, 25, 21, 17, 34, 34, ancho - 213]
        pdf.set_font('Helvetica', 'B', 6)
        for encabezado, ancho_columna in zip(encabezados, anchos):
            pdf.multi_cell(ancho_columna, 8, encabezado, border=1, align='C', max_line_height=3)
            pdf.set_xy(pdf.get_x() + ancho_columna, pdf.get_y() - 8)
        pdf.ln(8)
        if os.path.exists(RUTA_FUENTE_ESTADOS):
            _configurar_fuente_estados(pdf)
        else:
            pdf.set_font('Helvetica', '', 6)
        for semana in range(entry.get('semanas', 0)):
            pdf.cell(18, 18, str(semana + 1), border=1, align='C')
            pdf.cell(25, 18, _valor(datos, f"r50_{seccion['codigo']}_{semana}_fecha"), border=1)
            for control_idx, ancho_columna in enumerate(anchos[2:7]):
                valor = _valor(datos, f"r50_{seccion['codigo']}_{semana}_control_{control_idx}")
                pdf.cell(ancho_columna, 18, '✓' if valor == 'CUMPLE' else 'X', border=1, align='C')
            for clave, ancho_columna in ((f"r50_{seccion['codigo']}_{semana}_firma_empleado", 34), (f"r50_{seccion['codigo']}_{semana}_firma_supervisor", 34)):
                x, y = pdf.get_x(), pdf.get_y()
                pdf.rect(x, y, ancho_columna, 18)
                _agregar_firma(pdf, datos, clave, x + 1, y + 1, ancho_columna - 2, 16)
                pdf.set_xy(x + ancho_columna, y)
            pdf.cell(anchos[9], 18, _valor(datos, f"r50_{seccion['codigo']}_{semana}_observaciones"), border=1)
            pdf.ln(18)
        pdf.ln(5)

    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 10)
    pdf.cell(ancho - 70, 8, 'Aspecto por verificar', border=1, align='C')
    pdf.cell(35, 8, 'Cumple', border=1, align='C')
    pdf.cell(35, 8, 'No cumple', border=1, align='C', ln=1)
    pdf.set_font('Helvetica', '', 7)
    for indice, aspecto in enumerate(entry.get('aspectos_verificacion', [])):
        estado = _valor(datos, f'r50_verificacion_{indice}')
        pdf.cell(ancho - 70, 13, aspecto, border=1)
        pdf.cell(35, 13, 'X' if estado == 'CUMPLE' else '', border=1, align='C')
        pdf.cell(35, 13, 'X' if estado == 'NO CUMPLE' else '', border=1, align='C', ln=1)
    pdf.ln(6)
    pdf.set_font('Helvetica', 'B', 8)
    pdf.multi_cell(ancho, 12, f"Observaciones:\n{_valor(datos, 'r50_observaciones')}", border=1)
    pdf.multi_cell(ancho, 12, f"Acciones correctivas (ejecutadas):\n{_valor(datos, 'r50_acciones_correctivas')}", border=1)
    pdf.cell(ancho / 2, 7, f"Fecha: {_valor(datos, 'r50_fecha_verificacion')}", border=1)
    pdf.cell(ancho / 2, 7, f"Verificado por: {_valor(datos, 'r50_verificado_por')}", border=1, ln=1)
    y = pdf.get_y()
    pdf.cell(ancho, 7, 'Firma de verificación', border=1, ln=1)
    pdf.rect(pdf.l_margin, y + 7, ancho, 22)
    _agregar_firma(pdf, datos, 'r50_firma_verificacion', pdf.l_margin + 2, y + 9, ancho - 4, 18)
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_r53(entry, codigo, datos, ruta_salida):
    """Genera el registro de verificación de equipos de medición R-53."""
    pdf = PDFBase(entry, codigo, orientation='L')
    ancho = pdf.w - 2 * pdf.l_margin
    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho / 2, 7, f"Mes: {_valor(datos, 'r53_mes')}", border=1)
    pdf.cell(ancho / 2, 7, f"Año: {_valor(datos, 'r53_anio')}", border=1, ln=1)
    encabezados = ['Fecha', 'Código del Equipo', 'Tipo de Equipo', 'Ubicación', 'Patrón Utilizado', 'Valor Esperado', 'Valor Medido (1)', 'Desviación (%) o (°C)', 'Cumple Tolerancia (Sí/No)', 'Estado del Equipo', 'Firma del verificador', 'Observaciones']
    anchos = [18, 22, 25, 22, 25, 20, 20, 22, 25, 22, 30, 26]
    pdf.set_font('Helvetica', 'B', 6)
    for encabezado, ancho_columna in zip(encabezados, anchos):
        pdf.multi_cell(ancho_columna, 9, encabezado, border=1, align='C', max_line_height=3)
        pdf.set_xy(pdf.get_x() + ancho_columna, pdf.get_y() - 9)
    pdf.ln(9)
    pdf.set_font('Helvetica', '', 7)
    for fila in range(entry.get('filas', 0)):
        for columna, ancho_columna in enumerate(anchos[:10]):
            pdf.cell(ancho_columna, 22, _valor(datos, f'r53_fila_{fila}_{columna}'), border=1)
        x, y = pdf.get_x(), pdf.get_y()
        pdf.rect(x, y, anchos[10], 22)
        _agregar_firma(pdf, datos, f'r53_firma_{fila}', x + 1, y + 1, anchos[10] - 2, 20)
        pdf.set_xy(x + anchos[10], y)
        pdf.cell(anchos[11], 22, _valor(datos, f'r53_fila_{fila}_11'), border=1)
        pdf.ln(22)
    pdf.ln(5)
    pdf.set_font('Helvetica', '', 7)
    pdf.multi_cell(ancho, 6, 'TERMÓMETROS    ' + '    '.join(f'{codigo} {marca} {modelo} ({color})' for codigo, marca, modelo, color in entry.get('equipos', [])))
    pdf.multi_cell(ancho, 6, 'Rangos de aceptación: Termómetro T ≤ ±1 °C    SI CUMPLE    NO CUMPLE')
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_r74(entry, codigo, datos, ruta_salida):
    """Genera el registro de lavado de manos R-74 en una página."""
    pdf = PDFBase(entry, codigo, orientation='P')
    ancho = pdf.w - 2 * pdf.l_margin
    colaboradores = entry.get('colaboradores', [])
    horarios = entry.get('horarios', [])
    altura_fila = 5
    altura_bloque = len(horarios) * altura_fila
    ancho_colaborador = (ancho - 15 - 24 - 23 - 22 - 22) / max(len(colaboradores), 1)
    anchos = [15, 24] + [ancho_colaborador] * len(colaboradores) + [23, 22, 22]

    pdf.set_font('Helvetica', '', 7)
    pdf.cell(ancho / 2, 7, f"Mes: {_valor(datos, 'r74_mes')}", border=1)
    pdf.cell(ancho / 2, 7, f"Año: {_valor(datos, 'r74_anio')}", border=1, ln=1)
    pdf.cell(ancho / 2, 7, f"Nombre Responsable: {_valor(datos, 'r74_responsable')}", border=1)
    pdf.cell(ancho / 2, 7, f"Nombre Verificador: {_valor(datos, 'r74_verificador')}", border=1, ln=1)
    pdf.ln(4)
    encabezados = ['Fecha', 'Horario'] + colaboradores + ['Observaciones', 'Firma responsable', 'Firma verificación']
    altura_encabezado = 10
    y_encabezado = pdf.get_y()
    pdf.set_font('Helvetica', 'B', 4.5)
    for encabezado, ancho_columna in zip(encabezados, anchos):
        x = pdf.get_x()
        pdf.rect(x, y_encabezado, ancho_columna, altura_encabezado)
        pdf.set_xy(x + 0.5, y_encabezado + 0.5)
        pdf.multi_cell(ancho_columna - 1, 2.5, encabezado, align='C')
        pdf.set_xy(x + ancho_columna, y_encabezado)
    pdf.set_y(y_encabezado + altura_encabezado)
    pdf.set_font('Helvetica', '', 5)
    for bloque in range(entry.get('bloques', 0)):
        for fila, horario in enumerate(horarios):
            if fila == 0:
                x_fecha, y_fecha = pdf.get_x(), pdf.get_y()
                pdf.rect(x_fecha, y_fecha, anchos[0], altura_bloque)
                pdf.text(x_fecha + 1, y_fecha + 5, _valor(datos, f'r74_bloque_{bloque}_fecha'))
                pdf.set_x(x_fecha + anchos[0])
            else:
                pdf.set_x(pdf.get_x() + anchos[0])
            pdf.cell(anchos[1], altura_fila, horario, border=1, align='C')
            for colaborador_idx in range(len(colaboradores)):
                valor = _valor(datos, f'r74_{bloque}_{fila}_colaborador_{colaborador_idx}')
                x_estado, y_estado = pdf.get_x(), pdf.get_y()
                ancho_estado = anchos[2 + colaborador_idx]
                pdf.cell(ancho_estado, altura_fila, '' if valor == 'CUMPLE' else 'X', border=1, align='C')
                if valor == 'CUMPLE':
                    pdf.set_line_width(0.35)
                    pdf.line(x_estado + 4.5, y_estado + 2.5, x_estado + 6, y_estado + 3.8)
                    pdf.line(x_estado + 6, y_estado + 3.8, x_estado + 9.5, y_estado + 1.2)
                    pdf.set_line_width(0.2)
            if fila == 0:
                pdf.cell(anchos[-3], altura_bloque, _valor(datos, f'r74_bloque_{bloque}_observaciones'), border=1)
                for clave, ancho_columna in ((f'r74_firma_responsable_{bloque}', anchos[-2]), (f'r74_firma_verificacion_{bloque}', anchos[-1])):
                    x, y = pdf.get_x(), pdf.get_y()
                    pdf.rect(x, y, ancho_columna, altura_bloque)
                    ancho_firma = ancho_columna - 2
                    alto_firma = ancho_firma * 70 / 130
                    y_firma = y + (altura_bloque - alto_firma) / 2
                    _agregar_firma(pdf, datos, clave, x + 1, y_firma, ancho_firma, alto_firma)
                    pdf.set_xy(x + ancho_columna, y)
            else:
                pdf.set_x(pdf.get_x() + sum(anchos[-3:]))
            pdf.ln(altura_fila)
        pdf.set_draw_color(0, 0, 0)
        pdf.set_line_width(0.7)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + ancho, pdf.get_y())
        pdf.set_line_width(0.2)
    pdf.ln(4)
    pdf.multi_cell(ancho, 6, 'Marque según corresponda: C = Cumple    X = No Cumple    N/A = No Aplica')
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_diario(entry, codigo, datos, ruta_salida):
    """Genera el PDF de un formulario diario con iconos opcionales en el encabezado."""
    if codigo == 'R-74':
        return generar_pdf_r74(entry, codigo, datos, ruta_salida)
    if codigo == 'R-53':
        return generar_pdf_r53(entry, codigo, datos, ruta_salida)
    if codigo == 'R-50':
        return generar_pdf_r50(entry, codigo, datos, ruta_salida)
    if codigo == 'R-28':
        return generar_pdf_r28(entry, codigo, datos, ruta_salida)
    if codigo == 'R-21':
        return generar_pdf_r21(entry, codigo, datos, ruta_salida)
    if codigo == 'R-39':
        return generar_pdf_r39(entry, codigo, datos, ruta_salida)
    if codigo == 'R-07':
        return generar_pdf_r07(entry, codigo, datos, ruta_salida)
    if codigo == 'R-71':
        return generar_pdf_r71(entry, codigo, datos, ruta_salida)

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
    valores = [
        _valor(datos, 'r01_0_fecha'),
        _valor(datos, 'r01_0_punto_monitoreo'),
        _valor(datos, 'r01_0_resultado', 'X'),
    ]
    for valor, ancho in zip(valores, anchos[:3]):
        pdf.cell(ancho, 14, valor, border=1, align='C')
    for firma, ancho in zip(('responsable', 'supervisor'), anchos[3:5]):
        x, y = pdf.get_x(), pdf.get_y()
        pdf.rect(x, y, ancho, 14)
        _agregar_firma(pdf, datos, f'r01_0_firma_{firma}', x + 1, y + 1, ancho - 2, 12)
        pdf.set_xy(x + ancho, y)
    pdf.cell(anchos[5], 14, _valor(datos, 'r01_0_observaciones'), border=1)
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
        ('Resultado ingreso previo (PPM)', 'resultado_ingreso_previo'),
        ('Resultado atomizador (PPM)', 'resultado_atomizador'),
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

    if codigo == 'R-61':
        fotos = (
            ('Fotografía resultado ingreso previo', 'foto_ingreso_previo'),
            ('Fotografía resultado atomizador', 'foto_atomizador'),
        )
        ancho_foto = (ancho_pagina - 5) / 2
        alto_foto = 30
        y_fotos = pdf.get_y()

        for indice, (etiqueta, clave) in enumerate(fotos):
            x_foto = pdf.l_margin + indice * (ancho_foto + 5)
            pdf.set_xy(x_foto, y_fotos)
            pdf.set_font('Helvetica', 'B', 7)
            pdf.cell(ancho_foto, 5, etiqueta, border=1, align='C')
            ruta_foto = _valor(datos, clave)
            ruta_absoluta = os.path.join(CARPETA_STATIC, ruta_foto) if ruta_foto else None

            if ruta_absoluta and os.path.isfile(ruta_absoluta):
                try:
                    with Image.open(ruta_absoluta) as imagen:
                        imagen_ancho, imagen_alto = imagen.size
                    escala = min((ancho_foto - 2) / imagen_ancho, (alto_foto - 2) / imagen_alto)
                    imagen_pdf_ancho = imagen_ancho * escala
                    imagen_pdf_alto = imagen_alto * escala
                    pdf.rect(x_foto, y_fotos + 5, ancho_foto, alto_foto)
                    pdf.image(
                        ruta_absoluta,
                        x=x_foto + (ancho_foto - imagen_pdf_ancho) / 2,
                        y=y_fotos + 5 + (alto_foto - imagen_pdf_alto) / 2,
                        w=imagen_pdf_ancho,
                        h=imagen_pdf_alto,
                    )
                except (OSError, RuntimeError, ValueError):
                    pdf.rect(x_foto, y_fotos + 5, ancho_foto, alto_foto)
                    pdf.set_xy(x_foto, y_fotos + 17)
                    pdf.set_font('Helvetica', '', 7)
                    pdf.cell(ancho_foto, 6, 'Fotografía no disponible', align='C')
            else:
                pdf.rect(x_foto, y_fotos + 5, ancho_foto, alto_foto)
                pdf.set_xy(x_foto, y_fotos + 17)
                pdf.set_font('Helvetica', '', 7)
                pdf.cell(ancho_foto, 6, 'Sin fotografía', align='C')

            pdf.set_y(y_fotos + alto_foto + 9)

    pdf.set_font('Helvetica', '', 8)
    pdf.cell(ancho_pagina / 2, 6, _etiqueta_firma(datos, 'Firma de responsable', 'responsable'))
    pdf.cell(ancho_pagina / 2, 6, _etiqueta_firma(datos, 'Firma supervisor', 'supervisor'), ln=1)
    y_firmas = pdf.get_y()
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas)
    _agregar_firma(pdf, datos, 'firma_supervisor', pdf.l_margin + ancho_pagina / 2, y_firmas)
    pdf.ln(18)
    _agregar_notas_formato(pdf, entry, ancho_pagina)
    pdf.output(ruta_salida)
    return ruta_salida


def generar_pdf_tabla(entry, codigo, datos, ruta_salida):
    """Genera el PDF de una tabla de productos y temperaturas."""
    pdf = PDFBase(entry, codigo, orientation='L')
    ancho_pagina = pdf.w - 2 * pdf.l_margin

    pdf.set_font('Helvetica', '', 8)
    ancho_info = ancho_pagina / 3
    pdf.cell(ancho_info, 6, f"Area: {_valor(datos, 'area')}")
    pdf.cell(ancho_info, 6, f"Responsable: {_valor(datos, 'responsable')}")
    pdf.cell(ancho_info, 6, f"Supervisor: {_valor(datos, 'supervisor')}", ln=1)
    pdf.cell(ancho_pagina, 6, f"Fecha: {_valor(datos, 'fecha')}", ln=1)
    pdf.ln(3)

    anchos = [10, 100, 57, 55, ancho_pagina - 222]
    encabezados = ['#', 'Producto', 'Lote', 'T1 (C)', 'T2 (C)']
    pdf.set_font('Helvetica', 'B', 7)
    for encabezado, ancho in zip(encabezados, anchos):
        pdf.cell(ancho, 10, encabezado, border=1, align='C')
    pdf.ln(10)

    pdf.set_font('Helvetica', '', 7)
    for indice in range(5):
        valores = (
            str(indice + 1),
            _valor(datos, f'producto_{indice}'),
            _valor(datos, f'lote_{indice}'),
            _valor(datos, f't1_{indice}'),
            _valor(datos, f't2_{indice}'),
        )
        for valor, ancho in zip(valores, anchos):
            pdf.cell(ancho, 12, valor, border=1, align='C')
        pdf.ln(12)

    pdf.ln(8)
    mitad_pagina = ancho_pagina / 2
    y_firmas = pdf.get_y()
    pdf.set_font('Helvetica', '', 8)
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, 'Firma de responsable', 'responsable'))
    pdf.cell(mitad_pagina, 6, _etiqueta_firma(datos, 'Firma supervisor', 'supervisor'), ln=1)
    _agregar_firma(pdf, datos, 'firma_responsable', pdf.l_margin, y_firmas + 6)
    _agregar_firma(pdf, datos, 'firma_supervisor', pdf.l_margin + mitad_pagina, y_firmas + 6)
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
    elif tipo == 'tabla':
        generar_pdf_tabla(entry, codigo, datos, ruta_absoluta)
    else:
        raise NotImplementedError(f"Generador de PDF para tipo '{tipo}' aún no implementado")

    # Ruta relativa para servir el archivo vía Flask (static/pdfs/archivo.pdf)
    return f"pdfs/{nombre_archivo}"