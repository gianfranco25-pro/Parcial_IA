# 🔧 Backend Flask - ClothingAI-Classifier

Backend API REST para el sistema de clasificación de prendas con IA.

**Última actualización:** Diciembre 2025

## 📋 Características

- **Autenticación JWT**: Sistema de login seguro con tokens Bearer
- **Roles de usuario**: Admin y Seller con permisos diferenciados
- **Análisis con IA**: Clasificación de prendas usando modelo ResNet50 adaptado
- **Gestión de inventario**: Control de stock con alertas y historial de cambios
- **Sistema de ventas**: Registro y seguimiento de ventas con métricas
- **Auditoría completa**: Logs de todas las acciones en base de datos
- **API RESTful**: Endpoints bien documentados con validación de datos
- **CORS configurado**: Soporte para integración con frontend
- **Testing incluido**: Suite de tests con pytest

## 🏗️ Arquitectura

```
3_backend/
├── app.py                    # Aplicación principal Flask
├── config.py                # Configuración y variables de entorno
├── requirements.txt         # Dependencias de producción
├── requirements-dev.txt     # Dependencias de desarrollo
├── .env.example            # Plantilla de variables de entorno
├── pytest.ini              # Configuración de testing
├── setup.ps1 / setup.sh    # Scripts de configuración inicial
├── start.ps1 / start.sh    # Scripts de inicio rápido
├── database/
│   ├── __init__.py
│   ├── db.py              # Configuración SQLAlchemy
│   └── migrations/        # Migraciones de base de datos
├── models/                # Modelos ORM
│   ├── __init__.py
│   ├── user.py           # Usuario, AuditLog, UserSession
│   ├── analysis.py       # Análisis de IA
│   ├── inventory.py      # Inventario, InventoryHistory
│   └── sale.py           # Ventas
├── services/              # Lógica de negocio
│   ├── __init__.py
│   ├── auth_service.py
│   ├── prediction_service.py
│   ├── inventory_service.py
│   └── sales_service.py
├── routes/                # Blueprints y endpoints
│   ├── __init__.py
│   ├── auth.py           # /api/auth
│   ├── analysis.py       # /api/analysis
│   ├── inventory.py      # /api/inventory
│   ├── sales.py          # /api/sales
│   ├── user.py           # /api/users
│   └── admin.py          # /api/admin
├── middleware/            # Middleware personalizado
│   ├── __init__.py
│   ├── auth_middleware.py   # Validación JWT
│   └── role_middleware.py   # Control de permisos
├── utils/                 # Utilidades
│   ├── __init__.py
│   ├── decorators.py
│   ├── validators.py
│   ├── image_processing.py
│   └── model_loader.py
├── tests/                 # Suite de testing
│   ├── test_auth.py
│   ├── test_inventory.py
│   └── ...
├── uploads/               # Imágenes subidas por usuarios
└── logs/                  # Logs de la aplicación
```

## 🚀 Instalación

### Opción A: Setup automático (Recomendado)

**Windows:**
```powershell
cd 3_backend
.\setup.ps1
```

**Linux/Mac:**
```bash
cd 3_backend
chmod +x setup.sh
./setup.sh
```

Estos scripts automáticamente:
- Crean el entorno virtual
- Instalan todas las dependencias
- Copian el archivo `.env.example` a `.env`
- Verifican la existencia del modelo de IA

### Opción B: Setup manual

**1. Crear entorno virtual**

```powershell
# Desde 3_backend/
python -m venv venv

# Activar (Windows)
.\venv\Scripts\activate

# Activar (Linux/Mac)
source venv/bin/activate
```

**2. Instalar dependencias**

```powershell
# Producción
pip install -r requirements.txt

# Desarrollo (incluye testing)
pip install -r requirements-dev.txt
```

### 3. Configurar base de datos

**Opción A: Usar la base de datos MySQL**

```powershell
# Iniciar MySQL
# Crear base de datos
mysql -u root -p
```

