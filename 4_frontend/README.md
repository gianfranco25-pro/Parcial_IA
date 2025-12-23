# 🎨 Frontend - ClothingAI Classifier

Frontend React para el sistema de clasificación automática de prendas con Inteligencia Artificial.

**Sistema**: InventarioIA - ClothingAI-Classifier  
**Última actualización**: Diciembre 2025  
**Estado**: ✅ Completado y funcional

## 🚀 Tecnologías

- **React 18.2** - Biblioteca UI
- **Vite 5.0** - Build tool y dev server rápido
- **React Router 6.20** - Enrutamiento SPA
- **TailwindCSS 3.3** - Framework CSS utility-first
- **Axios 1.6** - Cliente HTTP con interceptors
- **Recharts 2.10** - Gráficos y visualizaciones
- **date-fns 3.0** - Manejo de fechas
- **clsx 2.0** - Utilidad para clases CSS condicionales

## 📁 Estructura del Proyecto

```
4_frontend/
├── public/
│   └── (archivos estáticos)
├── src/
│   ├── assets/                    # Recursos visuales
│   │   ├── icons/                 # 22+ iconos SVG
│   │   │   ├── Total_Stock.svg
│   │   │   ├── Automatico.svg
│   │   │   ├── Alerta.svg
│   │   │   └── ...
│   │   └── images/                # 5+ imágenes SVG
│   │       ├── chica_polera_marron.svg
│   │       └── ...
│   │
│   ├── components/
│   │   ├── common/                # 10 componentes reutilizables
│   │   │   ├── Badge.jsx          # Etiquetas de estado con colores
│   │   │   ├── Button.jsx         # 6 variantes (primary, secondary, outline, etc.)
│   │   │   ├── Card.jsx           # Contenedor con header y content
│   │   │   ├── Input.jsx          # Input con label, error e icono
│   │   │   ├── Modal.jsx          # Diálogo modal con overlay
│   │   │   ├── ProgressBar.jsx    # Barra de progreso con porcentaje
│   │   │   ├── ProtectedRoute.jsx # HOC para protección de rutas
│   │   │   ├── Select.jsx         # Dropdown personalizado
│   │   │   ├── Slider.jsx         # Control deslizante (0-100%)
│   │   │   ├── Toggle.jsx         # Switch on/off
│   │   │   └── Loading.jsx        # Spinner de carga
│   │   │
│   │   └── layout/                # Componentes de estructura
│   │       ├── Header.jsx         # Header con notificaciones y perfil
│   │       ├── Layout.jsx         # Wrapper principal con Sidebar
│   │       └── Sidebar.jsx        # Menú lateral navegable
│   │
│   ├── context/                   # React Context API
│   │   ├── AuthContext.jsx        # Autenticación, usuario y token
│   │   └── ToastContext.jsx       # Sistema de notificaciones
│   │
│   ├── hooks/                     # Custom hooks
│   │   ├── useAuth.js             # Hook de autenticación
│   │   └── useToast.js            # Hook de notificaciones
│   │
│   ├── pages/                     # Páginas por rol
│   │   ├── LoginPage.jsx          # Página de inicio de sesión
│   │   ├── RegisterPage.jsx       # Registro de usuarios
│   │   ├── admin/                 # Páginas exclusivas de Admin
│   │   │   ├── Dashboard.jsx      # Dashboard con métricas y gráficos
│   │   │   ├── AnalyzePage.jsx    # Análisis IA con cámara/upload
│   │   │   └── UsersPage.jsx      # Gestión de usuarios
│   │   ├── seller/                # Páginas exclusivas de Seller
│   │   │   └── SalesPage.jsx      # Registro de ventas
│   │   └── shared/                # Páginas compartidas
│   │       ├── InventoryPage.jsx  # Inventario con filtros
│   │       └── HistoryPage.jsx    # Historial de análisis
│   │
│   ├── routes/                    # Configuración de rutas
│   │   └── AppRoutes.jsx          # Rutas con protección por rol
│   │
│   ├── services/                  # Servicios de API
│   │   ├── api.js                 # Cliente Axios base con interceptors
│   │   ├── authService.js         # Servicios de autenticación
│   │   ├── analysisService.js     # Servicios de análisis IA
│   │   ├── inventoryService.js    # Servicios de inventario
│   │   ├── salesService.js        # Servicios de ventas
│   │   └── userService.js         # Servicios de usuarios (admin)
│   │
│   ├── utils/                     # Utilidades
│   │   └── formatters.js          # Funciones de formato (fechas, números, etc.)
│   │
│   ├── App.jsx                    # Componente raíz con providers
│   ├── index.css                  # Estilos globales + Tailwind
│   └── main.jsx                   # Entry point de React
│
├── .gitignore
├── index.html                     # HTML base con Inter font
├── package.json                   # Dependencias y scripts
├── postcss.config.js              # Config de PostCSS
├── tailwind.config.js             # Tema personalizado morado
├── vite.config.js                 # Config de Vite + proxy
└── README.md                      # Este archivo
```

## 🎨 Diseño y UI

### Paleta de Colores

El diseño sigue las especificaciones de Figma con una paleta morada elegante:

