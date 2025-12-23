# 🚀 Guía de Ejecución - InventarioIA

Esta guía te ayudará a ejecutar el proyecto completo (Backend + Frontend + Base de Datos).

---

## 📋 Pre-requisitos

Asegúrate de tener instalado:
- ✅ **Python 3.8+** con pip
- ✅ **Node.js 16+** con npm
- ✅ **MySQL 8.0+**
- ✅ **Git** (opcional)

---

## 🗄️ PASO 1: Configurar Base de Datos

### 1.1 Iniciar MySQL
```powershell
# Verificar que MySQL está corriendo
mysql --version
```

### 1.2 Crear la base de datos
```powershell
# Conectar a MySQL
mysql -u root -p

# Dentro de MySQL, ejecutar:
CREATE DATABASE inventario_ia;
USE inventario_ia;

# Ejecutar el esquema
SOURCE C:/ClothingAI-Classifier/5_database/schema.sql;

# Ejecutar los datos semilla (opcional)
SOURCE C:/ClothingAI-Classifier/5_database/seeds.sql;

# Salir
exit;
```

---

## 🐍 PASO 2: Configurar y Ejecutar Backend (Flask)

### 2.1 Crear entorno virtual
```powershell
cd C:\ClothingAI-Classifier\3_backend

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
.\venv\Scripts\Activate.ps1
```

### 2.2 Instalar dependencias
```powershell
# Con el entorno virtual activado
pip install -r requirements.txt
```

### 2.3 Configurar variables de entorno
```powershell
# Copiar el archivo de ejemplo
copy .env.example .env

# Editar .env con tus credenciales de MySQL:
# - DATABASE_URL=mysql://usuario:contraseña@localhost/inventario_ia
# - SECRET_KEY=tu_clave_secreta_aqui
# - JWT_SECRET_KEY=tu_jwt_secret_aqui
```

**Archivo `.env` debe contener:**
```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=tu_clave_secreta_super_segura_aqui
JWT_SECRET_KEY=tu_jwt_secret_key_aqui

# Base de datos
DATABASE_URL=mysql://root:tu_password@localhost/inventario_ia

# AI Model
MODEL_PATH=../2_model/trained_model/clothing_classifier.h5
CONFIDENCE_THRESHOLD=85
AUTO_REGISTER=True
MIN_STOCK_ALERT=20

# Uploads
UPLOAD_FOLDER=uploads
MAX_CONTENT_LENGTH=5242880
```

### 2.4 Inicializar base de datos (crear tablas)
```powershell
# Con el entorno virtual activado
python -c "from app import create_app; from database.db import db; app = create_app(); app.app_context().push(); db.create_all(); print('Base de datos inicializada')"
```

### 2.5 Ejecutar servidor Backend
```powershell
# Terminal 1 - Backend
cd C:\ClothingAI-Classifier\3_backend
.\venv\Scripts\Activate.ps1
python app.py

# O usando Flask directamente:
flask run --host=0.0.0.0 --port=5000
```

✅ **Backend corriendo en:** http://localhost:5000

---

## ⚛️ PASO 3: Configurar y Ejecutar Frontend (React)

### 3.1 Instalar dependencias
```powershell
# Terminal 2 - Frontend
cd C:\ClothingAI-Classifier\4_frontend
npm install
```

### 3.2 Verificar configuración
El archivo `vite.config.js` ya está configurado con proxy a `localhost:5000`

### 3.3 Ejecutar servidor Frontend
```powershell
npm run dev
```

✅ **Frontend corriendo en:** http://localhost:3000

---

## 🧪 PASO 4: Ejecutar Tests (Opcional)

### Backend Tests
```powershell
cd C:\ClothingAI-Classifier\3_backend
.\venv\Scripts\Activate.ps1

# Ejecutar todos los tests
pytest

# Con reporte de cobertura
pytest --cov=. --cov-report=html

# Tests específicos
pytest tests/test_auth.py
pytest tests/test_prediction.py
pytest tests/test_roles.py
```

---

## 🎯 PASO 5: Acceder a la Aplicación

### 5.1 URLs importantes
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:5000
- **API Docs:** http://localhost:5000/api/health

