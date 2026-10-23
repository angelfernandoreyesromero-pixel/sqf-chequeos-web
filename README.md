# AZ Chequeos - Aplicación Web de Gestión

Aplicación web para gestión centralizada de chequeos SQF (Sistema de Calidad Farmacéutica). Genera PDFs con formularios dinámicos, captura de firmas digitales y auditoría completa.

## 🎯 Características

- ✅ 5 tipos de formularios dinámicos (Grid, Medición, Tabla, Personal, Secciones)
- ✅ Generación automática de PDFs con logos y firmas
- ✅ Captura de firmas digitales en tiempo real
- ✅ Autenticación y control de acceso por usuarios
- ✅ Historial completo de formularios guardados
- ✅ Acceso remoto desde cualquier navegador
- ✅ Base de datos centralizada
- ✅ Auditoría de cambios (quién, qué, cuándo)
- ✅ Carga y configuración de formatos PDF personalizados como nuevos registros R

## 📋 Tipos de Formularios

1. **Grid** - Checklist de ítems con palomitas (limpieza, inspección)
2. **Medición** - Registros numéricos (temperaturas, concentraciones)
3. **Tabla** - Productos con múltiples filas de datos
4. **Personal** - BPM por persona (aspectos de higiene)
5. **Secciones** - Inspección preoperativa (checklist largo agrupado)
6. **Formatos R personalizados** - Un administrador puede cargar un PDF original, revisar los campos detectados o ubicarlos manualmente, asignar módulo y personal, y publicar el chequeo después de confirmar su configuración.

Los formatos personalizados conservan el PDF original. La app puede completar los campos interactivos existentes y agregar las respuestas configuradas sobre el PDF. La carga está limitada a PDF de hasta 15 MB y 30 páginas. El asistente de configuración ofrece sugerencias locales; no envía los documentos a servicios externos.

## 🛠️ Tecnologías

- **Backend:** Flask + Python
- **Frontend:** HTML5 + CSS3 + JavaScript vanilla
- **Base de Datos:** PostgreSQL / MySQL
- **PDFs:** FPDF2
- **Firmas:** HTML5 Canvas

## 📁 Estructura del Proyecto

```
sqf-chequeos-web/
├── backend/
│   ├── app.py                 # Aplicación principal Flask
│   ├── config.py              # Configuración
│   ├── models.py              # Modelos de BD
│   ├── auth.py                # Autenticación
│   ├── pdf_generator.py       # Generador de PDFs
│   ├── catalogs.py            # Catálogos de formularios
│   ├── requirements.txt       # Dependencias Python
│   └── routes/
│       ├── formularios.py     # Rutas de formularios
│       └── auth.py            # Rutas de autenticación
├── frontend/
│   ├── templates/
│   │   ├── base.html          # Template base
│   │   ├── login.html         # Login
│   │   ├── home.html          # Página principal
│   │   ├── formularios/
│   │   │   ├── grid.html
│   │   │   ├── medicion.html
│   │   │   ├── tabla.html
│   │   │   ├── personal.html
│   │   │   └── secciones.html
│   │   └── historial.html     # Historial de formularios
│   └── static/
│       ├── css/
│       │   └── estilos.css
│       ├── js/
│       │   ├── firma.js       # Canvas para firmas
│       │   ├── formularios.js # Lógica de formularios
│       │   └── utils.js       # Utilidades
│       └── img/
│           └── logo.png
├── database/
│   └── schema.sql             # Esquema de BD
├── .gitignore
└── README.md
```

## 🚀 Instalación y Ejecución

### Requisitos
- Python 3.8+
- PostgreSQL o MySQL
- pip

### Paso 1: Clonar el repositorio
```bash
git clone https://github.com/angelfernandoreyesromero-pixel/sqf-chequeos-web.git
cd sqf-chequeos-web
```

### Paso 2: Crear entorno virtual
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### Paso 3: Instalar dependencias
```bash
pip install -r backend/requirements.txt
```

### Paso 4: Configurar base de datos
```bash
# Crear base de datos en PostgreSQL/MySQL
# Ejecutar esquema
psql -U usuario -d sqf_chequeos -f database/schema.sql
```

### Paso 5: Ejecutar la aplicación
```bash
cd backend
python app.py
```

La aplicación estará disponible en: **http://localhost:5000**

## ☁️ Prueba de despliegue en Render

El archivo `render.yaml` configura una prueba con el servicio web gratuito y una base PostgreSQL gratuita:

1. Sube el proyecto a un repositorio de GitHub.
2. En Render, crea o sincroniza el **Blueprint** de ese repositorio. Render leerá `render.yaml` y propondrá un servicio web y una base PostgreSQL gratuitos; revisa los recursos antes de confirmar.
3. Cuando termine el despliegue, consulta los registros y las variables generadas en el panel del servicio. El usuario inicial administrador es `admin`; su contraseña está en `BOOTSTRAP_ADMIN_PASSWORD`.
4. Abre la URL que Render asignó al servicio e inicia sesión. Usa únicamente datos de prueba.

Si el Web Service se creó manualmente en vez de crear un Blueprint, crea también una base PostgreSQL gratuita en Render y configura `DATABASE_URL` con su URL interna. Agrega las variables `BOOTSTRAP_ADMIN_PASSWORD`, `BOOTSTRAP_SUPERVISOR_PASSWORD` y `BOOTSTRAP_OPERARIO_PASSWORD`, cada una con una contraseña de prueba distinta. La variable `SECRET_KEY` también debe tener un valor secreto propio. El servicio rechazará SQLite en producción para evitar que el historial vuelva a guardarse en almacenamiento temporal.

La base PostgreSQL gratuita conserva el historial ante reinicios y despliegues, pero Render la elimina al vencer su período gratuito (actualmente 30 días). Antes de que venza, exporta los datos o migra a un plan persistente. El servicio web puede suspenderse cuando no se usa y su disco local no es persistente: los PDFs y las fotos pueden perderse aunque el historial siga guardado. Esta configuración sirve solo para pruebas; no la uses con datos reales.

## 📝 Uso

1. **Login:** Accede con tus credenciales
2. **Selecciona módulo:** PRODUCCIÓN, RUTA o LIMPIEZA
3. **Elige formato:** Grid, Medición, Tabla, Personal o Secciones
4. **Completa formulario:** Llena los campos requeridos
5. **Captura firmas:** Dibuja firmas digitales
6. **Guarda:** Se genera PDF automáticamente
7. **Descarga:** PDFs disponibles en historial

## 🔒 Seguridad

- Autenticación con contraseña hasheada
- Control de acceso por rol (Admin, Supervisor, Operario)
- Auditoría de todas las acciones
- Sesiones seguras
- HTTPS recomendado en producción

## 📞 Soporte

Para reportar bugs o sugerencias, crea un issue en el repositorio.

## 📄 Licencia

Privado - Solo para uso de la empresa.

---

**Desarrollado para:** Comercializadora AZ  
**Versión:** 1.0.0  
**Última actualización:** 2026-09-14
