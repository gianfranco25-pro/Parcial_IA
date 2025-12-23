# 📡 Ejemplos de API - ClothingAI-Classifier

## 🔧 Setup

```powershell
# Variable base
$BASE_URL = "http://localhost:5000"
```

## 1️⃣ Health Check & Info

### Ver información del API
```powershell
curl "$BASE_URL/" | ConvertFrom-Json | ConvertTo-Json -Depth 10
```

### Health check
```powershell
curl "$BASE_URL/health" | ConvertFrom-Json
```

### Ver configuración pública
```powershell
curl "$BASE_URL/api/config" | ConvertFrom-Json
```

## 2️⃣ Autenticación

### Registrar usuario Admin
```powershell
$registerData = @{
    username = "admin1"
    email = "admin@test.com"
    password = "Admin123!"
    role = "admin"
    first_name = "Juan"
    last_name = "Pérez"
} | ConvertTo-Json

curl -X POST "$BASE_URL/api/auth/register" `
    -H "Content-Type: application/json" `
    -Body $registerData
```

### Registrar usuario Seller
```powershell
$registerData = @{
    username = "seller1"
    email = "seller@test.com"
    password = "Seller123!"
    role = "seller"
    first_name = "María"
    last_name = "González"
} | ConvertTo-Json

curl -X POST "$BASE_URL/api/auth/register" `
    -H "Content-Type: application/json" `
    -Body $registerData
```

### Login
```powershell
$loginData = @{
    username = "admin1"
    password = "Admin123!"
} | ConvertTo-Json

$response = curl -X POST "$BASE_URL/api/auth/login" `
    -H "Content-Type: application/json" `
    -Body $loginData | ConvertFrom-Json

# Guardar token
$TOKEN = $response.token
Write-Host "Token: $TOKEN"
```

### Ver perfil
```powershell
curl "$BASE_URL/api/auth/profile" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Actualizar perfil
```powershell
$updateData = @{
    first_name = "Juan Carlos"
    phone = "+56912345678"
} | ConvertTo-Json

curl -X PUT "$BASE_URL/api/auth/profile" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $updateData
```

### Cambiar contraseña
```powershell
$passwordData = @{
    old_password = "Admin123!"
    new_password = "NewAdmin123!"
} | ConvertTo-Json

curl -X POST "$BASE_URL/api/auth/change-password" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $passwordData
```

## 3️⃣ Inventario

### Ver todo el inventario
```powershell
curl "$BASE_URL/api/inventory/" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver resumen con alertas
```powershell
curl "$BASE_URL/api/inventory/summary" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver producto específico
```powershell
curl "$BASE_URL/api/inventory/polera_unisex" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Agregar stock (Admin)
```powershell
$addStockData = @{
    quantity = 50
    reason = "Restock mensual"
} | ConvertTo-Json

curl -X POST "$BASE_URL/api/inventory/polera_unisex/add" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $addStockData
```

### Quitar stock (Admin)
```powershell
$removeStockData = @{
    quantity = 5
    reason = "Productos dañados"
} | ConvertTo-Json

curl -X POST "$BASE_URL/api/inventory/polera_unisex/remove" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $removeStockData
```

### Establecer cantidad exacta (Admin)
```powershell
$setStockData = @{
    count = 100
    reason = "Inventario físico"
} | ConvertTo-Json

curl -X PUT "$BASE_URL/api/inventory/polera_unisex/set" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $setStockData
```

### Actualizar precio (Admin)
```powershell
$priceData = @{
    unit_price = 15000
} | ConvertTo-Json

curl -X PUT "$BASE_URL/api/inventory/polera_unisex/price" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $priceData
```

### Ver alertas de stock bajo
```powershell
curl "$BASE_URL/api/inventory/alerts" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver historial de cambios
```powershell
curl "$BASE_URL/api/inventory/history?limit=20" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

## 4️⃣ Ventas

### Registrar venta
```powershell
$saleData = @{
    product_class = "polera_unisex"
    quantity = 2
    unit_price = 15000
    discount_percent = 10
    customer_name = "Carlos Rodríguez"
    customer_phone = "+56987654321"
    customer_email = "carlos@email.com"
    payment_method = "card"
    notes = "Cliente frecuente"
} | ConvertTo-Json

curl -X POST "$BASE_URL/api/sales/" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $saleData | ConvertFrom-Json
```

### Ver ventas
```powershell
curl "$BASE_URL/api/sales/?limit=20" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver ventas de hoy
```powershell
curl "$BASE_URL/api/sales/today" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver venta específica
```powershell
$saleId = 1
curl "$BASE_URL/api/sales/$saleId" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Cancelar venta (Admin)
```powershell
$cancelData = @{
    reason = "Cliente solicitó devolución"
} | ConvertTo-Json

curl -X PUT "$BASE_URL/api/sales/$saleId/cancel" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $cancelData
```

### Ver estadísticas de ventas
```powershell
curl "$BASE_URL/api/sales/statistics?days=30" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver top vendedores (Admin)
```powershell
curl "$BASE_URL/api/sales/top-sellers?limit=10&days=30" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver productos más vendidos
```powershell
curl "$BASE_URL/api/sales/best-products?limit=10" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

## 5️⃣ Análisis con IA (Admin)

### Analizar imagen
```powershell
# Preparar archivo
$imagePath = "C:\path\to\image.jpg"

# Crear form data
$form = @{
    file = Get-Item -Path $imagePath
    update_inventory = "true"
}

# Enviar
Invoke-RestMethod -Uri "$BASE_URL/api/analysis/analyze" `
    -Method Post `
    -Headers @{ "Authorization" = "Bearer $TOKEN" } `
    -Form $form
