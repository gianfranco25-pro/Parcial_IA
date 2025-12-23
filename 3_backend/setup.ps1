# Script para configurar el entorno de desarrollo en Windows

Write-Host "🔧 Configurando entorno de desarrollo..." -ForegroundColor Green

# Crear entorno virtual
if (-not (Test-Path "venv")) {
    Write-Host "📦 Creando entorno virtual..." -ForegroundColor Cyan
    python -m venv venv
}

# Activar entorno virtual
.\venv\Scripts\activate

# Instalar dependencias
Write-Host "📥 Instalando dependencias..." -ForegroundColor Cyan
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Copiar archivo .env si no existe
if (-not (Test-Path ".env")) {
    Write-Host "📝 Creando archivo .env..." -ForegroundColor Cyan
    Copy-Item .env.example .env
    Write-Host "⚠️  Por favor, configura las variables en el archivo .env" -ForegroundColor Yellow
}

# Crear directorio de uploads
if (-not (Test-Path "uploads")) {
    New-Item -ItemType Directory -Path "uploads" | Out-Null
    New-Item -ItemType File -Path "uploads\.gitkeep" | Out-Null
}

# Crear directorio de logs
if (-not (Test-Path "logs")) {
    New-Item -ItemType Directory -Path "logs" | Out-Null
    New-Item -ItemType File -Path "logs\.gitkeep" | Out-Null
}

Write-Host "✅ Entorno configurado correctamente!" -ForegroundColor Green
Write-Host ""
Write-Host "Pasos siguientes:" -ForegroundColor Yellow
Write-Host "1. Configura las variables en el archivo .env"
Write-Host "2. Crea la base de datos: mysql -u root -p < ..\5_database\schema.sql"
Write-Host "3. Ejecuta el servidor: .\start.ps1"
