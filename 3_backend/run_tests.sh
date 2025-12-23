#!/bin/bash
# Script para ejecutar tests

echo "🧪 Ejecutando tests..."

# Activar entorno virtual
source venv/bin/activate

# Configurar variables de entorno para testing
export FLASK_ENV=testing

# Ejecutar tests con coverage
pytest tests/ -v --cov=. --cov-report=html --cov-report=term

echo ""
echo "✅ Tests completados!"
echo "📊 Ver reporte de cobertura: open htmlcov/index.html"
