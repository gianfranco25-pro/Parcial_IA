# Script para iniciar Backend + Frontend para debugging

Write-Host "================================" -ForegroundColor Cyan
Write-Host "🚀 Iniciando ClothingAI System" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

# Obtener rutas
$BackendDir = Join-Path $PSScriptRoot "3_backend"
$FrontendDir = Join-Path $PSScriptRoot "4_frontend"

# Verificar directorios
if (-not (Test-Path $BackendDir)) {
    Write-Host "❌ No se encontró directorio backend: $BackendDir" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $FrontendDir)) {
    Write-Host "❌ No se encontró directorio frontend: $FrontendDir" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "📁 Backend: $BackendDir" -ForegroundColor Yellow
Write-Host "📁 Frontend: $FrontendDir" -ForegroundColor Yellow
Write-Host ""

# Abrir terminal para Backend
Write-Host "🔧 Iniciando Backend en nueva ventana..." -ForegroundColor Green
$BackendCmd = @"
cd "$BackendDir"
Write-Host "Activando venv..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1" 2>&1 | Out-Null
Write-Host "✅ venv activado" -ForegroundColor Green
Write-Host "Iniciando Flask..." -ForegroundColor Yellow
python -m flask run --debug
"@

$BackendFile = Join-Path $env:TEMP "start_backend_$([guid]::NewGuid().ToString()).ps1"
$BackendCmd | Set-Content $BackendFile

Start-Process powershell -ArgumentList "-NoExit", "-File", $BackendFile

# Esperar a que backend esté listo
Write-Host "⏳ Esperando que Backend inicie (5 segundos)..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Abrir terminal para Frontend
Write-Host "🎨 Iniciando Frontend en nueva ventana..." -ForegroundColor Green
$FrontendCmd = @"
cd "$FrontendDir"
Write-Host "Instalando dependencias si es necesario..." -ForegroundColor Yellow
if (-not (Test-Path "node_modules")) {
    npm install --silent
}
Write-Host "Iniciando dev server..." -ForegroundColor Yellow
npm run dev
"@

$FrontendFile = Join-Path $env:TEMP "start_frontend_$([guid]::NewGuid().ToString()).ps1"
$FrontendCmd | Set-Content $FrontendFile

Start-Process powershell -ArgumentList "-NoExit", "-File", $FrontendFile

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "✅ Backend y Frontend iniciados!" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📍 URL del Frontend: http://localhost:3001" -ForegroundColor Yellow
Write-Host "📍 URL del Backend:  http://localhost:5000" -ForegroundColor Yellow
Write-Host ""
Write-Host "📖 Pasos siguientes:" -ForegroundColor Yellow
Write-Host "   1. Abre http://localhost:3001/admin en el navegador" -ForegroundColor White
Write-Host "   2. Haz login si es necesario" -ForegroundColor White
Write-Host "   3. Busca la caja amarilla '🔍 DIAGNÓSTICO DE HEADERS'" -ForegroundColor White
Write-Host "   4. Haz click en 'Test /debug/headers'" -ForegroundColor White
Write-Host "   5. Observa los logs en ambas terminales" -ForegroundColor White
Write-Host ""
Write-Host "📝 Documentación:" -ForegroundColor Yellow
Write-Host "   - QUICK_START_DEBUG.md - guía rápida" -ForegroundColor White
Write-Host "   - DEBUG_HEADERS_GUIDE.md - guía completa" -ForegroundColor White
Write-Host ""
Write-Host "Presiona cualquier tecla para cerrar esta ventana..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
