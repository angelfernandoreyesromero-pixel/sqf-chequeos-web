#!/bin/bash
# Script de instalación automática para desarrollo

echo "========================================"
echo "SQF Chequeos - Script de Instalación"
echo "========================================"
echo ""

# Crear entorno virtual
echo "📦 Creando entorno virtual..."
python3 -m venv venv
source venv/bin/activate

echo ""
echo "📥 Instalando dependencias..."
cd backend
pip install -r requirements.txt

echo ""
echo "✅ Instalación completada!"
echo ""
echo "Para iniciar la aplicación:"
echo "  1. cd backend"
echo "  2. python app.py"
echo ""
echo "Luego accede a: http://localhost:5000"
echo ""
echo "Configura usuarios con contraseñas propias antes de usar la aplicación."
echo "No uses credenciales compartidas ni contraseñas de ejemplo en producción."
