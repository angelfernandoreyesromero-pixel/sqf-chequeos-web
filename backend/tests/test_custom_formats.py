import io
import json
import os
import unittest

import pymupdf as fitz

from app import app, db
from custom_formats import fill_pdf, inspect_pdf, render_page, validate_fields
from models import FormatoPersonalizado, Formulario, Usuario


def create_pdf():
    document = fitz.open()
    page = document.new_page()
    page.insert_text((50, 50), 'Formato SQF original')
    content = document.tobytes()
    document.close()
    return content


class CustomFormatHelperTests(unittest.TestCase):
    def test_interactive_pdf_fields_are_detected_and_filled_in_place(self):
        document = fitz.open()
        page = document.new_page()
        widget = fitz.Widget()
        widget.field_name = 'reviewer'
        widget.field_label = 'Reviewer'
        widget.field_type = fitz.PDF_WIDGET_TYPE_TEXT
        widget.rect = fitz.Rect(50, 80, 250, 110)
        page.add_widget(widget)
        original = document.tobytes()
        document.close()

        pages, detected = inspect_pdf(original)
        fields = validate_fields(detected, pages)
        result = fill_pdf(original, fields, {'campo_1': 'Genesis Lopez'})
        filled = fitz.open(stream=result, filetype='pdf')
        try:
            result_widget = next(filled[0].widgets())
            self.assertEqual(result_widget.field_value, 'Genesis Lopez')
            self.assertEqual(result_widget.rect, fitz.Rect(50, 80, 250, 110))
        finally:
            filled.close()

    def test_scanned_pdf_can_be_mapped_and_filled_without_losing_original(self):
        original = create_pdf()
        pages, detected = inspect_pdf(original)
        self.assertEqual(pages, 1)
        self.assertEqual(detected, [])

        fields = validate_fields([
            {
                'id': 'responsable',
                'label': 'Responsable',
                'type': 'select',
                'role': 'responsable',
                'options': ['Domingo Vazquez'],
                'required': True,
                'page': 0,
                'x': 0.1,
                'y': 0.2,
                'width': 0.6,
                'height': 0.06,
            },
        ], pages)
        result = fill_pdf(original, fields, {'responsable': 'Domingo Vazquez'})
        filled = fitz.open(stream=result, filetype='pdf')
        try:
            text = filled[0].get_text()
            self.assertIn('Formato SQF original', text)
            self.assertIn('Domingo Vazquez', text)
        finally:
            filled.close()

        self.assertTrue(render_page(original, 0).startswith(b'\x89PNG'))

    def test_field_coordinates_must_stay_inside_source_page(self):
        with self.assertRaisesRegex(ValueError, 'completamente dentro'):
            validate_fields([{
                'id': 'fuera',
                'label': 'Fuera del PDF',
                'type': 'text',
                'page': 0,
                'x': 0.9,
                'y': 0.1,
                'width': 0.2,
                'height': 0.1,
            }], 1)


class CustomFormatWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',
            SESSION_COOKIE_SECURE=False,
        )

    def setUp(self):
        self.context = app.app_context()
        self.context.push()
        db.create_all()
        self.client = app.test_client()
        admin = Usuario(
            username='admin_test',
            email='admin@test.invalid',
            nombre_completo='Admin SQF',
            rol='admin',
            modulo='PRODUCCION',
            activo=True,
        )
        admin.set_password('test-password')
        db.session.add(admin)
        db.session.commit()
        self.admin = admin

    def tearDown(self):
        for registro in Formulario.query.filter_by(tipo='personalizado').all():
            if registro.pdf_url:
                path = f'{app.root_path}/static/{registro.pdf_url}'
                if os.path.isfile(path):
                    os.remove(path)
        db.session.remove()
        db.drop_all()
        self.context.pop()

    def login(self, username, password='test-password'):
        return self.client.post('/login', data={'username': username, 'password': password})

    def test_admin_publishes_form_and_authorized_user_saves_original_pdf(self):
        self.login('admin_test')
        response = self.client.post(
            '/formatos',
            data={
                'titulo': 'Chequeo de prueba',
                'archivo_pdf': (io.BytesIO(create_pdf()), 'chequeo.pdf'),
            },
            content_type='multipart/form-data',
        )
        self.assertEqual(response.status_code, 302)
        formato = FormatoPersonalizado.query.one()
        self.assertEqual(formato.codigo, 'R-100')
        self.assertIsNone(formato.modulo)
        format_list = self.client.get('/formatos')
        self.assertEqual(format_list.status_code, 200)
        self.assertIn(b'Continuar revisi', format_list.data)
        review_page = self.client.get(f'/formatos/{formato.id}')
        self.assertEqual(review_page.status_code, 200)
        self.assertIn(b'Asistente guiado', review_page.data)
        preview = self.client.get(f'/formatos/{formato.id}/preview/0')
        self.assertEqual(preview.mimetype, 'image/png')

        fields = [
            {
                'id': 'responsable', 'label': 'Responsable', 'type': 'select',
                'role': 'responsable', 'page': 0, 'x': 0.1, 'y': 0.2,
                'width': 0.6, 'height': 0.06,
            },
            {
                'id': 'supervisor', 'label': 'Supervisor', 'type': 'select',
                'role': 'supervisor', 'page': 0, 'x': 0.1, 'y': 0.3,
                'width': 0.6, 'height': 0.06,
            },
        ]
        response = self.client.post(
            f'/formatos/{formato.id}',
            data={
                'titulo': formato.titulo,
                'modulo': 'CALIDAD',
                'campos_json': json.dumps(fields),
                'responsables': ['Domingo Vazquez'],
                'supervisores': ['Genesis Lopez'],
                'publicar': '1',
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Confirma que revisaste', response.data)
        db.session.refresh(formato)
        self.assertFalse(formato.activo)

        response = self.client.post(
            f'/formatos/{formato.id}',
            data={
                'titulo': formato.titulo,
                'modulo': 'CALIDAD',
                'campos_json': json.dumps(fields),
                'responsables': ['Domingo Vazquez'],
                'supervisores': ['Genesis Lopez'],
                'confirmar_formato': '1',
                'publicar': '1',
            },
        )
        self.assertEqual(response.status_code, 302)
        db.session.refresh(formato)
        self.assertTrue(formato.activo)
        self.assertEqual(formato.modulo, 'CALIDAD')

        user = Usuario(
            username='user_test',
            email='user@test.invalid',
            nombre_completo='Usuario de prueba',
            rol='operario',
            modulo='CALIDAD',
            formularios_permitidos='R-100',
            activo=True,
        )
        user.set_password('test-password')
        db.session.add(user)
        unauthorized = Usuario(
            username='other_test',
            email='other@test.invalid',
            nombre_completo='Sin permiso',
            rol='operario',
            modulo='CALIDAD',
            formularios_permitidos='R-999',
            activo=True,
        )
        unauthorized.set_password('test-password')
        db.session.add(unauthorized)
        db.session.commit()
        self.client.get('/logout')
        self.login('other_test')
        self.assertEqual(self.client.get('/formato/R-100').status_code, 403)
        self.client.get('/logout')
        self.login('user_test')

        listing = self.client.get('/modulo/calidad')
        self.assertEqual(listing.status_code, 200)
        self.assertIn(b'R-100', listing.data)
        form_page = self.client.get('/formato/R-100')
        self.assertEqual(form_page.status_code, 200)
        self.assertIn(b'Domingo Vazquez', form_page.data)

        response = self.client.post('/formato/R-100', data={
            'responsable': 'Domingo Vazquez',
            'supervisor': 'Genesis Lopez',
        })
        self.assertEqual(response.status_code, 302)
        registro = Formulario.query.one()
        self.assertEqual(registro.tipo, 'personalizado')
        download = self.client.get(f'/descargar/{registro.id}')
        self.assertEqual(download.status_code, 200)
        completed = fitz.open(stream=download.data, filetype='pdf')
        try:
            generated_text = completed[0].get_text()
            self.assertIn('Formato SQF original', generated_text)
            self.assertIn('Domingo Vazquez', generated_text)
            self.assertIn('Genesis Lopez', generated_text)
        finally:
            completed.close()
            download.close()

    def test_non_admin_cannot_upload_a_format(self):
        user = Usuario(
            username='user_test',
            email='user@test.invalid',
            nombre_completo='Usuario de prueba',
            rol='operario',
            modulo='PRODUCCION',
            activo=True,
        )
        user.set_password('test-password')
        db.session.add(user)
        db.session.commit()
        self.login('user_test')
        response = self.client.get('/formatos')
        self.assertEqual(response.status_code, 403)

    def test_empty_local_database_can_create_only_one_initial_admin(self):
        db.session.delete(self.admin)
        db.session.commit()

        login_page = self.client.get('/login')
        self.assertIn(b'Configurar la primera cuenta administradora', login_page.data)
        setup_page = self.client.get('/configurar-administrador')
        self.assertEqual(setup_page.status_code, 200)
        token = setup_page.data.decode().split('name="token" value="', 1)[1].split('"', 1)[0]

        response = self.client.post('/configurar-administrador', data={
            'token': token,
            'nombre_completo': 'Administradora SQF',
            'username': 'admin_inicial',
            'email': 'admin_inicial@test.invalid',
            'password': 'una-clave-local-segura-123',
            'password_confirmacion': 'una-clave-local-segura-123',
        })
        self.assertEqual(response.status_code, 302)
        administrador = Usuario.query.filter_by(username='admin_inicial').one()
        self.assertEqual(administrador.rol, 'admin')
        self.assertTrue(administrador.activo)
        self.assertEqual(self.client.get('/home').status_code, 200)
        self.assertEqual(self.client.get('/configurar-administrador').status_code, 404)

        self.client.get('/logout')
        self.assertEqual(
            self.client.post('/login', data={
                'username': 'admin_inicial',
                'password': 'una-clave-local-segura-123',
            }).status_code,
            302,
        )

    def test_first_request_initializes_a_database_without_tables(self):
        db.session.delete(self.admin)
        db.session.commit()
        db.drop_all()
        app.config['DATABASE_INITIALIZED'] = False
        self.client = app.test_client()

        response = self.client.get('/login')

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Configurar la primera cuenta administradora', response.data)
        self.assertEqual(Usuario.query.count(), 0)


if __name__ == '__main__':
    unittest.main()
