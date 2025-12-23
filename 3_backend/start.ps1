# Activar entorno virtual
.\venv\Scripts\activate

# Configurar variables de entorno
$env:FLASK_ENV = "development"

# Ejecutar servidor
Write-Host "🚀 Iniciando ClothingAI-Classifier Backend..." -ForegroundColor Green
Write-Host "   Server: http://localhost:5000" -ForegroundColor Cyan
Write-Host "   Presiona Ctrl+C para detener" -ForegroundColor Yellow
Write-Host ""

python app.py
