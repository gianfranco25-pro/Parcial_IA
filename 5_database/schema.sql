-- ============================================
-- CLOTHING AI CLASSIFIER - DATABASE SCHEMA
-- ============================================
-- Proyecto: Sistema de clasificación de prendas con IA
-- Roles: Admin (análisis IA + gestión) y Seller (ventas + consulta)
-- Base de datos: MySQL 8.0+
-- ============================================

-- Eliminar base de datos si existe (usar con precaución)
-- DROP DATABASE IF EXISTS clothing_ai_db;

-- Crear base de datos
CREATE DATABASE IF NOT EXISTS clothing_ai_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE clothing_ai_db;

-- ============================================
-- TABLA: users
-- Gestión de usuarios con sistema de roles
-- ============================================
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'seller') DEFAULT 'seller' NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    
    INDEX idx_email (email),
    INDEX idx_username (username),
    INDEX idx_role (role),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- TABLA: analyses
-- Resultados del análisis IA de prendas
-- Solo los ADMIN pueden crear análisis
-- ============================================
CREATE TABLE analyses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    image_path VARCHAR(255) NOT NULL,
    image_filename VARCHAR(255) NOT NULL,
    predicted_class ENUM('polera_unisex', 'buzo_mujer_jogger', 'buzo_varon', 'buzo_mujer_palazzo') NOT NULL,
    confidence FLOAT NOT NULL,
    all_predictions JSON,
    processing_time FLOAT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_predicted_class (predicted_class),
    INDEX idx_confidence (confidence),
    INDEX idx_created_at (created_at),
    
    CONSTRAINT chk_confidence CHECK (confidence >= 0 AND confidence <= 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- TABLA: inventory
-- Inventario de prendas por clase
-- ADMIN puede modificar, SELLER solo consulta
-- ============================================
CREATE TABLE inventory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    class_name ENUM('polera_unisex', 'buzo_mujer_jogger', 'buzo_varon', 'buzo_mujer_palazzo') UNIQUE NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    count INT DEFAULT 0,
    min_stock INT DEFAULT 10,
    max_stock INT DEFAULT 1000,
    unit_price DECIMAL(10,2) DEFAULT 0.00,
    description TEXT,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    updated_by INT,
    
    FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_class_name (class_name),
    INDEX idx_count (count),
    
    CONSTRAINT chk_count CHECK (count >= 0),
    CONSTRAINT chk_min_stock CHECK (min_stock >= 0),
    CONSTRAINT chk_max_stock CHECK (max_stock >= min_stock)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Inicializar inventario con las 4 clases de prendas
INSERT INTO inventory (class_name, display_name, count, min_stock, max_stock, unit_price, description) VALUES
    ('polera_unisex', 'Polera Unisex', 0, 10, 500, 25.00, 'Polera de algodón unisex, disponible en varios colores'),
    ('buzo_mujer_jogger', 'Buzo Mujer Jogger', 0, 10, 300, 75.00, 'Buzo deportivo para mujer estilo jogger'),
    ('buzo_varon', 'Buzo Varón', 0, 10, 300, 70.00, 'Buzo casual para hombre'),
    ('buzo_mujer_palazzo', 'Buzo Mujer Palazzo', 0, 10, 300, 85.00, 'Buzo elegante para mujer estilo palazzo');

-- ============================================
-- TABLA: sales
-- Registro de ventas por vendedores
-- SELLER registra ventas, ADMIN ve todo
-- ============================================
CREATE TABLE sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    seller_id INT NOT NULL,
    product_class ENUM('polera_unisex', 'buzo_mujer_jogger', 'buzo_varon', 'buzo_mujer_palazzo') NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    unit_price DECIMAL(10,2) NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    discount_percent DECIMAL(5,2) DEFAULT 0.00,
    final_price DECIMAL(10,2) NOT NULL,
    customer_name VARCHAR(100),
    customer_phone VARCHAR(20),
    customer_email VARCHAR(120),
    payment_method ENUM('cash', 'card', 'transfer', 'other') DEFAULT 'cash',
    notes TEXT,
    is_cancelled BOOLEAN DEFAULT FALSE,
    cancelled_at TIMESTAMP NULL,
    cancelled_by INT,
    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (seller_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (cancelled_by) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_seller_id (seller_id),
    INDEX idx_product_class (product_class),
    INDEX idx_sale_date (sale_date),
    INDEX idx_is_cancelled (is_cancelled),
    INDEX idx_payment_method (payment_method),
    
    CONSTRAINT chk_quantity CHECK (quantity > 0),
    CONSTRAINT chk_unit_price CHECK (unit_price >= 0),
    CONSTRAINT chk_total_price CHECK (total_price >= 0),
    CONSTRAINT chk_discount CHECK (discount_percent >= 0 AND discount_percent <= 100),
    CONSTRAINT chk_final_price CHECK (final_price >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- TABLA: audit_log
-- Registro de acciones de usuarios (auditoría)
-- ============================================
CREATE TABLE audit_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    action VARCHAR(50) NOT NULL,
    entity_type VARCHAR(50),
    entity_id INT,
    details JSON,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_action (action),
    INDEX idx_entity_type (entity_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- TABLA: user_sessions
-- Gestión de sesiones JWT (opcional pero recomendado)
-- ============================================
CREATE TABLE user_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    token_hash VARCHAR(255) NOT NULL UNIQUE,
    ip_address VARCHAR(45),
    user_agent TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_token_hash (token_hash),
    INDEX idx_expires_at (expires_at),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- TABLA: inventory_history
-- Historial de cambios en el inventario
-- ============================================
CREATE TABLE inventory_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    inventory_id INT NOT NULL,
    user_id INT NOT NULL,
    action ENUM('add', 'remove', 'adjust', 'sale', 'return') NOT NULL,
    quantity_change INT NOT NULL,
    count_before INT NOT NULL,
    count_after INT NOT NULL,
    reason VARCHAR(255),
    reference_type VARCHAR(50),
    reference_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (inventory_id) REFERENCES inventory(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_inventory_id (inventory_id),
    INDEX idx_user_id (user_id),
    INDEX idx_action (action),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- VISTAS: Para consultas optimizadas
-- ============================================

-- Vista: Ventas por vendedor con estadísticas
CREATE VIEW sales_by_seller AS
SELECT 
    u.id AS seller_id,
    u.username,
    u.first_name,
    u.last_name,
    COUNT(s.id) AS total_sales,
    SUM(s.quantity) AS total_items_sold,
    SUM(s.final_price) AS total_revenue,
    AVG(s.final_price) AS avg_sale_value,
    DATE(s.sale_date) AS sale_date
FROM users u
LEFT JOIN sales s ON u.id = s.seller_id AND s.is_cancelled = FALSE
WHERE u.role = 'seller' AND u.is_active = TRUE
GROUP BY u.id, u.username, u.first_name, u.last_name, DATE(s.sale_date);

-- Vista: Inventario con alertas de stock
CREATE VIEW inventory_alerts AS
SELECT 
    i.id,
    i.class_name,
    i.display_name,
    i.count,
    i.min_stock,
    i.max_stock,
    i.unit_price,
    CASE 
        WHEN i.count = 0 THEN 'OUT_OF_STOCK'
        WHEN i.count <= i.min_stock THEN 'LOW'
        WHEN i.count <= (i.min_stock * 1.5) THEN 'WARNING'
        WHEN i.count >= i.max_stock THEN 'OVERSTOCK'
        ELSE 'OK'
    END AS stock_status,
    i.last_updated
FROM inventory i;

-- Vista: Resumen de análisis por clase
CREATE VIEW analysis_summary AS
SELECT 
    predicted_class,
    COUNT(*) AS total_analyses,
    AVG(confidence) AS avg_confidence,
    MIN(confidence) AS min_confidence,
    MAX(confidence) AS max_confidence,
    DATE(created_at) AS analysis_date
FROM analyses
GROUP BY predicted_class, DATE(created_at);

-- Vista: Dashboard de ventas diarias
CREATE VIEW daily_sales_dashboard AS
SELECT 
    DATE(sale_date) AS sale_date,
    product_class,
    COUNT(*) AS total_transactions,
    SUM(quantity) AS total_items,
    SUM(final_price) AS total_revenue,
    AVG(final_price) AS avg_transaction_value
FROM sales
WHERE is_cancelled = FALSE
GROUP BY DATE(sale_date), product_class;

-- Vista: Productos más vendidos
CREATE VIEW top_selling_products AS
SELECT 
    s.product_class,
    i.display_name,
    COUNT(s.id) AS total_transactions,
    SUM(s.quantity) AS total_quantity_sold,
    SUM(s.final_price) AS total_revenue,
    AVG(s.final_price) AS avg_sale_price
FROM sales s
JOIN inventory i ON s.product_class = i.class_name
WHERE s.is_cancelled = FALSE
GROUP BY s.product_class, i.display_name
ORDER BY total_revenue DESC;

-- ============================================
-- TRIGGERS: Automatización de lógica de negocio
-- ============================================

-- Trigger: Actualizar inventario después de una venta
DELIMITER //
CREATE TRIGGER after_sale_insert
AFTER INSERT ON sales
FOR EACH ROW
BEGIN
    IF NEW.is_cancelled = FALSE THEN
        -- Reducir el inventario
        UPDATE inventory 
        SET count = count - NEW.quantity 
        WHERE class_name = NEW.product_class;
        
        -- Registrar en el historial
        INSERT INTO inventory_history (
            inventory_id, 
            user_id, 
            action, 
            quantity_change, 
            count_before, 
            count_after,
            reason,
            reference_type,
            reference_id
        )
        SELECT 
            i.id,
            NEW.seller_id,
            'sale',
            -NEW.quantity,
            i.count + NEW.quantity,
            i.count,
            CONCAT('Venta #', NEW.id),
            'sale',
            NEW.id
        FROM inventory i
        WHERE i.class_name = NEW.product_class;
    END IF;
END//
DELIMITER ;

-- Trigger: Restaurar inventario cuando se cancela una venta
DELIMITER //
CREATE TRIGGER after_sale_cancel
AFTER UPDATE ON sales
FOR EACH ROW
BEGIN
    IF OLD.is_cancelled = FALSE AND NEW.is_cancelled = TRUE THEN
        -- Restaurar el inventario
        UPDATE inventory 
        SET count = count + NEW.quantity 
        WHERE class_name = NEW.product_class;
        
        -- Registrar en el historial
        INSERT INTO inventory_history (
            inventory_id, 
            user_id, 
            action, 
            quantity_change, 
            count_before, 
            count_after,
            reason,
            reference_type,
            reference_id
        )
        SELECT 
            i.id,
            NEW.cancelled_by,
            'return',
            NEW.quantity,
            i.count - NEW.quantity,
            i.count,
            CONCAT('Cancelación venta #', NEW.id),
            'sale',
            NEW.id
        FROM inventory i
        WHERE i.class_name = NEW.product_class;
    END IF;
END//
DELIMITER ;

-- Trigger: Actualizar último login del usuario
DELIMITER //
CREATE TRIGGER after_session_create
AFTER INSERT ON user_sessions
FOR EACH ROW
BEGIN
    UPDATE users 
    SET last_login = CURRENT_TIMESTAMP 
    WHERE id = NEW.user_id;
END//
DELIMITER ;

-- ============================================
-- PROCEDIMIENTOS ALMACENADOS
-- ============================================

-- Procedimiento: Obtener estadísticas de ventas por período
DELIMITER //
CREATE PROCEDURE get_sales_stats(
    IN start_date DATE,
    IN end_date DATE,
    IN seller_id_param INT
)
BEGIN
    SELECT 
        DATE(sale_date) AS date,
        COUNT(*) AS total_sales,
        SUM(quantity) AS total_items,
        SUM(final_price) AS total_revenue,
        AVG(final_price) AS avg_sale_value
    FROM sales
    WHERE sale_date BETWEEN start_date AND end_date
        AND is_cancelled = FALSE
        AND (seller_id_param IS NULL OR seller_id = seller_id_param)
    GROUP BY DATE(sale_date)
    ORDER BY date DESC;
END//
DELIMITER ;

-- Procedimiento: Ajustar inventario manualmente
DELIMITER //
CREATE PROCEDURE adjust_inventory(
    IN product_class_param VARCHAR(50),
    IN quantity_change INT,
    IN user_id_param INT,
    IN reason_param VARCHAR(255)
)
BEGIN
    DECLARE current_count INT;
    DECLARE new_count INT;
    DECLARE inv_id INT;
    
    -- Obtener valores actuales
    SELECT id, count INTO inv_id, current_count
    FROM inventory
    WHERE class_name = product_class_param;
    
    -- Calcular nuevo valor
    SET new_count = current_count + quantity_change;
    
    -- Validar que no sea negativo
    IF new_count < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'El inventario no puede ser negativo';
    END IF;
    
    -- Actualizar inventario
    UPDATE inventory 
    SET count = new_count, updated_by = user_id_param
    WHERE class_name = product_class_param;
    
    -- Registrar en historial
    INSERT INTO inventory_history (
        inventory_id, 
        user_id, 
        action, 
        quantity_change, 
        count_before, 
        count_after,
        reason
    ) VALUES (
        inv_id,
        user_id_param,
        'adjust',
        quantity_change,
        current_count,
        new_count,
        reason_param
    );
END//
DELIMITER ;

-- Procedimiento: Limpiar sesiones expiradas
DELIMITER //
CREATE PROCEDURE cleanup_expired_sessions()
BEGIN
    DELETE FROM user_sessions 
    WHERE expires_at < CURRENT_TIMESTAMP 
        OR (is_active = FALSE AND last_activity < DATE_SUB(NOW(), INTERVAL 7 DAY));
END//
DELIMITER ;

-- ============================================
-- ÍNDICES ADICIONALES PARA RENDIMIENTO
-- ============================================

-- Índices compuestos para consultas frecuentes
CREATE INDEX idx_sales_seller_date ON sales(seller_id, sale_date);
CREATE INDEX idx_sales_product_date ON sales(product_class, sale_date);
CREATE INDEX idx_analyses_user_date ON analyses(user_id, created_at);
CREATE INDEX idx_audit_user_action ON audit_log(user_id, action, created_at);

-- ============================================
-- COMENTARIOS DE TABLAS (Documentación)
-- ============================================

ALTER TABLE users COMMENT = 'Usuarios del sistema con roles (admin/seller)';
ALTER TABLE analyses COMMENT = 'Resultados de análisis IA de prendas';
ALTER TABLE inventory COMMENT = 'Inventario de prendas por clase';
ALTER TABLE sales COMMENT = 'Registro de ventas realizadas por vendedores';
ALTER TABLE audit_log COMMENT = 'Registro de auditoría de acciones de usuarios';
ALTER TABLE user_sessions COMMENT = 'Sesiones activas de usuarios (JWT)';
ALTER TABLE inventory_history COMMENT = 'Historial de cambios en el inventario';

-- ============================================
-- FIN DEL SCHEMA
-- ============================================

-- Verificar creación de tablas
SELECT 
    TABLE_NAME, 
    TABLE_ROWS, 
    CREATE_TIME,
    TABLE_COMMENT
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'clothing_ai_db'
ORDER BY TABLE_NAME;
