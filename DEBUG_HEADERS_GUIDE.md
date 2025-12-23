# 🔍 Guía de Debugging - Problema de Authorization Header

## Problema Actual
El Authorization header se agrega en el frontend (axios request interceptor) pero **NO llega al servidor Flask**. Esto causa errores 401 en todos los endpoints protegidos.

## Arquitectura del Flujo
```
Frontend (localhost:3001)
  ↓
localStorage.token ← guardado después del login
  ↓
axios request interceptor (api.js) ← agrega Authorization header
  ↓
HTTP REQUEST con headers
  ↓
CORS preflight (OPTIONS request)
  ↓
Backend (localhost:5000)
  ↓
Flask before_request middleware ← logs qué headers recibe
  ↓
Authorization header ???  ← SE PIERDE EN EL CAMINO
```

## Pasos para Debugging

### Paso 1: Verificar que el Frontend tiene el Token
1. Abre el navegador y ve a `http://localhost:3001/admin`
2. Abre la consola (F12)
3. Ejecuta en la consola:
   ```javascript
   localStorage.getItem('token')
   ```
4. Deberías ver un token JWT que empieza con `eyJ...`

**Si no hay token:**
- El login no funcionó
- Revisa los logs de login en la consola
- Intenta hacer login nuevamente

**Si hay token:**
- Continúa al Paso 2

### Paso 2: Verificar que el Componente Debug se Carga
1. En el AdminDashboard deberías ver un componente amarillo al inicio que dice "🔍 DIAGNÓSTICO DE HEADERS"
2. Si NO lo ves:
   - Verifica que `DebugHeaders.jsx` está importado en AdminDashboard.jsx
   - Verifica que está en el JSX del return
   - Recarga la página (Ctrl+F5)

### Paso 3: Test 1 - Verificar Headers en el Debug Endpoint
1. Haz click en el botón "Test /debug/headers" en el componente debug
2. Mira la consola del navegador (F12)
3. Deberías ver logs como:
   ```
   🔍 INICIANDO DIAGNÓSTICO DE REQUEST...
   
   Paso 1: Verificar localStorage
   Token en localStorage: eyJhbGciOiJIUzI1NiIs...
   
   Paso 2: Crear config manual
   ✅ Authorization header agregado manualmente
   testConfig.headers: {Content-Type: 'application/json', Authorization: 'Bearer eyJ...'}
   
   Paso 3: Intentar GET request a /debug/headers
   📤 REQUEST INTERCEPTOR: GET /debug/headers
     localStorage.token: eyJhbGciOiJIUzI1NiIs...
     ✅ Authorization header AGREGADO al config
     config.headers.Authorization = Bearer eyJhbGciOiJIUzI1NiIs...
   ```

4. Mira los logs del servidor (terminal donde corre `npm run dev`)
5. Deberías ver algo como:
   ```
   ================================================================================
   📨 REQUEST HEADERS LOG
   ================================================================================
      Method: OPTIONS
      Path: /api/debug/headers
      Origin: http://localhost:3001
      Remote Address: 127.0.0.1
      
      📋 Todos los headers:
         ...
         Authorization: ??? ← AQUÍ ESTÁ EL PROBLEMA
         ...
   ```

### Paso 4: Revisar la Respuesta del Debug Endpoint
1. El componente debug debería mostrar la respuesta en una caja gris
2. Busca en el JSON la sección `authorization`:
   ```json
   {
     "authorization": {
       "present": true/false,  ← CRITICAL: Esto debe ser TRUE
       "value": "Bearer eyJ...",
       "full_value": "Bearer eyJ..."
     },
     "headers": {
       ...
     }
   }
   ```

**Si `"present": false`:**
- El header no llegó al servidor
- Ver Paso 5

**Si `"present": true`:**
- El header SÍ llega al servidor
- El problema está en la validación del token
- Ver Paso 6

### Paso 5: Investigar Dónde se Pierde el Header
Si el header NO está llegando al servidor:

1. **Abre Chrome DevTools Network Tab (F12)**
2. En el componente debug, haz click en "Test /debug/headers"
3. Mira las requests en la Network tab:
   - Deberías ver una request OPTIONS (CORS preflight)
   - Deberías ver una request GET (el request real)

4. **Click en la request OPTIONS:**
   - Tab "Headers"
   - Scroll down a "Request Headers"
   - Deberías ver: `Authorization: Bearer eyJ...`
   - Si NO está, el problema es de CORS preflight

5. **Click en la request GET:**
   - Tab "Headers"
   - Scroll down a "Request Headers"
   - Deberías ver: `Authorization: Bearer eyJ...`
   - Si NO está, el problema es de construcción del request en axios

**Casos:**
- Authorization NO en OPTIONS pero SÍ en GET: Problema de CORS preflight → necesita solución de backend
- Authorization NO en OPTIONS ni en GET: Problema de axios interceptor → revisar api.js
- Authorization SÍ en ambos pero servidor dice NO: Problema de Flask-CORS → revisar app.py

### Paso 6: Si el Header Llega Pero Falla la Validación
Si el header SÍ llega al servidor pero aún da 401:

1. Abre los logs del servidor
2. Busca mensajes de JWT decode errors
3. Verifica que:
   - El secret key en backend (`config.py`) es el mismo que genera el token
   - El token no está expirado
   - El formato del token es correcto

## Checklist de Solución
- [ ] Token existe en localStorage
- [ ] Token comienza con `eyJ...` (formato JWT válido)
- [ ] Request interceptor agrega Authorization header
- [ ] Header aparece en Network tab (Chrome DevTools)
- [ ] Header llega al servidor (Flask logs muestran Authorization)
- [ ] Endpoint retorna datos sin 401

## Archivos Clave
- **Frontend:**
  - `4_frontend/src/services/api.js` ← Request/response interceptors
  - `4_frontend/src/context/AuthContext.jsx` ← Login y token storage
  - `4_frontend/src/components/DebugHeaders.jsx` ← Componente de debug
  - `4_frontend/src/pages/admin/AdminDashboard.jsx` ← Dónde se muestra el debug

- **Backend:**
  - `3_backend/app.py` ← CORS config, before_request middleware, /api/debug/headers endpoint
  - `3_backend/middleware/auth_middleware.py` ← token_required decorator
  - `3_backend/config.py` ← JWT secret key

## Comandos Útiles

### Frontend
```bash
cd 4_frontend
npm run dev
# Luego abre http://localhost:3001 en navegador
```

### Backend
```bash
cd 3_backend
# Activar venv si está en Windows:
# venv\Scripts\activate
# O en PowerShell: .\venv\Scripts\Activate.ps1

python -m flask run --debug
# O si está configurado con dotenv:
# flask run --debug
```

## Próximos Pasos Después de Resolver

1. Una vez confirmado que el header llega correctamente:
   - Desactiva el componente DebugHeaders en AdminDashboard.jsx
   - Limpia los logs verbosos de api.js
   - Prueba el flujo completo de login → inventory → analysis

2. Implementa manejo de errores 401 adecuado:
   - Auto-logout cuando recibe 401
   - Redirigir a login
   - Mostrar mensaje al usuario

3. Implementa refresh token si es necesario

## Soporte
Si sigue fallando:
1. Comparte los logs de Console (Frontend) + Servidor (Backend)
2. Incluye una screenshot del Network tab
3. Indica si el Authorization header aparece en Network tab o no
