# Script para ejecutar tests en Windows

Write-Host "🧪 Ejecutando tests..." -ForegroundColor Green

# Activar entorno virtual
.\venv\Scripts\activate

# Configurar variables de entorno para testing
$env:FLASK_ENV = "testing"

# Ejecutar tests con coverage
pytest tests/ -v --cov=. --cov-report=html --cov-report=term

Write-Host ""
Write-Host "✅ Tests completados!" -ForegroundColor Green
Write-Host "📊 Ver reporte de cobertura: htmlcov\index.html" -ForegroundColor Cyan
