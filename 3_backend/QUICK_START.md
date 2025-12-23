# 🚀 Instalación Rápida - Backend Flask

## ⚡ Setup en 5 Minutos

### 1️⃣ Crear Entorno Virtual

```powershell
cd 3_backend
python -m venv venv
.\venv\Scripts\activate
```

### 2️⃣ Instalar Dependencias

```powershell
pip install -r requirements.txt
```

**Nota**: Si hay error con TensorFlow, instala primero:
```powershell
pip install tensorflow-cpu  # Para CPU
# O
pip install tensorflow  # Para GPU (requiere CUDA)
```

### 3️⃣ Configurar Base de Datos

**Opción A: MySQL (Recomendado)**

```powershell
# 1. Crear base de datos
mysql -u root -p
```

```sql
CREATE DATABASE clothing_ai_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit;
```

```powershell
# 2. Ejecutar schema
cd ..
mysql -u root -p clothing_ai_db < 5_database/schema.sql
mysql -u root -p clothing_ai_db < 5_database/seeds.sql
cd 3_backend
```

**Opción B: SQLite (Para pruebas rápidas)**

Editar `config.py` línea 26:
```python
SQLALCHEMY_DATABASE_URI = 'sqlite:///clothing_ai.db'
```

### 4️⃣ Configurar Variables de Entorno

```powershell
# Copiar plantilla
cp .env.example .env
```

**Editar `.env`:**
```env
DATABASE_URL=mysql+pymysql://root:TU_PASSWORD@localhost:3306/clothing_ai_db
SECRET_KEY=cambia-esto-en-produccion
JWT_SECRET_KEY=cambia-esto-tambien
```

### 5️⃣ Ejecutar Servidor

```powershell
python app.py
```

✅ **¡Listo!** El servidor está en `http://localhost:5000`

## 🧪 Probar que Funciona

### Test 1: Health Check
```powershell
curl http://localhost:5000/health
```

Respuesta esperada:
```json
{
  "status": "healthy",
  "database": "connected",
  "model_loaded": false
}
```

### Test 2: Registrar Usuario
```powershell
curl -X POST http://localhost:5000/api/auth/register `
  -H "Content-Type: application/json" `
  -d '{
    "username": "admin",
    "email": "admin@test.com",
    "password": "Admin123!",
    "role": "admin"
  }'
```

### Test 3: Login
```powershell
curl -X POST http://localhost:5000/api/auth/login `
  -H "Content-Type: application/json" `
  -d '{
    "username": "admin",
    "password": "Admin123!"
  }'
```

Guarda el `token` de la respuesta.

### Test 4: Ver Inventario
```powershell
curl http://localhost:5000/api/inventory/ `
  -H "Authorization: Bearer TU_TOKEN_AQUI"
```

## 🐛 Solución de Problemas

### Error: "No module named 'MySQLdb'"
```powershell
pip install PyMySQL cryptography
```

### Error: "Can't connect to MySQL"
1. Verifica que MySQL esté corriendo
2. Verifica usuario/contraseña en `.env`
3. Verifica que la base de datos existe

### Error: "Model file not found"
El modelo IA debe estar en:
```
../2_model/trained_model/clothing_classifier.h5
```

Si no existe, entrena el modelo primero (ver `2_model/README.md`).

### Puerto 5000 ocupado
Cambiar en `.env`:
```env
PORT=8000
```

## 📦 Dependencias Opcionales

### Para desarrollo:
```powershell
pip install python-dotenv  # Variables de entorno
pip install black         # Formateo de código
pip install flake8        # Linting
```

### Para testing:
```powershell
pip install pytest
pip install pytest-cov
pip install pytest-flask
```

### Para producción:
```powershell
pip install gunicorn      # Linux/Mac
pip install waitress      # Windows
```

## 🎯 Usuarios de Prueba (si usaste seeds.sql)

### Admin:
- **Usuario**: `admin@clothingai.com`
- **Password**: `Admin123!`

### Seller:
- **Usuario**: `seller1@clothingai.com`
- **Password**: `Seller123!`

## 🔥 Comandos Útiles

```powershell
# Ver rutas disponibles
python -c "from app import create_app; app = create_app(); print('\n'.join(str(r) for r in app.url_map.iter_rules()))"

# Ejecutar tests
pytest tests/ -v

# Verificar paquetes instalados
pip list

# Actualizar paquete específico
pip install --upgrade Flask
```

## 📚 Siguientes Pasos

1. ✅ Backend funcionando
2. 📖 Lee `README.md` para documentación completa
3. 🧪 Ejecuta tests con `pytest`
4. 🎨 Siguiente: **Fase 4 - Frontend React**

## 💡 Tips

- Mantén el entorno virtual activado mientras desarrollas
- Usa `.env` para configuración local (nunca commitear)
- Revisa `logs/app.log` si hay errores
- El modelo IA se carga la primera vez que se usa (puede tardar)

---

**¿Problemas?** Revisa `README.md` o `IMPLEMENTATION_SUMMARY.md`
