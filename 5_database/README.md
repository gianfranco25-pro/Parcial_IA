# 🗄️ Base de Datos - Clothing AI Classifier

Sistema de gestión de base de datos para el clasificador de prendas con IA, incluyendo control de usuarios por roles, inventario, ventas y análisis.

## 📋 Índice

- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Estructura de la Base de Datos](#estructura-de-la-base-de-datos)
- [Usuarios de Prueba](#usuarios-de-prueba)
- [Uso](#uso)
- [Procedimientos Almacenados](#procedimientos-almacenados)
- [Vistas Disponibles](#vistas-disponibles)
- [Mantenimiento](#mantenimiento)

---

## 🔧 Requisitos

- **MySQL 8.0+** o **MariaDB 10.5+**
- Cliente MySQL (mysql-client, MySQL Workbench, DBeaver, etc.)
- Permisos de administrador en el servidor de base de datos

---

## 📥 Instalación

### Opción 1: Instalación Completa (Schema + Seeds)

```bash
# 1. Conectar a MySQL
mysql -u root -p

# 2. Ejecutar el schema (crea base de datos y estructura)
source C:\ClothingAI-Classifier\5_database\schema.sql

# 3. Ejecutar los seeds (inserta datos de prueba)
source C:\ClothingAI-Classifier\5_database\seeds.sql

# 4. Verificar instalación
USE clothing_ai_db;
SHOW TABLES;
```

### Opción 2: Solo Schema (Producción)

```bash
mysql -u root -p < C:\ClothingAI-Classifier\5_database\schema.sql
```

### Opción 3: Desde Windows PowerShell

```powershell
# Schema
Get-Content "C:\ClothingAI-Classifier\5_database\schema.sql" | mysql -u root -p

# Seeds
Get-Content "C:\ClothingAI-Classifier\5_database\seeds.sql" | mysql -u root -p
```

### Opción 4: Usando Docker (Recomendado para desarrollo)

```bash
# Ver archivo: 7_deployment/docker/docker-compose.yml
docker-compose up -d mysql

# Ejecutar scripts
docker exec -i mysql_container mysql -u root -p clothing_ai_db < schema.sql
docker exec -i mysql_container mysql -u root -p clothing_ai_db < seeds.sql
```

---

## 🏗️ Estructura de la Base de Datos

### Tablas Principales

| Tabla | Descripción | Rol Acceso |
|-------|-------------|------------|
| `users` | Usuarios del sistema con roles | Admin: CRUD, Seller: Read (perfil) |
| `analyses` | Resultados de análisis IA | Admin: CRUD |
| `inventory` | Inventario de prendas | Admin: CRUD, Seller: Read |
| `sales` | Registro de ventas | Admin: CRUD, Seller: Create/Read (propias) |
| `audit_log` | Auditoría de acciones | Admin: Read |
| `user_sessions` | Sesiones JWT activas | Sistema |
| `inventory_history` | Historial de cambios inventario | Admin: Read |

### Diagrama de Relaciones

```
┌─────────────┐
│    users    │
└──────┬──────┘
       │
       ├──────────┐
       │          │
       ▼          ▼
┌─────────┐  ┌──────┐
│analyses │  │sales │
└─────────┘  └───┬──┘
                 │
                 ▼
          ┌───────────┐
          │ inventory │
          └───────────┘
```

### Clases de Prendas

```python
CLOTHING_CLASSES = [
    'polera_unisex',       # Polera unisex
    'buzo_mujer_jogger',   # Buzo deportivo mujer
    'buzo_varon',          # Buzo casual hombre
    'buzo_mujer_palazzo'   # Buzo elegante mujer
]
```

---

## 👥 Usuarios de Prueba

### Credenciales por Defecto

**Contraseña para TODOS:** `password123`  
**Hash bcrypt:** `$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp.`

### Administradores

| Email | Nombre | Username | Teléfono |
|-------|--------|----------|----------|
| admin@clothingai.com | Carlos Administrador | admin | +56912345678 |
| maria@clothingai.com | María González | maria_admin | +56987654321 |

### Vendedores

| Email | Nombre | Username | Teléfono |
|-------|--------|----------|----------|
| juan@clothingai.com | Juan Pérez | juan_vendedor | +56911111111 |
| ana@clothingai.com | Ana Martínez | ana_vendedor | +56922222222 |
| pedro@clothingai.com | Pedro López | pedro_vendedor | +56933333333 |
| sofia@clothingai.com | Sofía Ramírez | sofia_vendedor | +56944444444 |

---

## 🚀 Uso

### Consultas Básicas

```sql
-- Ver todos los usuarios activos
SELECT id, username, email, role, is_active 
FROM users 
WHERE is_active = TRUE;

-- Ver inventario con alertas
SELECT * FROM inventory_alerts;

-- Ver ventas de hoy
SELECT 
    s.id,
    u.username AS vendedor,
    i.display_name AS producto,
    s.quantity,
    s.final_price,
    s.customer_name
FROM sales s
JOIN users u ON s.seller_id = u.id
JOIN inventory i ON s.product_class = i.class_name
WHERE DATE(s.sale_date) = CURDATE()
    AND s.is_cancelled = FALSE;

-- Ver últimos análisis IA
SELECT 
    a.id,
    u.username,
    a.predicted_class,
    a.confidence,
    a.created_at
FROM analyses a
JOIN users u ON a.user_id = u.id
ORDER BY a.created_at DESC
LIMIT 10;
```

### Operaciones Comunes

#### 1. Crear un nuevo usuario

```sql
INSERT INTO users (username, email, password_hash, role, first_name, last_name) 
VALUES ('nuevo_vendedor', 'nuevo@clothingai.com', '$2b$12$...', 'seller', 'Nuevo', 'Vendedor');
```

#### 2. Registrar una venta

```sql
-- Las ventas automáticamente reducen el inventario via TRIGGER
INSERT INTO sales (seller_id, product_class, quantity, unit_price, total_price, final_price, customer_name) 
VALUES (3, 'polera_unisex', 2, 25.00, 50.00, 50.00, 'Cliente Ejemplo');
```

#### 3. Ajustar inventario manualmente

```sql
-- Usar procedimiento almacenado
CALL adjust_inventory('polera_unisex', 50, 1, 'Nueva llegada de mercadería');
```

#### 4. Cancelar una venta

```sql
-- El inventario se restaura automáticamente via TRIGGER
UPDATE sales 
SET is_cancelled = TRUE, cancelled_at = NOW(), cancelled_by = 1 
WHERE id = 22;
```

#### 5. Ver estadísticas de ventas

```sql
-- Últimos 7 días
CALL get_sales_stats(DATE_SUB(CURDATE(), INTERVAL 7 DAY), CURDATE(), NULL);

-- Solo de un vendedor específico
CALL get_sales_stats(DATE_SUB(CURDATE(), INTERVAL 30 DAY), CURDATE(), 3);
```

---

## 📊 Procedimientos Almacenados

### `get_sales_stats(start_date, end_date, seller_id)`

Obtiene estadísticas de ventas en un período.

```sql
-- Ver ventas del último mes
CALL get_sales_stats(DATE_SUB(CURDATE(), INTERVAL 30 DAY), CURDATE(), NULL);

-- Ver ventas de un vendedor específico
CALL get_sales_stats(DATE_SUB(CURDATE(), INTERVAL 7 DAY), CURDATE(), 3);
```

### `adjust_inventory(product_class, quantity_change, user_id, reason)`

Ajusta el inventario manualmente y registra en el historial.

```sql
-- Agregar 100 unidades
CALL adjust_inventory('polera_unisex', 100, 1, 'Nueva compra de proveedor');

-- Quitar 5 unidades (inventario dañado)
CALL adjust_inventory('buzo_varon', -5, 1, 'Prendas con defectos');
```

### `cleanup_expired_sessions()`

Limpia sesiones expiradas (ejecutar periódicamente).

```sql
-- Limpiar sesiones viejas
CALL cleanup_expired_sessions();
```

---

## 📈 Vistas Disponibles

### `inventory_alerts`

Muestra el inventario con alertas de stock.

```sql
SELECT * FROM inventory_alerts WHERE stock_status IN ('LOW', 'OUT_OF_STOCK');
```

**Columnas:**
- `stock_status`: OK | WARNING | LOW | OUT_OF_STOCK | OVERSTOCK

### `sales_by_seller`

Ventas agrupadas por vendedor y fecha.

```sql
SELECT * FROM sales_by_seller 
WHERE sale_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
ORDER BY total_revenue DESC;
```

### `analysis_summary`

Resumen de análisis IA por clase y fecha.

```sql
SELECT * FROM analysis_summary 
WHERE analysis_date = CURDATE();
```

### `daily_sales_dashboard`

Dashboard de ventas diarias por producto.

```sql
SELECT * FROM daily_sales_dashboard 
WHERE sale_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
ORDER BY sale_date DESC, total_revenue DESC;
```

### `top_selling_products`

Productos más vendidos de todos los tiempos.

```sql
SELECT * FROM top_selling_products LIMIT 5;
```

---

## 🔐 Sistema de Roles y Permisos

### Rol: `admin`

**Permisos completos:**
- ✅ Análisis IA (crear, ver, eliminar)
- ✅ Gestión de inventario (CRUD)
- ✅ Ver todas las ventas
- ✅ Gestión de usuarios
- ✅ Acceso a reportes y estadísticas
- ✅ Auditoría de acciones

### Rol: `seller`

**Permisos limitados:**
- ✅ Registrar ventas propias
- ✅ Ver inventario (solo lectura)
- ✅ Ver sus propias ventas
- ✅ Editar su perfil
- ❌ NO puede hacer análisis IA
- ❌ NO puede modificar inventario
- ❌ NO puede ver ventas de otros vendedores

---

## 🛠️ Mantenimiento

### Backup de la Base de Datos

```bash
# Backup completo
mysqldump -u root -p clothing_ai_db > backup_$(date +%Y%m%d).sql

# Backup solo estructura
mysqldump -u root -p --no-data clothing_ai_db > backup_structure.sql

# Backup solo datos
mysqldump -u root -p --no-create-info clothing_ai_db > backup_data.sql
```

### Restaurar desde Backup

```bash
mysql -u root -p clothing_ai_db < backup_20241220.sql
```

### Limpiar Datos de Prueba

```sql
-- Limpiar solo las ventas y análisis (mantener usuarios e inventario)
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE sales;
TRUNCATE TABLE analyses;
TRUNCATE TABLE audit_log;
TRUNCATE TABLE user_sessions;
TRUNCATE TABLE inventory_history;
SET FOREIGN_KEY_CHECKS = 1;
```

### Optimizar Tablas

```sql
-- Optimizar todas las tablas
OPTIMIZE TABLE users, analyses, inventory, sales, audit_log, user_sessions, inventory_history;

-- Analizar tablas para mejorar queries
ANALYZE TABLE users, analyses, inventory, sales;
```

### Monitoreo de Rendimiento

```sql
-- Ver tamaño de las tablas
SELECT 
    TABLE_NAME,
    ROUND(((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024), 2) AS `Size (MB)`,
    TABLE_ROWS
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'clothing_ai_db'
ORDER BY (DATA_LENGTH + INDEX_LENGTH) DESC;

-- Ver queries lentas (habilitar slow query log)
SHOW VARIABLES LIKE 'slow_query_log';
```

### Programar Limpieza Automática

```sql
-- Crear evento para limpiar sesiones expiradas cada día
CREATE EVENT IF NOT EXISTS cleanup_sessions_daily
ON SCHEDULE EVERY 1 DAY
STARTS CURRENT_TIMESTAMP
DO CALL cleanup_expired_sessions();

-- Ver eventos programados
SHOW EVENTS;
```

---

## 🔍 Consultas Útiles para Desarrollo

### Ver toda la actividad reciente

```sql
SELECT 
    u.username,
    a.action,
    a.entity_type,
    a.created_at,
    a.details
FROM audit_log a
JOIN users u ON a.user_id = u.id
ORDER BY a.created_at DESC
LIMIT 20;
```

### Verificar integridad del inventario

```sql
-- Comparar inventario actual vs historial
SELECT 
    i.class_name,
    i.count AS current_count,
    (SELECT ih.count_after 
     FROM inventory_history ih 
     WHERE ih.inventory_id = i.id 
     ORDER BY ih.created_at DESC 
     LIMIT 1) AS last_recorded_count
FROM inventory i;
```

### Detectar anomalías en ventas

```sql
-- Ventas con descuentos mayores al 50%
SELECT * FROM sales 
WHERE discount_percent > 50 
    AND is_cancelled = FALSE;

-- Ventas sin información de cliente
SELECT * FROM sales 
WHERE customer_name IS NULL 
    AND customer_email IS NULL 
    AND is_cancelled = FALSE
ORDER BY final_price DESC;
```

---

## 📞 Soporte

Para problemas con la base de datos:

1. Verificar logs de MySQL: `SHOW ENGINE INNODB STATUS;`
2. Revisar permisos: `SHOW GRANTS FOR 'usuario'@'localhost';`
3. Verificar conexiones activas: `SHOW PROCESSLIST;`

---

## 📝 Notas Importantes

- **Contraseñas:** En producción, cambiar TODAS las contraseñas de prueba
- **Backups:** Configurar backups automáticos diarios
- **Índices:** Los índices ya están optimizados, no crear más a menos que sea necesario
- **Triggers:** Los triggers manejan inventario automáticamente, no modificar manualmente
- **UTF-8:** Toda la BD usa `utf8mb4` para soportar caracteres especiales y emojis

---

## 🔄 Versiones

- **v1.0** (2024-12-20): Versión inicial con sistema de roles completo
- Esquema: 7 tablas + 5 vistas + 3 triggers + 3 procedimientos almacenados

---

## 📜 Licencia

Este proyecto es parte de ClothingAI-Classifier. Ver archivo LICENSE en la raíz del proyecto.
