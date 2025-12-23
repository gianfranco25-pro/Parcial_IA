# Script de inicio rápido para InventarioIA
# Ejecutar como: .\start-project.ps1

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  InventarioIA - Inicio Rápido" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

$ROOT_DIR = "C:\ClothingAI-Classifier"

# Función para verificar si un comando existe
function Test-Command {
    param($Command)
    try {
        if (Get-Command $Command -ErrorAction Stop) {
            return $true
        }
    } catch {
        return $false
    }
}

# Verificar pre-requisitos
Write-Host "1. Verificando pre-requisitos..." -ForegroundColor Yellow

if (-not (Test-Command "python")) {
    Write-Host "❌ Python no encontrado. Instala Python 3.8+ desde python.org" -ForegroundColor Red
    exit 1
}

if (-not (Test-Command "node")) {
    Write-Host "❌ Node.js no encontrado. Instala Node.js 16+ desde nodejs.org" -ForegroundColor Red
    exit 1
}

if (-not (Test-Command "mysql")) {
    Write-Host "⚠️  MySQL CLI no encontrado. Asegúrate de tener MySQL instalado" -ForegroundColor Yellow
}

Write-Host "✅ Pre-requisitos OK" -ForegroundColor Green
Write-Host ""

# Opción de menú
Write-Host "Selecciona una opción:" -ForegroundColor Cyan
Write-Host "  1) Ejecutar Backend (Flask)" -ForegroundColor White
Write-Host "  2) Ejecutar Frontend (React)" -ForegroundColor White
Write-Host "  3) Ejecutar AMBOS (Backend + Frontend)" -ForegroundColor White
Write-Host "  4) Configurar Base de Datos" -ForegroundColor White
Write-Host "  5) Ejecutar Tests" -ForegroundColor White
Write-Host "  6) Ver Estado de Servicios" -ForegroundColor White
Write-Host "  0) Salir" -ForegroundColor White
Write-Host ""

$option = Read-Host "Opción"

