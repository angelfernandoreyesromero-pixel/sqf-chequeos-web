@echo off
REM Script de instalación automática para Windows

echo ========================================
echo SQF Chequeos - Script de Instalación
echo ========================================
echo.

echo Creando entorno virtual...
python -m venv venv
call venv\Scripts\activate.bat

echo.
echo Instalando dependencias...
cd backend
pip install -r requirements.txt

echo.
echo ✅ Instalación completada!
echo.
echo Para iniciar la aplicación:
echo   1. cd backend
echo   2. python app.py
echo.
echo Luego accede a: http://localhost:5000
echo.
echo Credenciales de prueba:
echo   Admin: admin / admin123
echo   Supervisor: supervisor / supervisor123
echo   Operario: operario / operario123
echo.
pause