```sql
CREATE DATABASE clothing_ai_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

**Configurar en `.env`:**

```env
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/clothing_ai_db
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-key
FLASK_ENV=development
```

**Opción B: Usar SQLite para pruebas**

Modificar `config.py`:

```python
SQLALCHEMY_DATABASE_URI = 'sqlite:///clothing_ai.db'
```

### 4. Ejecutar schema SQL (MySQL)

```powershell
# Desde la raíz del proyecto
mysql -u root -p clothing_ai_db < 5_database/schema.sql
mysql -u root -p clothing_ai_db < 5_database/seeds.sql
```

### 5. Verificar modelo IA

Asegúrate de que el modelo entrenado existe:

```
2_model/trained_model/clothing_classifier.h5
```

Si no existe, entrena el modelo primero (ver `2_model/README.md`).

## ▶️ Ejecución

### Inicio rápido con scripts

**Windows:**
```powershell
cd 3_backend
.\start.ps1
```

**Linux/Mac:**
```bash
cd 3_backend
chmod +x start.sh
./start.sh
```

### Modo desarrollo (manual)

```powershell
# Desde 3_backend/
.\venv\Scripts\activate  # Activar entorno virtual
python app.py
```

El servidor estará disponible en `http://localhost:5000`

### Modo producción

**Linux/Mac con Gunicorn:**
```bash
gunicorn -w 4 -b 0.0.0.0:5000 --access-logfile logs/access.log app:app
```

**Windows con Waitress:**
```powershell
pip install waitress
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

### Verificar que funciona

```bash
# Health check
curl http://localhost:5000/health

# Debe responder: {"status": "healthy"}
```

## 📡 Endpoints API

### Autenticación (`/api/auth`)

- `POST /register` - Registrar usuario
- `POST /login` - Iniciar sesión
- `POST /logout` - Cerrar sesión
- `GET /profile` - Ver perfil
- `PUT /profile` - Actualizar perfil
- `POST /change-password` - Cambiar contraseña

### Análisis IA (`/api/analysis`) 🔒 Admin

- `POST /analyze` - Analizar imagen
- `GET /history` - Historial de análisis
- `GET /my-history` - Mi historial
- `GET /<id>` - Ver análisis
- `DELETE /<id>` - Eliminar análisis
- `GET /statistics` - Estadísticas

### Inventario (`/api/inventory`)

- `GET /` - Ver inventario
- `GET /summary` - Resumen con alertas
- `GET /<class>` - Ver producto específico
- `POST /<class>/add` - Agregar stock 🔒 Admin
- `POST /<class>/remove` - Quitar stock 🔒 Admin
- `PUT /<class>/set` - Establecer cantidad 🔒 Admin
- `PUT /<class>/price` - Actualizar precio 🔒 Admin
- `GET /alerts` - Alertas de stock bajo
- `GET /history` - Historial de cambios

### Ventas (`/api/sales`)

- `POST /` - Registrar venta
- `GET /` - Ver ventas
- `GET /today` - Ventas de hoy
- `GET /<id>` - Ver venta
- `PUT /<id>/cancel` - Cancelar venta 🔒 Admin
- `GET /statistics` - Estadísticas
- `GET /top-sellers` - Top vendedores 🔒 Admin
- `GET /best-products` - Productos más vendidos

### Usuarios (`/api/users`) 🔒 Admin

- `GET /` - Listar usuarios
- `GET /<id>` - Ver usuario
- `PUT /<id>` - Actualizar usuario
- `DELETE /<id>` - Eliminar usuario
- `PUT /<id>/toggle-status` - Activar/desactivar
- `POST /<id>/reset-password` - Resetear contraseña

### Admin (`/api/admin`) 🔒 Admin

- `GET /dashboard` - Dashboard completo
- `GET /reports/sales` - Reporte de ventas
- `GET /reports/inventory` - Reporte de inventario
- `GET /reports/analysis` - Reporte de análisis
- `GET /audit-log` - Log de auditoría
- `GET /system-info` - Información del sistema

## 🔐 Autenticación

### Registro

```bash
POST /api/auth/register
Content-Type: application/json

{
  "username": "admin1",
  "email": "admin@example.com",
  "password": "Admin123!",
  "role": "admin",
  "first_name": "Juan",
  "last_name": "Pérez"
}
```

### Login

```bash
POST /api/auth/login
Content-Type: application/json

{
  "username": "admin1",
  "password": "Admin123!"
}

