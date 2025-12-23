#!/bin/bash

# Activar entorno virtual
source venv/bin/activate

# Configurar variables de entorno
export FLASK_ENV=development

# Ejecutar servidor
echo "🚀 Iniciando ClothingAI-Classifier Backend..."
echo "   Server: http://localhost:5000"
echo "   Presiona Ctrl+C para detener"
echo ""

python app.py