### 5.2 Usuario de prueba (si ejecutaste seeds.sql)
```
Admin:
  Usuario: admin
  Contraseña: admin123

Vendedor:
  Usuario: seller1
  Contraseña: seller123
```

---

## 🔧 Comandos Útiles

### Backend (desde 3_backend/)
```powershell
# Activar entorno virtual
.\venv\Scripts\Activate.ps1

# Ejecutar servidor
python app.py

# Ejecutar tests
pytest

# Ver logs
tail -f logs/app.log

# Limpiar cache
Remove-Item -Recurse -Force __pycache__, .pytest_cache

# Formatear código
black .
isort .
flake8 .
```

### Frontend (desde 4_frontend/)
```powershell
# Instalar dependencias
npm install

# Ejecutar desarrollo
npm run dev

# Build para producción
npm run build

# Preview build
npm run preview

# Limpiar cache
Remove-Item -Recurse -Force node_modules, dist
npm install
```

---

## 🐛 Solución de Problemas Comunes

### ❌ Error: "MySQL connection refused"
**Solución:** Verifica que MySQL esté corriendo
```powershell
# Windows
services.msc  # Buscar MySQL y verificar que esté iniciado
```

### ❌ Error: "Module not found" en Backend
**Solución:** Reinstalar dependencias
```powershell
cd 3_backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### ❌ Error: "Cannot find module" en Frontend
**Solución:** Reinstalar dependencias
```powershell
cd 4_frontend
Remove-Item -Recurse node_modules
npm install
```

### ❌ Error: "Port already in use"
**Solución:** Cambiar puerto o matar proceso
```powershell
# Ver qué está usando el puerto 5000
netstat -ano | findstr :5000

# Matar proceso (reemplazar PID)
taskkill /PID <PID> /F

# O cambiar puerto en .env (Backend) y vite.config.js (Frontend)
```

### ❌ Error: "Model file not found"
**Solución:** Verifica que existe el modelo
```powershell
ls C:\ClothingAI-Classifier\2_model\trained_model\clothing_classifier.h5
```

### ❌ Error: Frontend no se conecta al Backend
**Solución:** Verifica proxy en `vite.config.js`
```javascript
proxy: {
  '/api': {
    target: 'http://localhost:5000',
    changeOrigin: true,
  }
}
```

---

## 📁 Estructura de Ejecución

```
Terminal 1: Backend Flask
├── cd 3_backend
├── .\venv\Scripts\Activate.ps1
└── python app.py  →  http://localhost:5000

Terminal 2: Frontend React
├── cd 4_frontend
└── npm run dev  →  http://localhost:3000

MySQL (Servicio Windows)
└── Corriendo en puerto 3306
```

---

## 🔄 Flujo de Desarrollo Típico

1. **Iniciar MySQL** (si no está corriendo)
2. **Abrir Terminal 1** → Iniciar Backend
3. **Abrir Terminal 2** → Iniciar Frontend
4. **Abrir Navegador** → http://localhost:3000
5. **Login** con credenciales de prueba
6. **Desarrollar** con hot-reload automático

---

## 📦 Despliegue en Producción

Para desplegar en producción, ver:
- [DEPLOYMENT.md](../6_docs/DEPLOYMENT.md)
- Archivos Docker en `7_deployment/docker/`

```powershell
# Build Frontend
cd 4_frontend
npm run build

# Configurar Backend para producción
cd 3_backend
# Cambiar FLASK_ENV=production en .env

# Docker (si aplica)
cd 7_deployment/docker
docker-compose up -d
```

---

## 📞 Soporte

Si encuentras algún problema:
1. Revisa esta guía nuevamente
2. Verifica los logs en `3_backend/logs/`
3. Consulta la documentación en `6_docs/`

---

## ✅ Checklist de Ejecución Rápida

- [ ] MySQL corriendo y base de datos creada
- [ ] Backend: `cd 3_backend` → `.\venv\Scripts\Activate.ps1` → `python app.py`
- [ ] Frontend: `cd 4_frontend` → `npm run dev`
- [ ] Acceder a http://localhost:3000
- [ ] Login exitoso

---

🎉 **¡Listo! Tu proyecto debería estar corriendo ahora.**
