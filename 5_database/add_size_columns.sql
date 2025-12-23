-- ===================================================================
-- SQL para agregar columnas de tallas al inventario
-- Ejecutar estos comandos en MySQL Workbench uno por uno
-- ===================================================================

USE clothing_ai_db;

-- Paso 1: Agregar las columnas de tallas (S, M, L, XL)
ALTER TABLE inventory 
  ADD COLUMN count_s INT DEFAULT 0 NOT NULL,
  ADD COLUMN count_m INT DEFAULT 0 NOT NULL,
  ADD COLUMN count_l INT DEFAULT 0 NOT NULL,
  ADD COLUMN count_xl INT DEFAULT 0 NOT NULL;

-- Paso 2: Agregar la columna total calculada automáticamente
ALTER TABLE inventory 
  ADD COLUMN count_total INT GENERATED ALWAYS AS (count_s + count_m + count_l + count_xl) STORED;

-- Paso 3: Agregar columna de talla en la tabla de ventas
ALTER TABLE sales 
  ADD COLUMN size ENUM('S', 'M', 'L', 'XL') DEFAULT NULL;

-- Paso 4: Verificar que las columnas se crearon correctamente
SHOW COLUMNS FROM inventory;
SHOW COLUMNS FROM sales;