```

### Ver historial de análisis
```powershell
curl "$BASE_URL/api/analysis/history?limit=20" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver mi historial
```powershell
curl "$BASE_URL/api/analysis/my-history" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver análisis específico
```powershell
$analysisId = 1
curl "$BASE_URL/api/analysis/$analysisId" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Eliminar análisis (Admin)
```powershell
curl -X DELETE "$BASE_URL/api/analysis/$analysisId" `
    -H "Authorization: Bearer $TOKEN"
```

### Ver estadísticas de análisis
```powershell
curl "$BASE_URL/api/analysis/statistics?days=30" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

## 6️⃣ Usuarios (Admin)

### Listar usuarios
```powershell
curl "$BASE_URL/api/users/?limit=50" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Filtrar por rol
```powershell
curl "$BASE_URL/api/users/?role=seller" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver usuario específico
```powershell
$userId = 1
curl "$BASE_URL/api/users/$userId" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Actualizar usuario
```powershell
$updateUserData = @{
    first_name = "María José"
    role = "admin"
    is_active = $true
} | ConvertTo-Json

curl -X PUT "$BASE_URL/api/users/$userId" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $updateUserData
```

### Activar/Desactivar usuario
```powershell
curl -X PUT "$BASE_URL/api/users/$userId/toggle-status" `
    -H "Authorization: Bearer $TOKEN"
```

### Resetear contraseña de usuario
```powershell
$resetData = @{
    new_password = "NewPass123!"
} | ConvertTo-Json

curl -X POST "$BASE_URL/api/users/$userId/reset-password" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $resetData
```

### Eliminar usuario
```powershell
curl -X DELETE "$BASE_URL/api/users/$userId" `
    -H "Authorization: Bearer $TOKEN"
```

## 7️⃣ Admin Dashboard

### Dashboard completo
```powershell
curl "$BASE_URL/api/admin/dashboard" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Reporte de ventas
```powershell
$startDate = "2024-01-01"
$endDate = "2024-12-31"

curl "$BASE_URL/api/admin/reports/sales?start_date=$startDate&end_date=$endDate" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Reporte de inventario
```powershell
curl "$BASE_URL/api/admin/reports/inventory" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Reporte de análisis
```powershell
curl "$BASE_URL/api/admin/reports/analysis?days=30" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Ver audit log
```powershell
curl "$BASE_URL/api/admin/audit-log?limit=50" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Filtrar audit log por usuario
```powershell
curl "$BASE_URL/api/admin/audit-log?user_id=1&limit=50" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

### Info del sistema
```powershell
curl "$BASE_URL/api/admin/system-info" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json
```

## 🔄 Scripts Completos

### Script: Setup inicial
```powershell
# setup.ps1
$BASE_URL = "http://localhost:5000"

# 1. Verificar que el servidor está corriendo
Write-Host "Verificando servidor..." -ForegroundColor Cyan
$health = curl "$BASE_URL/health" | ConvertFrom-Json
Write-Host "✅ Servidor OK" -ForegroundColor Green

# 2. Registrar admin
Write-Host "`nRegistrando admin..." -ForegroundColor Cyan
$adminData = @{
    username = "admin"
    email = "admin@clothingai.com"
    password = "Admin123!"
    role = "admin"
    first_name = "Admin"
    last_name = "Principal"
} | ConvertTo-Json

curl -X POST "$BASE_URL/api/auth/register" `
    -H "Content-Type: application/json" `
    -Body $adminData

# 3. Login
Write-Host "`nLogin..." -ForegroundColor Cyan
$loginData = @{
    username = "admin"
    password = "Admin123!"
} | ConvertTo-Json

$response = curl -X POST "$BASE_URL/api/auth/login" `
    -H "Content-Type: application/json" `
    -Body $loginData | ConvertFrom-Json

$TOKEN = $response.token
Write-Host "✅ Token obtenido" -ForegroundColor Green

# 4. Ver inventario
Write-Host "`nInventario:" -ForegroundColor Cyan
curl "$BASE_URL/api/inventory/summary" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json

Write-Host "`n✅ Setup completado!" -ForegroundColor Green
```

### Script: Test completo
```powershell
# test-api.ps1
$BASE_URL = "http://localhost:5000"

# Obtener token (asume que admin existe)
$loginData = @{
    username = "admin"
    password = "Admin123!"
} | ConvertTo-Json

$TOKEN = (curl -X POST "$BASE_URL/api/auth/login" `
    -H "Content-Type: application/json" `
    -Body $loginData | ConvertFrom-Json).token

# Test 1: Inventario
Write-Host "Test 1: Inventario" -ForegroundColor Yellow
curl "$BASE_URL/api/inventory/" -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json

# Test 2: Venta
Write-Host "`nTest 2: Registrar venta" -ForegroundColor Yellow
$saleData = @{
    product_class = "polera_unisex"
    quantity = 1
    unit_price = 15000
    payment_method = "cash"
} | ConvertTo-Json

curl -X POST "$BASE_URL/api/sales/" `
    -H "Authorization: Bearer $TOKEN" `
    -H "Content-Type: application/json" `
    -Body $saleData | ConvertFrom-Json

# Test 3: Estadísticas
Write-Host "`nTest 3: Estadísticas" -ForegroundColor Yellow
curl "$BASE_URL/api/sales/statistics" `
    -H "Authorization: Bearer $TOKEN" | ConvertFrom-Json

Write-Host "`n✅ Tests completados!" -ForegroundColor Green
```

---

**💡 Tips:**

1. Guarda el TOKEN en una variable para reutilizarlo
2. Usa `| ConvertFrom-Json` para ver la respuesta formateada
3. Usa `-X` para especificar el método HTTP
4. Usa `-H` para headers
5. Usa `-Body` para datos JSON

**📚 Más información:** Ver `README.md` y `QUICK_START.md`