| Color | Hex | Uso |
|-------|-----|-----|
| **Primary (Morado)** | #9333ea, #a855f7, #7e22ce | Botones principales, enlaces, highlights |
| **Success (Verde)** | #10B981 | Estados exitosos, badges AUTO |
| **Warning (Naranja)** | #F59E0B | Alertas, badges REVISIÓN, stock bajo |
| **Danger (Rojo)** | #EF4444 | Errores, estados críticos, botones eliminar |
| **Info (Azul)** | #3B82F6 | Información, tooltips |
| **Gray** | #6B7280, #9CA3AF, #D1D5DB | Textos secundarios, bordes, backgrounds |

### Tipografía

- **Font Family**: Inter (importada desde Google Fonts)
- **Pesos**: 400 (Regular), 500 (Medium), 600 (Semibold), 700 (Bold)

### Páginas Implementadas

#### 1. 🔑 **Login Page**
- Formulario centrado con logo
- Inputs con validación visual
- Botón de login con loading state
- Link a registro (si está habilitado)
- Diseño responsive y elegante

#### 2. 📊 **Dashboard** (Admin y Seller)
**Métricas principales** (4 cards):
- 🔵 **Total Stock**: Inventario total con icono de cubo azul
- 🟢 **Total Movimiento**: Movimientos recientes con icono stack verde
- 🟣 **% Automático**: Porcentaje de análisis automáticos con icono morado
- 🟠 **Registros Hoy**: Análisis del día con icono calendario naranja

