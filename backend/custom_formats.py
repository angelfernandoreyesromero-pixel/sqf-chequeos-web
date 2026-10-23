"""PDF field detection, previews, and filling for administrator-defined forms."""

import io
import json
import math

import pymupdf as fitz


MAX_PAGES = 30
MAX_FIELDS = 150
MAX_FIELD_VALUE_LENGTH = 2000
FIELD_TYPES = {'text', 'number', 'date', 'checkbox', 'textarea', 'select'}
FIELD_ROLES = {'responsable', 'supervisor'}


def inspect_pdf(content):
    """Validate a PDF and return its page count and interactive form fields."""
    try:
        document = fitz.open(stream=content, filetype='pdf')
    except (fitz.FileDataError, ValueError) as error:
        raise ValueError('El archivo no es un PDF válido o está dañado.') from error

    try:
        if document.needs_pass:
            raise ValueError('El PDF está protegido con contraseña; carga una copia sin protección.')
        if not 1 <= document.page_count <= MAX_PAGES:
            raise ValueError(f'El PDF debe tener entre 1 y {MAX_PAGES} páginas.')

        fields = []
        index = 0
        seen_names = set()
        for page_index, page in enumerate(document):
            for widget in page.widgets() or ():
                name = widget.field_name or f'campo_{index + 1}'
                if name in seen_names:
                    continue
                if widget.field_type == fitz.PDF_WIDGET_TYPE_RADIOBUTTON:
                    raise ValueError(
                        'Los grupos de botones de opción interactivos aún no son compatibles. '
                        'Carga una copia con campos de texto/casillas o convierte ese grupo antes de subirla.'
                    )
                seen_names.add(name)
                index += 1
                if index > MAX_FIELDS:
                    raise ValueError(f'El PDF supera el máximo de {MAX_FIELDS} campos.')
                rect = widget.rect
                field_type = {
                    fitz.PDF_WIDGET_TYPE_CHECKBOX: 'checkbox',
                    fitz.PDF_WIDGET_TYPE_COMBOBOX: 'text',
                    fitz.PDF_WIDGET_TYPE_LISTBOX: 'text',
                }.get(widget.field_type, 'text')
                fields.append({
                    'id': f'campo_{index}',
                    'label': widget.field_label or name,
                    'type': field_type,
                    'required': False,
                    'page': page_index,
                    'x': rect.x0 / page.rect.width,
                    'y': rect.y0 / page.rect.height,
                    'width': rect.width / page.rect.width,
                    'height': rect.height / page.rect.height,
                    'acro_name': name,
                    'role': None,
                    'options': [],
                })
        return document.page_count, fields
    finally:
        document.close()


def render_page(content, page_index):
    """Render one source PDF page to a bounded PNG preview."""
    document = fitz.open(stream=content, filetype='pdf')
    try:
        if page_index < 0 or page_index >= document.page_count:
            raise ValueError('La página solicitada no existe.')
        page = document[page_index]
        scale = min(1200 / page.rect.width, 1600 / page.rect.height, 2)
        return page.get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=False).tobytes('png')
    finally:
        document.close()