switch ($option) {
    "1" {
        Write-Host ""
        Write-Host "Iniciando Backend..." -ForegroundColor Cyan
        Set-Location "$ROOT_DIR\3_backend"
        
        if (-not (Test-Path "venv")) {
            Write-Host "Creando entorno virtual..." -ForegroundColor Yellow
            python -m venv venv
        }
        
        Write-Host "Activando entorno virtual..." -ForegroundColor Yellow
        & ".\venv\Scripts\Activate.ps1"
        
        if (-not (Test-Path ".env")) {
            Write-Host "⚠️  Archivo .env no encontrado. Copiando .env.example..." -ForegroundColor Yellow
            Copy-Item ".env.example" ".env"
            Write-Host "Por favor edita el archivo .env con tus credenciales de MySQL" -ForegroundColor Yellow
            notepad .env
            Read-Host "Presiona Enter cuando hayas configurado .env"
        }
        
        Write-Host "Instalando dependencias..." -ForegroundColor Yellow
        pip install -r requirements.txt
        
        Write-Host ""
        Write-Host "✅ Iniciando servidor Flask en http://localhost:5000" -ForegroundColor Green
        python app.py
    }
    
    "2" {
        Write-Host ""
        Write-Host "Iniciando Frontend..." -ForegroundColor Cyan
        Set-Location "$ROOT_DIR\4_frontend"
        
        if (-not (Test-Path "node_modules")) {
            Write-Host "Instalando dependencias npm..." -ForegroundColor Yellow
            npm install
        }
        
        Write-Host ""
        Write-Host "✅ Iniciando servidor Vite en http://localhost:3000" -ForegroundColor Green
        npm run dev
    }
    
    "3" {
        Write-Host ""
        Write-Host "Iniciando Backend y Frontend..." -ForegroundColor Cyan
        
        # Iniciar Backend en nueva ventana
        Write-Host "Abriendo Backend en nueva terminal..." -ForegroundColor Yellow
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ROOT_DIR\3_backend'; if (-not (Test-Path 'venv')) { python -m venv venv }; .\venv\Scripts\Activate.ps1; pip install -q -r requirements.txt; Write-Host '✅ Backend iniciado en http://localhost:5000' -ForegroundColor Green; python app.py"
        
        Start-Sleep -Seconds 3
        
        # Iniciar Frontend en nueva ventana
        Write-Host "Abriendo Frontend en nueva terminal..." -ForegroundColor Yellow
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$ROOT_DIR\4_frontend'; if (-not (Test-Path 'node_modules')) { npm install }; Write-Host '✅ Frontend iniciado en http://localhost:3000' -ForegroundColor Green; npm run dev"
        
        Write-Host ""
        Write-Host "✅ Servicios iniciados:" -ForegroundColor Green
        Write-Host "   Backend:  http://localhost:5000" -ForegroundColor White
        Write-Host "   Frontend: http://localhost:3000" -ForegroundColor White
        Write-Host ""
        Write-Host "Presiona Ctrl+C para detener este script (las terminales seguirán activas)" -ForegroundColor Yellow
        
        # Esperar hasta Ctrl+C
        while ($true) {
            Start-Sleep -Seconds 1
        }
    }
    
    "4" {
        Write-Host ""
        Write-Host "Configuración de Base de Datos" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Ejecuta los siguientes comandos en MySQL:" -ForegroundColor Yellow
        Write-Host "  mysql -u root -p" -ForegroundColor White
        Write-Host "  CREATE DATABASE inventario_ia;" -ForegroundColor White
        Write-Host "  USE inventario_ia;" -ForegroundColor White
        Write-Host "  SOURCE $ROOT_DIR/5_database/schema.sql;" -ForegroundColor White
        Write-Host "  SOURCE $ROOT_DIR/5_database/seeds.sql;" -ForegroundColor White
        Write-Host "  exit;" -ForegroundColor White
        Write-Host ""
        
        $runNow = Read-Host "¿Intentar conectar a MySQL ahora? (s/n)"
        if ($runNow -eq "s") {
            mysql -u root -p
        }
    }
    
    "5" {
        Write-Host ""
        Write-Host "Ejecutando Tests..." -ForegroundColor Cyan
        Set-Location "$ROOT_DIR\3_backend"
        
        if (-not (Test-Path "venv")) {
            Write-Host "Creando entorno virtual..." -ForegroundColor Yellow
            python -m venv venv
        }
        
        & ".\venv\Scripts\Activate.ps1"
        Write-Host "Instalando dependencias..." -ForegroundColor Yellow
        pip install -q -r requirements.txt
        pip install -q -r requirements-dev.txt
        
        Write-Host ""
        Write-Host "Ejecutando pytest..." -ForegroundColor Yellow
        pytest -v
    }
    
    "6" {
        Write-Host ""
        Write-Host "Estado de Servicios" -ForegroundColor Cyan
        Write-Host ""
        
        # Verificar Backend (puerto 5000)
        $backendRunning = Test-NetConnection -ComputerName localhost -Port 5000 -WarningAction SilentlyContinue -ErrorAction SilentlyContinue
        if ($backendRunning.TcpTestSucceeded) {
            Write-Host "✅ Backend (Flask) corriendo en puerto 5000" -ForegroundColor Green
        } else {
            Write-Host "❌ Backend NO está corriendo en puerto 5000" -ForegroundColor Red
        }
        
        # Verificar Frontend (puerto 3000)
        $frontendRunning = Test-NetConnection -ComputerName localhost -Port 3000 -WarningAction SilentlyContinue -ErrorAction SilentlyContinue
        if ($frontendRunning.TcpTestSucceeded) {
            Write-Host "✅ Frontend (React) corriendo en puerto 3000" -ForegroundColor Green
        } else {
            Write-Host "❌ Frontend NO está corriendo en puerto 3000" -ForegroundColor Red
        }
        
        # Verificar MySQL (puerto 3306)
        $mysqlRunning = Test-NetConnection -ComputerName localhost -Port 3306 -WarningAction SilentlyContinue -ErrorAction SilentlyContinue
        if ($mysqlRunning.TcpTestSucceeded) {
            Write-Host "✅ MySQL corriendo en puerto 3306" -ForegroundColor Green
        } else {
            Write-Host "❌ MySQL NO está corriendo en puerto 3306" -ForegroundColor Red
        }
        
        Write-Host ""
    }
    
    "0" {
        Write-Host "Saliendo..." -ForegroundColor Yellow
        exit 0
    }
    
    default {
        Write-Host "Opción inválida" -ForegroundColor Red
    }
}

Write-Host ""
Read-Host "Presiona Enter para salir"