**Gráfico de barras**:
- Últimos 7 días de registros
- Barras moradas (#9333ea) para análisis automáticos
- Barras moradas claras (#c4b5fd) para revisiones manuales
- Implementado con Recharts

**Panel de Alertas**:
- Lista de productos con stock bajo
- Icono de alerta amarillo
- Link directo a inventario
- Badge con cantidad crítica

#### 3. 🤖 **Analizar Prenda** (Solo Admin)
**Funcionalidades**:
- ✅ Subir imagen por file input (drag & drop)
- ✅ Captura directa con cámara web (botón alternativo)
- ✅ Preview de la imagen subida
- ✅ Análisis automático al cargar imagen

**Lógica crítica de confianza**:
```javascript
if (confidence < 90%) {
  // 🟠 REVISIÓN MANUAL
  - Badge naranja: "REVISIÓN"
  - Badge naranja: "Requiere revisión manual"
  - Dropdown: "Seleccionar tipo correcto" (4 opciones)
  - Botón: "Registrar en inventario" (habilitado solo con selección)
} else {
  // 🟢 AUTOMÁTICO
  - Badge verde: "AUTO"
  - Badge verde: "Clasificación automática"
  - Sin dropdown (el tipo ya está determinado)
  - Registro automático en inventario
  - Toast de éxito
}
```

**Barra de progreso**:
- Confianza < 90%: Color naranja (#F59E0B)
- Confianza ≥ 90%: Color verde (#10B981)
- Muestra porcentaje exacto

**Botón Reiniciar**:
- Limpia imagen, resultados y estado
- Permite nuevo análisis

#### 4. 📦 **Inventario** (Admin y Seller)
**Filtros**:
- 🔍 Búsqueda por tipo de prenda (con icono)
- 🔘 Toggle "Stock Bajo" para filtrar productos críticos

**Tabla "Stock por tipo y por talla"**:
| Tipo | S | M | L | Total | Estado |
|------|---|---|---|-------|--------|
| Polera Unisex | 45 | 67 | 32 | 144 | 🟢 OK |
| Buzo Jogger | 5 | 8 | 3 | 16 | 🔴 Bajo |

- Columnas de tallas: S, M, L con cantidades
- Columna Total con suma
- Badge de estado: 🟢 OK (stock normal) | 🔴 Bajo (≤ min_stock)

**Cards de estadísticas** (parte inferior):
- 📦 **Total unidades**: Suma de todo el inventario con icono cubo
- ⚠️ **Tipos con stock bajo**: Cantidad de productos críticos con icono alerta
- 📚 **Tipos de prendas**: Total de categorías con icono stack

**Edición** (Solo Admin):
- Click en fila para editar
- Inline editing de cantidades
- Botones Guardar / Cancelar

#### 5. 📜 **Historial** (Admin y Seller)
**Filtros avanzados**:
- 🔍 Búsqueda por ID o tipo (input con icono buscar)
- 📦 Dropdown de tipo de prenda (Todos | Polera | Buzo Jogger | etc.)
- 🏷️ Dropdown de estado (Todos | Automático ≥90% | Manual <90%)
- 🎚️ **Slider de confianza mínima** (0-100%, default 0%)
- 🧹 Botón "Limpiar" morado para resetear filtros

**Tabla de resultados**:
| 🖼️ | ID | Fecha | Tipo Predicho | Confianza | Tipo Final | Usuario |
|----|-----|-------|---------------|-----------|------------|---------|
| 📷 | #123 | 17 dic 2025, 18:55 | Polera Unisex | 🟢 █████░ 94% | Polera Unisex | admin |
| 📷 | #122 | 17 dic 2025, 17:30 | Buzo Jogger | 🟠 ████░░ 82% | [Buzo Palazzo](#) | admin |

- **Miniatura**: Imagen pequeña del análisis
- **ID**: Formato #123
- **Fecha**: Formateada con date-fns (dd MMM yyyy, HH:mm)
- **Tipo Predicho**: Resultado del modelo IA
- **Confianza**: Barra de progreso con color (verde ≥90%, naranja <90%)
- **Tipo Final**: Link morado si fue corregido manualmente, o "—" si automático
- **Usuario**: Username del analista

**Contador de resultados**:
- Muestra "(35 resultados)" dinámicamente

#### 6. ⚙️ **Configuración** (Solo Admin)
**Sección "Clasificación"** (icono escudo):
- 🎚️ **Slider de umbral de confianza** (0-100%, default 85%)
  - Muestra valor actual: "85%"
  - Texto explicativo: "Los análisis con confianza menor a este valor requerirán revisión manual"
- 🔘 **Toggle "Registro automático"**
  - ON: Análisis ≥ umbral se registran automáticamente
  - OFF: Todos requieren confirmación manual
- 🖼️ **Imagen decorativa**: chica_polera_rojo.svg
- 💾 **Botón "Guardar cambios"** (morado, con loading state)

**Sección "Gestión de usuarios"** (icono usuarios) - Solo Admin:
- ➕ **Botón "Agregar usuario"** (abre modal)
- 📋 **Tabla de usuarios**:
  - 👤 Avatar circular con iniciales y color aleatorio
  - 📝 Nombre completo + @username (en gris)
  - 📧 Email
  - 🏷️ Badge de rol: 🟣 Admin (morado) | ⚪ Operario (gris)
  - 🔧 Acciones: ✏️ Editar | 🗑️ Eliminar

**Modal de usuario**:
- Formulario con: username, email, password, first_name, last_name, phone, role
- Validación de campos
- Botones: Cancelar | Guardar

## 🔧 Instalación y Configuración

### Requisitos Previos

- **Node.js**: 16.x o superior
- **npm**: 8.x o superior
- **Backend**: API corriendo en `http://localhost:5000`

### Instalación Rápida

```bash
# 1. Navegar al directorio
cd 4_frontend

# 2. Instalar dependencias
npm install

# 3. Iniciar servidor de desarrollo
npm run dev
```

El frontend estará disponible en: **http://localhost:3000**

### Variables de Entorno (Opcional)

Crear archivo `.env` si necesitas configuración personalizada:

```env
VITE_API_URL=http://localhost:5000
```

### Configuración de Vite

El proxy está configurado en `vite.config.js`:

```javascript
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false,
      },
    },
  },
});
```

Esto permite que `/api/*` se redirija automáticamente al backend.

## 🚀 Scripts Disponibles

```bash
# Desarrollo (Hot Module Replacement)
npm run dev
# Abre en: http://localhost:3000

# Build para producción
npm run build
# Output en: dist/

# Preview del build de producción
npm run preview

# Linting con ESLint
npm run lint
```

### Build de Producción

```bash
# 1. Crear build optimizado
npm run build

# 2. Los archivos se generan en dist/ con:
#    - HTML minificado
#    - CSS con Tailwind purged
#    - JS con tree-shaking y minificación
#    - Assets optimizados

# 3. Deploy dist/ a tu servidor web
```

## 📡 Integración con API

### Arquitectura de Servicios

La comunicación con el backend está organizada en servicios modulares:

```
src/services/
├── api.js              # Cliente Axios base + interceptors
├── authService.js      # Autenticación y usuarios
├── analysisService.js  # Análisis IA
├── inventoryService.js # Gestión de inventario
├── salesService.js     # Registro de ventas
└── userService.js      # Administración de usuarios
```

### Cliente API Base (`api.js`)

```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
});

// Request interceptor: Agrega token JWT automáticamente
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor: Maneja errores 401 (Unauthorized)
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

### Endpoints Principales

#### 🔐 **Auth Service**
```javascript
authService.login(username, password)           // POST /api/auth/login
authService.logout()                            // POST /api/auth/logout
authService.getProfile()                        // GET /api/auth/profile
authService.updateProfile(data)                 // PUT /api/auth/profile
authService.register(userData)                  // POST /api/auth/register
```

#### 🤖 **Analysis Service**
```javascript
analysisService.analyze(imageFile, manualType)  // POST /api/analysis/analyze (multipart)
analysisService.getHistory(filters)             // GET /api/analysis/history?...
analysisService.getStatistics(days)             // GET /api/analysis/statistics?days=7
analysisService.getById(id)                     // GET /api/analysis/:id
```

#### 📦 **Inventory Service**
```javascript
inventoryService.getAll()                       // GET /api/inventory
inventoryService.getByType(type)                // GET /api/inventory/:type
inventoryService.update(id, data)               // PUT /api/inventory/:id
inventoryService.getAlerts()                    // GET /api/inventory/alerts
inventoryService.getStatistics()                // GET /api/inventory/statistics
```

#### 💰 **Sales Service**
```javascript
salesService.create(saleData)                   // POST /api/sales
salesService.getAll(filters)                    // GET /api/sales?...
salesService.getStatistics(filters)             // GET /api/sales/statistics?...
salesService.getById(id)                        // GET /api/sales/:id
```

#### 👥 **User Service** (Solo Admin)
```javascript
userService.getAll()                            // GET /api/admin/users
userService.create(userData)                    // POST /api/admin/users
userService.update(id, userData)                // PUT /api/admin/users/:id
userService.delete(id)                          // DELETE /api/admin/users/:id
```

### Ejemplo de Uso

```javascript
// En un componente React
import { useEffect, useState } from 'react';
import analysisService from '../services/analysisService';

function HistoryPage() {
  const [analyses, setAnalyses] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadHistory = async () => {
      try {
        const data = await analysisService.getHistory({
          limit: 50,
          minConfidence: 0.8
        });
        setAnalyses(data);
      } catch (error) {
        console.error('Error:', error);
      } finally {
        setLoading(false);
      }
    };
    
    loadHistory();
  }, []);

  // ...render
}
```

## 🔐 Sistema de Autenticación

### Flujo de Autenticación

1. **Login**: Usuario ingresa credenciales
2. **Backend valida**: Verifica username/password
3. **Token JWT**: Backend retorna token + datos de usuario
4. **LocalStorage**: Frontend guarda token
5. **Interceptor**: Axios agrega token a todas las requests
6. **AuthContext**: Provee estado global de autenticación

### AuthContext

El contexto de autenticación maneja el estado global:

```javascript
// src/context/AuthContext.jsx
const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [token, setToken] = useState(localStorage.getItem('token'));

  // Cargar perfil al iniciar
  useEffect(() => {
    if (token) {
      fetchProfile();
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (username, password) => {
    const response = await api.post('/auth/login', { username, password });
    const { token: newToken, user: userData } = response.data;
    
    localStorage.setItem('token', newToken);
    setToken(newToken);
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{
      user,
      token,
      loading,
      login,
      logout,
      isAuthenticated: !!user,
      isAdmin: user?.role === 'admin',
      isSeller: user?.role === 'seller',
    }}>
      {children}
    </AuthContext.Provider>
  );
};

// Hook personalizado
export const useAuth = () => useContext(AuthContext);
```

### Uso en Componentes

```javascript
import { useAuth } from '../context/AuthContext';

function MyComponent() {
  const { user, isAuthenticated, isAdmin, logout } = useAuth();

  if (!isAuthenticated) {
    return <Navigate to="/login" />;
  }

  return (
    <div>
      <p>Hola, {user.username}!</p>
      {isAdmin && <AdminPanel />}
      <button onClick={logout}>Cerrar sesión</button>
    </div>
  );
}
```

### Protected Routes

Las rutas están protegidas con `ProtectedRoute`:

```javascript
// src/components/common/ProtectedRoute.jsx
function ProtectedRoute({ children, requireAdmin = false }) {
  const { user, loading, isAdmin } = useAuth();

  if (loading) {
    return <Loading />;
  }

  if (!user) {
    return <Navigate to="/login" />;
  }

  if (requireAdmin && !isAdmin) {
    return <Navigate to="/dashboard" />;
  }

  return children;
}

// Uso en routes
<Route path="/admin/users" element={
  <ProtectedRoute requireAdmin>
    <UsersPage />
  </ProtectedRoute>
} />
```

### Roles y Permisos

| Funcionalidad | Admin | Seller |
|--------------|:-----:|:------:|
| Ver Dashboard | ✅ | ✅ |
| Analizar Prendas | ✅ | ❌ |
| Ver Inventario | ✅ | ✅ |
| Editar Inventario | ✅ | ❌ |
| Ver Historial | ✅ | ✅ |
| Registrar Ventas | ✅ | ✅ |
| Gestionar Usuarios | ✅ | ❌ |
| Configuración | ✅ | ❌ |

### LocalStorage

```javascript
// Token almacenado en localStorage
localStorage.setItem('token', jwtToken);
localStorage.getItem('token');
localStorage.removeItem('token');

// Formato del token JWT
// "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoxLCJ..."
```

### Manejo de Expiración

```javascript
// El interceptor detecta 401 Unauthorized
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expirado o inválido
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

## 🎯 Componentes Reutilizables

### Button Component

6 variantes con estados de loading y disabled:

```javascript
<Button variant="primary" onClick={handleClick}>
  Guardar
</Button>

// Variantes: primary, secondary, outline, danger, success, ghost
// Props: variant, size (sm, md, lg), loading, disabled, icon, onClick
```

### Card Component

Contenedor con header opcional:

```javascript
<Card 
  title="Stock Total"
  icon={<IconStock />}
  action={<Button variant="ghost">Ver más</Button>}
>
  <p>Contenido del card</p>
</Card>
```

### Input Component

Input con label, error y icono:

```javascript
<Input
  label="Email"
  type="email"
  value={email}
  onChange={(e) => setEmail(e.target.value)}
  icon={<IconMail />}
  error={errors.email}
  placeholder="usuario@ejemplo.com"
/>
```

### Badge Component

Etiquetas de estado con colores:

```javascript
<Badge variant="success">AUTO</Badge>
<Badge variant="warning">REVISIÓN</Badge>
<Badge variant="danger">Crítico</Badge>
<Badge variant="info">Información</Badge>

// Variantes: success, warning, danger, info, gray, primary
```

### ProgressBar Component

Barra de progreso con porcentaje:

```javascript
<ProgressBar 
  value={85} 
  max={100}
  color={value >= 90 ? 'success' : 'warning'}
  showLabel
/>
```

### Slider Component

Control deslizante:

```javascript
<Slider
  label="Umbral de confianza"
  value={threshold}
  onChange={setThreshold}
  min={0}
  max={100}
  step={1}
  showValue
  unit="%"
/>
```

### Toggle Component

Switch on/off:

```javascript
<Toggle
  label="Registro automático"
  checked={autoRegister}
  onChange={setAutoRegister}
  description="Los análisis con alta confianza se registrarán automáticamente"
/>
```

### Select Component

Dropdown personalizado:

```javascript
<Select
  label="Tipo de prenda"
  value={selectedType}
  onChange={setSelectedType}
  options={[
    { value: 'all', label: 'Todos' },
    { value: 'polera_unisex', label: 'Polera Unisex' },
    { value: 'buzo_mujer_jogger', label: 'Buzo Mujer Jogger' },
  ]}
/>
```

### Modal Component

Diálogo modal:

```javascript
<Modal
  isOpen={isOpen}
  onClose={handleClose}
  title="Agregar Usuario"
  size="lg"
>
  <form onSubmit={handleSubmit}>
    {/* Contenido del modal */}
  </form>
</Modal>
```

### Loading Component

Spinner de carga:

```javascript
<Loading size="lg" text="Cargando datos..." />

// Sizes: sm, md, lg, xl
```

## � Sistema de Notificaciones (Toast)

### ToastContext

Contexto para mostrar notificaciones temporales:

```javascript
// src/context/ToastContext.jsx
const ToastContext = createContext(null);

export const ToastProvider = ({ children }) => {
  const [toasts, setToasts] = useState([]);

  const showToast = (message, type = 'info') => {
    const id = Date.now();
    setToasts(prev => [...prev, { id, message, type }]);
    
    setTimeout(() => {
      setToasts(prev => prev.filter(toast => toast.id !== id));
    }, 3000);
  };

  return (
    <ToastContext.Provider value={{
      showSuccess: (msg) => showToast(msg, 'success'),
      showError: (msg) => showToast(msg, 'error'),
      showWarning: (msg) => showToast(msg, 'warning'),
      showInfo: (msg) => showToast(msg, 'info'),
    }}>
      {children}
      <ToastContainer toasts={toasts} />
    </ToastContext.Provider>
  );
};
```

### Uso

```javascript
import { useToast } from '../hooks/useToast';

function MyComponent() {
  const { showSuccess, showError, showWarning, showInfo } = useToast();

  const handleSave = async () => {
    try {
      await api.post('/data', data);
      showSuccess('Datos guardados correctamente');
    } catch (error) {
      showError('Error al guardar datos');
    }
  };

  return <button onClick={handleSave}>Guardar</button>;
}
```

### Tipos de Toast

| Tipo | Color | Icono | Uso |
|------|-------|-------|-----|
| **success** | Verde | ✓ | Operación exitosa |
| **error** | Rojo | ✗ | Error o fallo |
| **warning** | Naranja | ⚠ | Advertencia |
| **info** | Azul | ℹ | Información |

## 🎨 Estilos y TailwindCSS

### Configuración de Tailwind

```javascript
// tailwind.config.js
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#faf5ff',
          100: '#f3e8ff',
          200: '#e9d5ff',
          300: '#d8b4fe',
          400: '#c084fc',
          500: '#a855f7',
          600: '#9333ea',   // Color principal
          700: '#7e22ce',
          800: '#6b21a8',
          900: '#581c87',
          950: '#3b0764',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
```

### Clases Globales Personalizadas

```css
/* src/index.css */
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer components {
  /* Scrollbar personalizado */
  .custom-scrollbar::-webkit-scrollbar {
    width: 8px;
    height: 8px;
  }
  
  .custom-scrollbar::-webkit-scrollbar-track {
    @apply bg-gray-100 rounded;
  }
  
  .custom-scrollbar::-webkit-scrollbar-thumb {
    @apply bg-gray-300 rounded hover:bg-gray-400;
  }

  /* Slider personalizado */
  .slider-thumb::-webkit-slider-thumb {
    @apply appearance-none w-5 h-5 bg-primary-600 rounded-full cursor-pointer;
  }
}
```

### Convenciones de Estilo

- **Spacing**: Usar escala de Tailwind (4, 8, 12, 16, 20, 24, etc.)
- **Colores**: Usar paleta primary para elementos interactivos
- **Bordes**: `rounded-lg` para cards, `rounded-md` para inputs
- **Sombras**: `shadow-sm` para cards, `shadow-md` para modales
- **Hover**: Agregar estados hover con `hover:` prefix

### Responsive Design

```javascript
// Mobile-first approach
<div className="
  px-4           // padding horizontal en móvil
  md:px-6        // padding en tablet
  lg:px-8        // padding en desktop
  grid grid-cols-1   // 1 columna en móvil
  md:grid-cols-2     // 2 columnas en tablet
  lg:grid-cols-4     // 4 columnas en desktop
">
  {/* Contenido */}
</div>
```

Breakpoints:
- `sm`: 640px
- `md`: 768px
- `lg`: 1024px
- `xl`: 1280px
- `2xl`: 1536px

## 📝 Flujo de Trabajo Completo

### 1️⃣ Flujo de Login

```mermaid
Usuario → LoginPage → authService.login() → Backend valida
→ Token JWT recibido → localStorage.setItem('token')
→ AuthContext actualizado → Redirect a Dashboard
```

```javascript
// LoginPage.jsx
const handleLogin = async (e) => {
  e.preventDefault();
  try {
    await login(username, password);
    navigate('/dashboard');
    showSuccess('Bienvenido');
  } catch (error) {
    showError('Credenciales incorrectas');
  }
};
```

### 2️⃣ Flujo de Análisis de Prenda

```mermaid
Admin selecciona imagen → AnalyzePage
→ analysisService.analyze(file) → POST /api/analysis/analyze
→ Backend carga modelo IA → Predicción (clase + confianza)
→ Frontend recibe resultado

Si confianza >= 90%:
  → Badge verde "AUTO"
  → Registro automático en inventario
  → Toast de éxito
  
Si confianza < 90%:
  → Badge naranja "REVISIÓN"
  → Dropdown de selección manual
  → Usuario selecciona tipo correcto
  → Botón "Registrar" habilitado
  → POST con manual_type
  → Inventario actualizado
```

```javascript
// AnalyzePage.jsx
const handleAnalyze = async (file) => {
  setLoading(true);
  try {
    const result = await analysisService.analyze(file);
    setResult(result);
    
    if (result.confidence >= 0.90) {
      // Automático
      showSuccess('Prenda clasificada automáticamente');
    } else {
      // Requiere revisión
      setNeedsReview(true);
    }
  } catch (error) {
    showError('Error al analizar imagen');
  } finally {
    setLoading(false);
  }
};
```

### 3️⃣ Flujo de Actualización de Inventario

```mermaid
Usuario navega a Inventario → inventoryService.getAll()
→ GET /api/inventory → Backend consulta BD
→ Tabla renderizada con datos

Admin hace click en fila → Modo edición
→ Inputs editables → Usuario modifica cantidades
→ Click en "Guardar" → inventoryService.update(id, data)
→ PUT /api/inventory/:id → Backend actualiza
→ Toast de éxito → Tabla se recarga
```

### 4️⃣ Flujo de Dashboard

```javascript
// Dashboard.jsx
useEffect(() => {
  const loadDashboard = async () => {
    const [inventory, analyses, alerts] = await Promise.all([
      inventoryService.getAll(),
      analysisService.getHistory({ limit: 1000 }),
      inventoryService.getAlerts(),
    ]);

    // Calcular métricas
    const totalStock = inventory.reduce((sum, item) => sum + item.count, 0);
    const todayAnalyses = analyses.filter(isToday).length;
    const autoPercentage = calculateAutoPercentage(analyses);

    setStats({ totalStock, todayAnalyses, autoPercentage });
    setAlerts(alerts);
  };

  loadDashboard();
}, []);
```

### 5️⃣ Flujo de Protección de Rutas

```mermaid
Usuario accede a ruta → ProtectedRoute verifica auth
→ Si no autenticado: Redirect /login
→ Si autenticado pero no admin: Redirect /dashboard
→ Si todo OK: Renderiza componente
```

```javascript
// AppRoutes.jsx
<Route path="/admin/analyze" element={
  <ProtectedRoute requireAdmin>
    <AnalyzePage />
  </ProtectedRoute>
} />
```

## 🔄 Lógica de Confianza (Crítico)

Esta es la lógica más importante del sistema:

### Regla de Negocio

```javascript
const CONFIDENCE_THRESHOLD = 0.90; // 90%

if (confidence >= CONFIDENCE_THRESHOLD) {
  // ✅ AUTOMÁTICO
  // - El modelo tiene alta confianza
  // - Se registra automáticamente en inventario
  // - No requiere intervención humana
} else {
  // ⚠️ REVISIÓN MANUAL
  // - El modelo no está seguro
  // - Requiere confirmación del usuario
  // - Usuario debe seleccionar tipo correcto
}
```

### Implementación en AnalyzePage

```javascript
const AnalyzePage = () => {
  const [result, setResult] = useState(null);
  const [manualType, setManualType] = useState('');
  const [registered, setRegistered] = useState(false);

  const handleAnalyze = async (file) => {
    const response = await analysisService.analyze(file);
    setResult(response);
    
    if (response.confidence >= 0.90) {
      // Automático: Registro inmediato
      setRegistered(true);
      showSuccess(`Prenda registrada automáticamente: ${response.predicted_class}`);
    }
  };

  const handleManualRegister = async () => {
    if (!manualType) {
      showError('Selecciona el tipo correcto');
      return;
    }
    
    await analysisService.analyze(file, manualType);
    setRegistered(true);
    showSuccess('Prenda registrada con corrección manual');
  };

  return (
    <div>
      {result && (
        <>
          {/* Badge de estado */}
          {result.confidence >= 0.90 ? (
            <Badge variant="success">AUTO</Badge>
          ) : (
            <Badge variant="warning">REVISIÓN</Badge>
          )}

          {/* Barra de confianza */}
          <ProgressBar
            value={result.confidence * 100}
            color={result.confidence >= 0.90 ? 'success' : 'warning'}
          />

          {/* Dropdown de corrección (solo si < 90%) */}
          {result.confidence < 0.90 && !registered && (
            <Select
              label="Seleccionar tipo correcto"
              value={manualType}
              onChange={setManualType}
              options={clothingTypes}
            />
          )}

          {/* Botón de registro manual */}
          {result.confidence < 0.90 && !registered && (
            <Button 
              onClick={handleManualRegister}
              disabled={!manualType}
            >
              Registrar en inventario
            </Button>
          )}
        </>
      )}
    </div>
  );
};
```

### Casos de Uso

| Confianza | Estado | Badge | Acción | Color Barra |
|-----------|--------|-------|--------|-------------|
| 95% | Automático | 🟢 AUTO | Registro inmediato | Verde |
| 92% | Automático | 🟢 AUTO | Registro inmediato | Verde |
| 89% | Revisión | 🟠 REVISIÓN | Requiere selección | Naranja |
| 75% | Revisión | 🟠 REVISIÓN | Requiere selección | Naranja |
| 60% | Revisión | 🟠 REVISIÓN | Requiere selección | Naranja |

### Flujo Visual

```
[Upload Imagen]
      ↓
[Análisis IA...]
      ↓
┌─────────────────┐
│ Confianza: 94%  │
│ █████████░ 🟢   │  <- Verde porque >= 90%
│ Badge: AUTO     │
│ "Polera Unisex" │
│ ✅ Registrado   │
└─────────────────┘

vs.

┌─────────────────┐
│ Confianza: 82%  │
│ ████████░░ 🟠   │  <- Naranja porque < 90%
│ Badge: REVISIÓN │
│ "Buzo Jogger"   │
│ ⚠️ Requiere     │
│   selección:    │
│   [Dropdown▼]   │
│   [Registrar]   │
└─────────────────┘
```

## 📦 Dependencias Completas

```json
{
  "name": "inventarioia-frontend",
  "version": "1.0.0",
  "type": "module",
  
  "dependencies": {
    "react": "^18.2.0",           // Biblioteca UI principal
    "react-dom": "^18.2.0",       // Renderizado en DOM
    "react-router-dom": "^6.20.1", // Enrutamiento SPA
    "axios": "^1.6.2",            // Cliente HTTP
    "recharts": "^2.10.3",        // Gráficos (Dashboard)
    "date-fns": "^3.0.0",         // Formato de fechas
    "clsx": "^2.0.0"              // Clases CSS condicionales
  },
  
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.1",  // Plugin React para Vite
    "vite": "^5.0.8",                  // Build tool
    "eslint": "^8.55.0",               // Linter
    "eslint-plugin-react": "^7.33.2",
    "eslint-plugin-react-hooks": "^4.6.0",
    "autoprefixer": "^10.4.16",        // PostCSS plugin
    "postcss": "^8.4.32",              // CSS processor
    "tailwindcss": "^3.3.6"            // Framework CSS
  }
}
```

### Detalles de Dependencias Clave

#### React 18.2
- Concurrent features
- Automatic batching
- Transitions API
- Suspense mejorado

#### React Router 6.20
- Rutas anidadas con `<Route>`
- Navegación con `<Link>` y `useNavigate()`
- Hooks: `useParams()`, `useLocation()`, `useSearchParams()`
- Protected routes con HOC

#### Axios 1.6
- Interceptors para request/response
- Cancelación de requests
- Manejo automático de JSON
- Soporte de FormData (multipart)

#### Recharts 2.10
- `<BarChart>` para gráfico de Dashboard
- `<LineChart>` para tendencias
- Responsive y animado
- Tooltips personalizados

#### TailwindCSS 3.3
- Utility-first CSS
- JIT compiler
- Dark mode support (futuro)
- Custom theme configuration

#### date-fns 3.0
- `format()`: Formatear fechas
- `parseISO()`: Parsear ISO strings
- `isToday()`, `isYesterday()`
- Tree-shakeable (solo importa lo que usas)

## 🌐 URLs y Puertos

| Servicio | URL | Puerto |
|----------|-----|--------|
| **Frontend (Dev)** | http://localhost:3000 | 3000 |
| **Backend API** | http://localhost:5000 | 5000 |
| **API Proxy** | /api → http://localhost:5000/api | - |
| **MySQL** | localhost | 3306 |

### Configuración de Desarrollo

```javascript
// vite.config.js - Proxy configuration
export default {
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false,
      },
    },
  },
};
```

Esto permite que:
- Frontend: `axios.get('/api/inventory')` 
- Se traduce a: `http://localhost:5000/api/inventory`
- Sin problemas de CORS

## 🚀 Despliegue en Producción

### Build

```bash
npm run build
```

Genera:
```
dist/
├── assets/
│   ├── index-[hash].js      # JavaScript minificado + tree-shaking
│   ├── index-[hash].css     # CSS con Tailwind purged
│   └── *.svg                # Assets optimizados
└── index.html               # HTML con links a assets
```

### Servidor Web (Nginx)

```nginx
server {
    listen 80;
    server_name tudominio.com;
    root /var/www/frontend/dist;

    # Frontend SPA
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Proxy al backend
    location /api {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Variables de Entorno (Producción)

```env
VITE_API_URL=https://api.tudominio.com
VITE_APP_NAME="InventarioIA"
```

Acceso en código:
```javascript
const apiUrl = import.meta.env.VITE_API_URL;
```

## ✅ Checklist del Proyecto

### ✅ Configuración
- [x] Vite configurado con React
- [x] TailwindCSS instalado y configurado
- [x] React Router configurado
- [x] Proxy a backend en vite.config.js
- [x] ESLint configurado
- [x] Alias `@` para imports

### ✅ Autenticación
- [x] AuthContext con login/logout
- [x] LocalStorage para token JWT
- [x] Interceptor de Axios para Authorization header
- [x] Protected routes con redirect
- [x] Manejo de expiración de token
- [x] LoginPage con formulario

### ✅ Layout
- [x] Layout wrapper con Sidebar + Header
- [x] Sidebar con navegación por rol
- [x] Header con perfil y notificaciones
- [x] Responsive design

### ✅ Componentes Reutilizables
- [x] Button (6 variantes)
- [x] Card con header
- [x] Input con label y error
- [x] Select dropdown
- [x] Badge (6 colores)
- [x] ProgressBar con colores
- [x] Slider con valor
- [x] Toggle switch
- [x] Modal dialog
- [x] Loading spinner

### ✅ Páginas
- [x] LoginPage
- [x] Dashboard (Admin + Seller)
- [x] AnalyzePage (Admin) con cámara/upload
- [x] InventoryPage con filtros y edición
- [x] HistoryPage con filtros avanzados
- [x] UsersPage (Admin) con CRUD
- [x] SalesPage (Seller)

### ✅ Servicios API
- [x] authService (login, logout, profile)
- [x] analysisService (analyze, history, stats)
- [x] inventoryService (CRUD, alerts)
- [x] salesService (create, list)
- [x] userService (admin CRUD)

### ✅ Funcionalidades
- [x] Análisis IA con lógica de confianza <90% / ≥90%
- [x] Upload de imágenes (drag & drop)
- [x] Captura con cámara web
- [x] Gráfico de barras (Recharts)
- [x] Toast notifications
- [x] Filtros avanzados en Historial
- [x] Edición inline de inventario
- [x] Gestión de usuarios (admin)
- [x] Sistema de alertas de stock bajo

### ✅ Estilos
- [x] Tema morado personalizado
- [x] Font Inter de Google
- [x] Scrollbar personalizado
- [x] Hover states
- [x] Loading states
- [x] Error states
- [x] Responsive breakpoints

### ✅ Optimizaciones
- [x] Code splitting con React.lazy (futuro)
- [x] Tree shaking con Vite
- [x] CSS purging con Tailwind
- [x] Asset optimization
- [x] Cache de requests (futuro)

## 🚧 Mejoras Futuras

### Testing
- [ ] Tests unitarios con Vitest
- [ ] Tests de componentes con React Testing Library
- [ ] Tests E2E con Playwright o Cypress
- [ ] Coverage mínimo del 80%

### Funcionalidades
- [ ] Dark mode con toggle
- [ ] Internacionalización (i18n) español/inglés
- [ ] PWA support (offline mode)
- [ ] Notificaciones push
- [ ] Export de datos (CSV, Excel, PDF)
- [ ] Filtros avanzados guardados en localStorage
- [ ] Paginación server-side
- [ ] Búsqueda con debounce
- [ ] Drag & drop en upload mejorado

### Optimización
- [ ] Code splitting con React.lazy
- [ ] Memoization con useMemo/useCallback
- [ ] Virtual scrolling para tablas grandes
- [ ] Service Worker para cache
- [ ] Image lazy loading
- [ ] Compression de assets

### UX/UI
- [ ] Skeleton loaders
- [ ] Animaciones con Framer Motion
- [ ] Tooltips con Tippy.js
- [ ] Shortcuts de teclado
- [ ] Breadcrumbs de navegación
- [ ] Tour guiado para nuevos usuarios

### DevOps
- [ ] CI/CD con GitHub Actions
- [ ] Docker Compose para desarrollo
- [ ] Linting pre-commit con Husky
- [ ] Automatic versioning
- [ ] Monitoring con Sentry

## 🐛 Troubleshooting

### Error: "Cannot find module"
```bash
# Reinstalar dependencias
rm -rf node_modules package-lock.json
npm install
```

### Error: "Port 3000 already in use"
```bash
# Cambiar puerto en vite.config.js
server: { port: 3001 }
```

### Error: "401 Unauthorized"
```bash
# Verificar que el token esté presente
console.log(localStorage.getItem('token'));

# Verificar interceptor de Axios
console.log(axios.defaults.headers.common['Authorization']);
```

### Problema: Estilos de Tailwind no se aplican
```bash
# Verificar que tailwind.config.js tenga content correcto
content: ['./index.html', './src/**/*.{js,jsx}']

# Rebuild
npm run build
```

### Problema: Imágenes no se cargan
```bash
# Verificar que estén en src/assets/
# Importar correctamente:
import Logo from '@/assets/logo.svg';
```

## 📚 Recursos y Referencias

### Documentación
- [React Docs](https://react.dev/)
- [Vite Guide](https://vitejs.dev/guide/)
- [TailwindCSS Docs](https://tailwindcss.com/docs)
- [React Router Docs](https://reactrouter.com/)
- [Axios Docs](https://axios-http.com/)
- [Recharts Examples](https://recharts.org/en-US/examples)

### Herramientas
- [Figma](https://figma.com) - Diseño UI/UX
- [VS Code](https://code.visualstudio.com/) - Editor recomendado
- [React DevTools](https://react.dev/learn/react-developer-tools) - Debug
- [TailwindCSS IntelliSense](https://marketplace.visualstudio.com/items?itemName=bradlc.vscode-tailwindcss) - Extension VS Code

### Extensiones VS Code Recomendadas
```json
{
  "recommendations": [
    "dbaeumer.vscode-eslint",
    "bradlc.vscode-tailwindcss",
    "dsznajder.es7-react-js-snippets",
    "esbenp.prettier-vscode"
  ]
}
```

## 👥 Contribución

Este proyecto es parte del sistema ClothingAI-Classifier desarrollado para gestión de inventario con IA.

### Estructura de Commits
```
feat: Agregar página de análisis
fix: Corregir bug en login
docs: Actualizar README
style: Mejorar estilos del dashboard
refactor: Reorganizar servicios API
test: Agregar tests de componentes
```

---

## 📄 Licencia

Ver archivo `LICENSE` en la raíz del proyecto.

---

**Desarrollado con ❤️ para ClothingAI-Classifier**  
**Diciembre 2025**
