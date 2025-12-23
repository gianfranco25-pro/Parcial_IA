#!/bin/bash
# Script para configurar el entorno de desarrollo

echo "🔧 Configurando entorno de desarrollo..."

# Crear entorno virtual
if [ ! -d "venv" ]; then
    echo "📦 Creando entorno virtual..."
    python -m venv venv
fi

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias
echo "📥 Instalando dependencias..."
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Copiar archivo .env si no existe
if [ ! -f ".env" ]; then
    echo "📝 Creando archivo .env..."
    cp .env.example .env
    echo "⚠️  Por favor, configura las variables en el archivo .env"
fi

# Crear directorio de uploads
mkdir -p uploads
touch uploads/.gitkeep

# Crear directorio de logs
mkdir -p logs
touch logs/.gitkeep

echo "✅ Entorno configurado correctamente!"
echo ""
echo "Pasos siguientes:"
echo "1. Configura las variables en el archivo .env"
echo "2. Crea la base de datos: mysql -u root -p < ../5_database/schema.sql"
echo "3. Ejecuta el servidor: ./start.sh"