# Respuesta
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "admin1",
    "email": "admin@example.com",
    "role": "admin"
  }
}
```

### Usar token

```bash
GET /api/inventory/
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc...
```

## 🎯 Ejemplos de uso

### Analizar imagen

```bash
POST /api/analysis/analyze
Authorization: Bearer <token>
Content-Type: multipart/form-data

file: <imagen.jpg>
update_inventory: true
```

### Registrar venta

```bash
POST /api/sales/
Authorization: Bearer <token>
Content-Type: application/json

{
  "product_class": "polera_unisex",
  "quantity": 2,
  "unit_price": 15000,
  "discount_percent": 10,
  "customer_name": "María González",
  "customer_phone": "+56912345678",
  "payment_method": "card"
}
```

### Actualizar inventario

```bash
POST /api/inventory/polera_unisex/add
Authorization: Bearer <token>
Content-Type: application/json

{
  "quantity": 50,
  "reason": "Restock semanal"
}
```

## 👥 Roles y Permisos

### Admin
- ✅ Análisis con IA
- ✅ Gestión completa de inventario
- ✅ Ver todas las ventas
- ✅ Cancelar ventas
- ✅ Gestión de usuarios
- ✅ Reportes y estadísticas

### Seller
- ✅ Ver inventario (solo lectura)
- ✅ Registrar ventas
- ✅ Ver sus propias ventas
- ❌ No puede usar IA
- ❌ No puede modificar inventario
- ❌ No puede gestionar usuarios

## 🗄️ Modelos de Base de Datos

### User
- `id`, `username`, `email`, `password_hash`
- `role` (admin/seller)
- `first_name`, `last_name`, `phone`
- `is_active`, `created_at`

### Analysis
- `id`, `user_id`, `image_path`
- `predicted_class`, `confidence`
- `all_predictions` (JSON)
- `processing_time`, `created_at`

### Inventory
- `id`, `class_name`, `display_name`
- `count`, `min_stock`, `max_stock`
- `unit_price`, `last_updated`

### Sale
- `id`, `seller_id`, `product_class`
- `quantity`, `unit_price`, `total_price`
- `discount_percent`, `final_price`
- `customer_name`, `customer_phone`, `customer_email`
- `payment_method`, `is_cancelled`

## 🧪 Testing

### Ejecutar tests con scripts

**Windows:**
```powershell
.\run_tests.ps1
```

**Linux/Mac:**
```bash
chmod +x run_tests.sh
./run_tests.sh
```

### Ejecutar tests manualmente

```powershell
# Activar entorno virtual primero
.\venv\Scripts\activate

# Todos los tests
pytest

# Tests específicos
pytest tests/test_auth.py

# Con coverage
pytest --cov=. --cov-report=html

# Ver reporte en: htmlcov/index.html
```

### Tests disponibles

- `tests/test_auth.py` - Autenticación y JWT
- `tests/test_inventory.py` - Gestión de inventario
- `tests/test_sales.py` - Sistema de ventas
- `tests/test_analysis.py` - Predicciones con IA
- `tests/test_models.py` - Modelos de base de datos

## 📝 Variables de Entorno

Copia `.env.example` a `.env` y configura:

```env
# Flask
FLASK_ENV=development
FLASK_APP=app.py
SECRET_KEY=tu-clave-secreta-muy-segura
DEBUG=True

# JWT
JWT_SECRET_KEY=tu-jwt-secret-key-diferente
JWT_ACCESS_TOKEN_EXPIRES=3600  # 1 hora en segundos

# Database
# MySQL (Producción)
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/clothing_ai_db
# O SQLite (Desarrollo)
# DATABASE_URL=sqlite:///clothing_ai.db

# CORS - Orígenes permitidos
CORS_ORIGINS=http://localhost:3000,http://localhost:5173,http://localhost:5174

# Server
HOST=0.0.0.0
PORT=5000

# Modelo IA
MODEL_PATH=../2_model/trained_model/clothing_classifier.h5

# Uploads
UPLOAD_FOLDER=uploads
MAX_CONTENT_LENGTH=16777216  # 16MB

# Logs
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

**⚠️ Importante:** Nunca subas el archivo `.env` a Git. Ya está incluido en `.gitignore`.

