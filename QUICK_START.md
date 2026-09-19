# SQF Chequeos Web - Guía de Inicio Rápido

## 🚀 Inicio Rápido (5 minutos)

### Requisitos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Git

### Paso 1: Clonar el repositorio
```bash
git clone https://github.com/angelfernandoreyesromero-pixel/sqf-chequeos-web.git
cd sqf-chequeos-web
```

### Paso 2: Crear entorno virtual
```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Paso 3: Instalar dependencias
```bash
cd backend
pip install -r requirements.txt
```

### Paso 4: Ejecutar la aplicación
```bash
python app.py
```

### ✅ ¡Listo!
La aplicación estará disponible en:

**http://localhost:5000**

---

## 🔐 Usuarios iniciales

En producción no se incluyen contraseñas de prueba. Define estas variables antes de iniciar por primera vez:

```bash
export SECRET_KEY="genera-una-clave-larga-y-aleatoria"
export BOOTSTRAP_ADMIN_PASSWORD="una-contraseña-larga-y-única"
export BOOTSTRAP_SUPERVISOR_PASSWORD="otra-contraseña-larga-y-única"
export BOOTSTRAP_OPERARIO_PASSWORD="otra-contraseña-larga-y-única"
```

Después del primer inicio, guarda esas contraseñas en un gestor seguro y no las publiques en scripts, capturas ni repositorios.

---

## 📋 Qué puedes hacer

1. **Login** - Accede con cualquier usuario de prueba
2. **Seleccionar Módulo** - PRODUCCIÓN, RUTA o LIMPIEZA
3. **Elegir Formato** - Grid, Medición, Tabla, Personal o Secciones
4. **Llenar Formulario** - Completa todos los campos
5. **Capturar Firmas** - Dibuja firmas digitales en los canvas
6. **Guardar** - El formulario se guarda en la base de datos
7. **Ver Historial** - Accede a todos tus formularios guardados

---

## 🗄️ Base de Datos

Por defecto, la aplicación usa **SQLite** (base de datos local en archivo):
- Se crea automáticamente al iniciar
- No requiere configuración adicional
- Archivo: `sqf_chequeos.db`

### Para producción (PostgreSQL)

1. Instala PostgreSQL
2. Crea la base de datos:
   ```bash
   createdb sqf_chequeos
   ```
3. Configura el `.env`:
   ```
   DATABASE_URL=postgresql://usuario:password@localhost/sqf_chequeos
   ```
4. Ejecuta las migraciones:
   ```bash
   psql -U usuario -d sqf_chequeos -f database/schema.sql
   ```

---

## 📁 Estructura de Carpetas

```
sqf-chequeos-web/
├── backend/
│   ├── app.py              ← Aplicación principal
│   ├── config.py           ← Configuración
│   ├── models.py           ← Modelos de BD
│   ├── catalogs.py         ← Catálogos de formularios
│   ├── requirements.txt    ← Dependencias
│   └── .env.example        ← Configuración de ejemplo
├── frontend/
│   ├── templates/          ← Páginas HTML
│   │   ├── login.html
│   │   ├── home.html
│   │   ├── historial.html
│   │   └── formularios/
│   │       ├── grid.html
│   │       ├── medicion.html
│   │       ├── tabla.html
│   │       ├── personal.html
│   │       └── secciones.html
│   └── static/
│       ├── css/
│       │   └── estilos.css
│       ├── js/
│       │   ├── firma.js
│       │   └── utils.js
│       └── img/
├── database/
│   └── schema.sql          ← Esquema de BD
├── README.md               ← Este archivo
└── QUICK_START.md          ← Inicio rápido
```

---

## 🛠️ Troubleshooting

### Error: "No module named 'flask'"
```bash
pip install -r requirements.txt
```

### Error: "Port 5000 already in use"
```bash
# En Windows:
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# En macOS/Linux:
lsof -ti:5000 | xargs kill -9
```

### La aplicación no se inicia
1. Verifica estar en la carpeta `backend/`
2. Verifica el entorno virtual activado
3. Verifica las dependencias instaladas: `pip list`

---

## 📞 Soporte

Para reportar problemas:
1. Verifica la consola de Python en busca de errores
2. Revisa que todas las dependencias estén instaladas
3. Crea un issue en GitHub: https://github.com/angelfernandoreyesromero-pixel/sqf-chequeos-web/issues

---

## 🎯 Próximos Pasos

- [ ] Personalizar catálogos de formularios en `backend/catalogs.py`
- [ ] Agregar más usuarios en la base de datos
- [ ] Configurar autenticación LDAP/Active Directory
- [ ] Implementar generación automática de PDFs
- [ ] Agregar reportes y estadísticas
- [ ] Desplegar en servidor de producción

---

**¡Gracias por usar SQF Chequeos! 🎉**
