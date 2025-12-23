# 🎯 QUICK START - Debugging Authorization Header

## ¿Cuál es el problema?
Todos los endpoints protegidos retornan **401 Unauthorized**. El problema parece estar en que el **Authorization header NO llega del frontend al backend**.

## ¿Qué acabo de hacer?
He agregado:
1. **Componente debug en el AdminDashboard** - interfaz para probar
2. **Endpoint `/api/debug/headers`** - para inspeccionar qué headers recibe el servidor
3. **Endpoint `/api/test`** - para verificar CORS sin requerir autenticación
4. **Logging detallado** - en frontend y backend

## 🚀 Próximas Acciones (5 minutos)

### Paso 1: Inicia el Backend
```bash
cd 3_backend
# Si está en Windows y usa PowerShell:
.\venv\Scripts\Activate.ps1
# Si usa CMD:
venv\Scripts\activate
# Si está en Linux/Mac:
source venv/bin/activate

python -m flask run --debug
```

Deberías ver:
```
 * Serving Flask app 'app'
 * Running on http://127.0.0.1:5000
```

### Paso 2: Inicia el Frontend
```bash
cd 4_frontend
npm run dev
```

Deberías ver:
```
Local:        http://localhost:3001/
```

### Paso 3: Abre el Navegador
1. Ve a `http://localhost:3001/admin`
2. Si no estás logueado, primero haz login
3. Deberías ver una **caja amarilla al inicio de la página** que dice "🔍 DIAGNÓSTICO DE HEADERS"

### Paso 4: Prueba los Endpoints

**Test 1: /test (sin autenticación)**
- Haz click en botón azul "Test /debug/headers"
- Observa:
  - Consola del navegador (F12)
  - Logs del servidor (terminal)
  - Resultado JSON mostrado en la UI

**Test 2: /test (simple, sin autenticación requerida)**
- Haz click en botón morado "Test /test (sin auth)"
- Esto debería SIEMPRE funcionar (sin 401)
- Muestra si el Authorization header se envía incluso cuando no es requerido

**Test 3: /inventory (requiere autenticación)**
- Haz click en botón verde "Test /inventory (requiere auth)"
- Si hay error 401, el header no está llegando
- Si funciona, el header SÍ está llegando

### Paso 5: Analiza los Resultados

**En el JSON de respuesta, busca:**
```json
{
  "authorization": {
    "present": true,  // ← ESTO ES LO IMPORTANTE
    "value": "Bearer eyJ...",
    "full_value": "Bearer eyJ..."
  }
}
```

**Tres posibilidades:**

1. **`"present": true`** ✅
   - El header llega al servidor CORRECTAMENTE
   - El problema está en la validación del JWT
   - Intenta hacer logout y login nuevamente
   - Procede a revisar archivos en esta orden:
     - `3_backend/config.py` - verificar JWT_SECRET_KEY
     - `3_backend/middleware/auth_middleware.py` - verificar decoradores

2. **`"present": false`** ❌
   - El header NO llega al servidor
   - El problema está en CORS o axios
   - Abre Chrome DevTools Network tab
   - Haz click en "Test /debug/headers"
   - Busca la request GET a `/api/debug/headers`
   - Click derecho → "Copy as cURL"
   - Pega en terminal para ver exactamente qué se envía

3. **Error de conexión** ❌❌
   - El servidor está offline
   - Verifica que Flask está corriendo
   - Verifica que estés en `http://localhost:3001` (no otro puerto)

## 📊 Ejemplos de Salida Esperada

### Caso 1: TODO FUNCIONA
```
Frontend Console:
📤 REQUEST INTERCEPTOR: GET /debug/headers
   localStorage.token: eyJhbGciOiJIUzI1NiIs...
   ✅ Authorization header AGREGADO al config

Backend Console:
📨 REQUEST HEADERS LOG
   Method: GET
   ✅ Authorization PRESENTE
      Tipo: Bearer
      Valor: eyJhbGciOiJIUzI1NiIs...

UI Response:
{
  "authorization": {
    "present": true,
    "value": "Bearer eyJ..."
  }
}
```

### Caso 2: Header NO llega
```
Frontend Console:
✅ Authorization header AGREGADO al config

Backend Console:
❌ Authorization NO PRESENTE

UI Response:
{
  "authorization": {
    "present": false,
    "value": null
  }
}
```

## 🔍 Debugging Avanzado

Si `/test` funciona pero `/debug/headers` no llega el header:

1. **Abre Chrome DevTools (F12)**
2. **Pestaña Network**
3. **Haz click en "Test /debug/headers"**
4. **Busca dos requests:**
   - OPTIONS /api/debug/headers (CORS preflight)
   - GET /api/debug/headers (request real)

5. **Click en la request GET:**
   - Pestaña "Headers"
   - Scroll down a "Request Headers"
   - Debería estar `Authorization: Bearer eyJ...`

**Si NO está:**
- CORS preflight está bloqueando
- Revisar `3_backend/app.py` línea donde inicializa CORS

**Si SÍ está pero servidor dice NO:**
- Problema más profundo en Flask
- Revisar `3_backend/middleware/auth_middleware.py`

## 📁 Archivos Modificados

**Frontend:**
- `4_frontend/src/services/api.js` - nuevo función diagnoseRequest()
- `4_frontend/src/components/DebugHeaders.jsx` - nuevo componente
- `4_frontend/src/pages/admin/AdminDashboard.jsx` - importa DebugHeaders
- `4_frontend/src/context/AuthContext.jsx` - mejorado logging

**Backend:**
- `3_backend/app.py` - nuevo /api/debug/headers, nuevo /api/test, mejores logs

## 📝 Documentación Completa

Para más detalles, lee:
- `DEBUG_HEADERS_GUIDE.md` - guía completa paso a paso
- `DEBUGGING_SUMMARY.md` - resumen técnico de cambios

## ❓ Preguntas Frecuentes

**P: ¿Qué significa "Token is missing"?**
R: El middleware `@token_required` no encontró Authorization header. Verifica que sí llega del frontend.

**P: ¿Por qué hace OPTIONS request antes del GET?**
R: CORS preflight. Es normal. Si falla, el GET ni se envía.

**P: ¿Debo hacer logout/login?**
R: Sí, para asegurar que hay un token válido en localStorage.

**P: ¿Puedo comentar los logs?**
R: Mejor no hasta resolver el problema. Son útiles para ver qué está pasando.

**P: ¿Dónde está mi token?**
R: En localStorage. Desde consola: `localStorage.getItem('token')`

---

**Ahora:** Sigue los pasos arriba y reporta qué ves en cada caso.