## 🐛 Troubleshooting

### Error: "No module named 'MySQLdb'"

```powershell
pip install PyMySQL cryptography
```

### Error: "Model not found"

Verifica que el modelo existe:
```powershell
dir ..\2_model\trained_model\clothing_classifier.h5
```

Si no existe, entrena el modelo primero:
```powershell
cd ..\2_model\rice_resnet_adapted
python main.py
```

### Error de conexión a MySQL

1. **Verifica que MySQL esté corriendo:**
   ```powershell
   # Windows
   Get-Service MySQL*
   
   # Linux/Mac
   sudo systemctl status mysql
   ```

2. **Verifica credenciales en `.env`**

3. **Crea la base de datos si no existe:**
   ```sql
   CREATE DATABASE clothing_ai_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

4. **Ejecuta el schema:**
   ```powershell
   mysql -u root -p clothing_ai_db < ..\5_database\schema.sql
   ```

### Errores de JWT

Asegúrate de que `SECRET_KEY` y `JWT_SECRET_KEY` estén configuradas en `.env` y sean diferentes.

### Error: "Permission denied" en scripts .sh

```bash
chmod +x setup.sh start.sh run_tests.sh
```

### Error: "Port 5000 already in use"

```powershell
# Windows - encontrar proceso
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill -9
```

### Error: "bcrypt related" en Windows

Instala Visual C++ Build Tools o usa una wheel precompilada:
```powershell
pip install --only-binary :all: bcrypt
```

## 📚 Documentación Adicional

### Documentos disponibles

- [API_EXAMPLES.md](API_EXAMPLES.md) - Ejemplos completos de uso de la API
- [QUICK_START.md](QUICK_START.md) - Guía de inicio rápido
- [CHECKLIST.md](CHECKLIST.md) - Checklist de implementación
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Resumen técnico
- `../6_docs/API_DOCUMENTATION.md` - Documentación completa de la API
- `../6_docs/ROLES_PERMISSIONS.md` - Sistema de roles y permisos

### Endpoints de utilidad

Ejecuta el servidor y visita:

- **Root**: `http://localhost:5000/` - Información de la API
- **Health check**: `http://localhost:5000/health` - Estado del servidor
- **Config**: `http://localhost:5000/api/config` - Configuración pública

### Testing de endpoints

Usa los scripts de ejemplo:
```powershell
# Test de login
python test_login.py

# Verificar passwords
python check_passwords.py
```

## 🚢 Deployment

Ver instrucciones completas de deployment en:
- `../7_deployment/README.md` - Guía general
- `../7_deployment/docker/` - Containerización con Docker
- `../7_deployment/nginx/` - Configuración de proxy reverso
- `../6_docs/DEPLOYMENT.md` - Documentación detallada

### Deployment rápido con Docker

```bash
cd ../7_deployment/docker
docker-compose up -d
```

## 🔧 Mantenimiento

### Actualizar dependencias

```powershell
pip list --outdated
pip install --upgrade package-name
pip freeze > requirements.txt
```

### Backup de base de datos

```powershell
# MySQL
mysqldump -u root -p clothing_ai_db > backup_$(date +%Y%m%d).sql

# Restaurar
mysql -u root -p clothing_ai_db < backup_20251222.sql
```

### Logs

```powershell
# Ver logs en tiempo real
tail -f logs/app.log

# Buscar errores
grep "ERROR" logs/app.log
```

## 📊 Herramientas de desarrollo

- **Makefile**: Comandos comunes (`make run`, `make test`, `make clean`)
- **pyproject.toml**: Configuración del proyecto
- **.flake8**: Linting de código Python
- **pytest.ini**: Configuración de testing

## 📄 Licencia

Ver [LICENSE](../LICENSE) en la raíz del proyecto.

## 👥 Contribución

Para contribuir al proyecto:
1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 🆘 Soporte

- Issues: Reporta bugs en GitHub Issues
- Documentación: Revisa `6_docs/`
- Ejemplos: Ver `API_EXAMPLES.md`

## 👨‍💻 Autor

ClothingAI-Classifier Team

---

**¡Backend completo y funcional!** 🎉
**Última actualización: Diciembre 2025**