def validate_fields(fields, page_count, allow_incomplete=False):
    """Validate and normalize admin-reviewed field definitions."""
    if not isinstance(fields, list):
        raise ValueError('La configuración de campos no es válida.')
    if not fields and allow_incomplete:
        return []
    if not 1 <= len(fields) <= MAX_FIELDS:
        raise ValueError(f'Configura entre 1 y {MAX_FIELDS} campos para publicar el formato.')

    normalized = []
    identifiers = set()
    for index, field in enumerate(fields, start=1):
        if not isinstance(field, dict):
            raise ValueError('La configuración de campos no es válida.')
        identifier = str(field.get('id', '')).strip()
        label = str(field.get('label', '')).strip()
        field_type = field.get('type')
        if not identifier or len(identifier) > 50 or identifier in identifiers:
            raise ValueError('Cada campo debe tener un identificador único y válido.')
        if not label or len(label) > 120:
            raise ValueError('Cada campo debe tener una etiqueta de 1 a 120 caracteres.')
        if not isinstance(field_type, str) or field_type not in FIELD_TYPES:
            raise ValueError(f'El tipo de campo {index} no es válido.')
        role = field.get('role')
        if role not in (None, '') and (not isinstance(role, str) or role not in FIELD_ROLES):
            raise ValueError(f'El rol del campo {label} no es válido.')
        options = field.get('options') or []
        if not isinstance(options, list) or any(not isinstance(option, str) for option in options):
            raise ValueError(f'Las opciones del campo {label} no son válidas.')
        options = list(dict.fromkeys(option.strip() for option in options if option.strip()))
        if field_type == 'select' and not options and not allow_incomplete:
            raise ValueError(f'El campo de lista {label} debe tener opciones.')
        if role and (field_type != 'select' or (not options and not allow_incomplete)):
            raise ValueError(f'El campo {label} debe ser una lista con opciones para {role}.')
        required = field.get('required', False)
        if not isinstance(required, bool):
            raise ValueError(f'La opción obligatoria del campo {label} no es válida.')
        acro_name = field.get('acro_name')
        if acro_name and (not isinstance(acro_name, str) or len(acro_name) > 255):
            raise ValueError(f'El nombre de campo PDF para {label} no es válido.')
        try:
            page = int(field['page'])
            x, y, width, height = (float(field[key]) for key in ('x', 'y', 'width', 'height'))
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f'La posición del campo {label} no es válida.') from error

        if not 0 <= page < page_count:
            raise ValueError(f'La página del campo {label} no existe.')
        if not all(math.isfinite(value) for value in (x, y, width, height)):
            raise ValueError(f'La posición del campo {label} no es válida.')
        if width <= 0 or height <= 0 or x < 0 or y < 0 or x + width > 1 or y + height > 1:
            raise ValueError(f'El campo {label} debe estar completamente dentro de su página.')

        normalized.append({
            'id': identifier,
            'label': label,
            'type': field_type,
            'required': required,
            'page': page,
            'x': x,
            'y': y,
            'width': width,
            'height': height,
            'acro_name': acro_name or None,
            'role': role or None,
            'options': options,
        })
        identifiers.add(identifier)
    return normalized


def fill_pdf(content, fields, values):
    """Fill PDF widgets or overlay mapped values without replacing the source layout."""
    document = fitz.open(stream=content, filetype='pdf')
    try:
        acro_fields = {
            field['acro_name']: field
            for field in fields if field.get('acro_name')
        }
        found_widgets = set()
        for page in document:
            for widget in page.widgets() or ():
                field = acro_fields.get(widget.field_name)
                if field is None:
                    continue
                value = values.get(field['id'], '')
                if widget.field_type in (fitz.PDF_WIDGET_TYPE_CHECKBOX, fitz.PDF_WIDGET_TYPE_RADIOBUTTON):
                    states = widget.button_states().get('normal', [])
                    on_state = next((state for state in states if state != 'Off'), 'Yes')
                    widget.field_value = on_state if value else 'Off'
                else:
                    widget.field_value = str(value)[:MAX_FIELD_VALUE_LENGTH]
                widget.update()
                found_widgets.add(widget.field_name)

        missing_widgets = set(acro_fields) - found_widgets
        if missing_widgets:
            raise ValueError('No se encontraron algunos campos interactivos del PDF original.')

        for field in fields:
            if field.get('acro_name'):
                continue
            value = values.get(field['id'], '')
            if not value:
                continue
            page = document[field['page']]
            rect = page.rect
            box = fitz.Rect(
                rect.x0 + field['x'] * rect.width,
                rect.y0 + field['y'] * rect.height,
                rect.x0 + (field['x'] + field['width']) * rect.width,
                rect.y0 + (field['y'] + field['height']) * rect.height,
            )
            if field['type'] == 'checkbox':
                if value:
                    page.draw_line(box.tl, box.br, color=(0, 0, 0), width=1)
                    page.draw_line(box.tr, box.bl, color=(0, 0, 0), width=1)
                continue

            font_size = max(5, min(11, box.height * 0.72))
            remaining = -1
            while font_size >= 5 and remaining < 0:
                remaining = page.insert_textbox(
                    box,
                    str(value)[:MAX_FIELD_VALUE_LENGTH],
                    fontsize=font_size,
                    fontname='helv',
                    color=(0, 0, 0),
                )
                font_size -= 1
            if remaining < 0:
                raise ValueError(f'El contenido del campo “{field["label"]}” no cabe en el área asignada.')

        output = io.BytesIO()
        document.save(output, garbage=4, deflate=True)
        return output.getvalue()
    finally:
        document.close()


def serialize_fields(fields):
    return json.dumps(fields, ensure_ascii=False)
