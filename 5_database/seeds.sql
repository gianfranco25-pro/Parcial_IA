-- ============================================
-- CLOTHING AI CLASSIFIER - SEED DATA
-- ============================================
-- Datos de prueba para desarrollo y testing
-- ============================================

USE clothing_ai_db;

-- ============================================
-- LIMPIAR DATOS EXISTENTES (solo para desarrollo)
-- ============================================
SET FOREIGN_KEY_CHECKS = 0;

TRUNCATE TABLE inventory_history;
TRUNCATE TABLE audit_log;
TRUNCATE TABLE user_sessions;
TRUNCATE TABLE sales;
TRUNCATE TABLE analyses;
-- No truncar inventory porque tiene datos iniciales del schema
TRUNCATE TABLE users;

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================
-- USUARIOS DE PRUEBA
-- ============================================
-- Nota: Las contraseñas deben ser hasheadas en la aplicación
-- Estas son contraseñas de ejemplo para testing (bcrypt)
-- Password para todos: "password123"
-- Hash bcrypt: $2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp.

INSERT INTO users (username, email, password_hash, role, first_name, last_name, phone, is_active) VALUES
-- ADMINISTRADORES
('admin', 'admin@clothingai.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp.', 'admin', 'Carlos', 'Administrador', '+56912345678', TRUE),
('maria_admin', 'maria@clothingai.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp.', 'admin', 'María', 'González', '+56987654321', TRUE),

-- VENDEDORES
('juan_vendedor', 'juan@clothingai.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp.', 'seller', 'Juan', 'Pérez', '+56911111111', TRUE),
('ana_vendedor', 'ana@clothingai.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp.', 'seller', 'Ana', 'Martínez', '+56922222222', TRUE),
('pedro_vendedor', 'pedro@clothingai.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp.', 'seller', 'Pedro', 'López', '+56933333333', TRUE),
('sofia_vendedor', 'sofia@clothingai.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp.', 'seller', 'Sofía', 'Ramírez', '+56944444444', TRUE),

-- VENDEDOR INACTIVO (para testing)
('inactive_seller', 'inactive@clothingai.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqJw5EZWp.', 'seller', 'Usuario', 'Inactivo', '+56955555555', FALSE);

-- ============================================
-- ACTUALIZAR INVENTARIO INICIAL
-- ============================================
-- Ya se insertaron las 4 clases en el schema.sql, solo actualizamos cantidades

UPDATE inventory SET 
    count = 150,
    min_stock = 15,
    max_stock = 500,
    unit_price = 25.00,
    updated_by = 1
WHERE class_name = 'polera_unisex';

UPDATE inventory SET 
    count = 80,
    min_stock = 10,
    max_stock = 300,
    unit_price = 75.00,
    updated_by = 1
WHERE class_name = 'buzo_mujer_jogger';

UPDATE inventory SET 
    count = 95,
    min_stock = 12,
    max_stock = 300,
    unit_price = 70.00,
    updated_by = 1
WHERE class_name = 'buzo_varon';

UPDATE inventory SET 
    count = 65,
    min_stock = 10,
    max_stock = 300,
    unit_price = 85.00,
    updated_by = 1
WHERE class_name = 'buzo_mujer_palazzo';

-- ============================================
-- ANÁLISIS DE EJEMPLO (hechos por admin)
-- ============================================
INSERT INTO analyses (user_id, image_path, image_filename, predicted_class, confidence, all_predictions, processing_time, notes, created_at) VALUES
-- Análisis del admin (user_id = 1)
(1, 'uploads/2024/12/polera_001.jpg', 'polera_001.jpg', 'polera_unisex', 0.95, 
    '{"polera_unisex": 0.95, "buzo_mujer_jogger": 0.03, "buzo_varon": 0.01, "buzo_mujer_palazzo": 0.01}', 
    1.23, 'Alta confianza, imagen clara', DATE_SUB(NOW(), INTERVAL 5 DAY)),

(1, 'uploads/2024/12/buzo_jogger_001.jpg', 'buzo_jogger_001.jpg', 'buzo_mujer_jogger', 0.92, 
    '{"buzo_mujer_jogger": 0.92, "buzo_mujer_palazzo": 0.05, "polera_unisex": 0.02, "buzo_varon": 0.01}', 
    1.15, NULL, DATE_SUB(NOW(), INTERVAL 4 DAY)),

(1, 'uploads/2024/12/buzo_varon_001.jpg', 'buzo_varon_001.jpg', 'buzo_varon', 0.89, 
    '{"buzo_varon": 0.89, "buzo_mujer_jogger": 0.08, "polera_unisex": 0.02, "buzo_mujer_palazzo": 0.01}', 
    1.45, 'Imagen con algo de sombra', DATE_SUB(NOW(), INTERVAL 3 DAY)),

(1, 'uploads/2024/12/buzo_palazzo_001.jpg', 'buzo_palazzo_001.jpg', 'buzo_mujer_palazzo', 0.94, 
    '{"buzo_mujer_palazzo": 0.94, "buzo_mujer_jogger": 0.04, "buzo_varon": 0.01, "polera_unisex": 0.01}', 
    1.33, NULL, DATE_SUB(NOW(), INTERVAL 3 DAY)),

(1, 'uploads/2024/12/polera_002.jpg', 'polera_002.jpg', 'polera_unisex', 0.97, 
    '{"polera_unisex": 0.97, "buzo_varon": 0.02, "buzo_mujer_jogger": 0.01, "buzo_mujer_palazzo": 0.00}', 
    1.18, 'Excelente calidad de imagen', DATE_SUB(NOW(), INTERVAL 2 DAY)),

-- Análisis de maria_admin (user_id = 2)
(2, 'uploads/2024/12/buzo_jogger_002.jpg', 'buzo_jogger_002.jpg', 'buzo_mujer_jogger', 0.88, 
    '{"buzo_mujer_jogger": 0.88, "buzo_mujer_palazzo": 0.07, "buzo_varon": 0.03, "polera_unisex": 0.02}', 
    1.52, 'Buena predicción', DATE_SUB(NOW(), INTERVAL 2 DAY)),

(2, 'uploads/2024/12/polera_003.jpg', 'polera_003.jpg', 'polera_unisex', 0.91, 
    '{"polera_unisex": 0.91, "buzo_varon": 0.05, "buzo_mujer_jogger": 0.03, "buzo_mujer_palazzo": 0.01}', 
    1.29, NULL, DATE_SUB(NOW(), INTERVAL 1 DAY)),

(1, 'uploads/2024/12/buzo_varon_002.jpg', 'buzo_varon_002.jpg', 'buzo_varon', 0.93, 
    '{"buzo_varon": 0.93, "polera_unisex": 0.04, "buzo_mujer_jogger": 0.02, "buzo_mujer_palazzo": 0.01}', 
    1.38, 'Análisis rápido', DATE_SUB(NOW(), INTERVAL 1 DAY)),

(2, 'uploads/2024/12/buzo_palazzo_002.jpg', 'buzo_palazzo_002.jpg', 'buzo_mujer_palazzo', 0.90, 
    '{"buzo_mujer_palazzo": 0.90, "buzo_mujer_jogger": 0.06, "buzo_varon": 0.03, "polera_unisex": 0.01}', 
    1.41, NULL, NOW()),

(1, 'uploads/2024/12/polera_004.jpg', 'polera_004.jpg', 'polera_unisex', 0.96, 
    '{"polera_unisex": 0.96, "buzo_varon": 0.03, "buzo_mujer_jogger": 0.01, "buzo_mujer_palazzo": 0.00}', 
    1.21, 'Última prueba de hoy', NOW());

-- ============================================
-- VENTAS DE EJEMPLO
-- ============================================
-- Ventas de hace 7 días
INSERT INTO sales (seller_id, product_class, quantity, unit_price, total_price, discount_percent, final_price, customer_name, customer_phone, payment_method, notes, sale_date) VALUES
-- Ventas de juan_vendedor (user_id = 3)
(3, 'polera_unisex', 3, 25.00, 75.00, 0, 75.00, 'Cliente A', '+56900000001', 'cash', 'Venta rápida', DATE_SUB(NOW(), INTERVAL 7 DAY)),
(3, 'buzo_varon', 1, 70.00, 70.00, 10, 63.00, 'Cliente B', '+56900000002', 'card', 'Descuento por apertura', DATE_SUB(NOW(), INTERVAL 7 DAY)),

-- Ventas de hace 6 días
(4, 'buzo_mujer_jogger', 2, 75.00, 150.00, 0, 150.00, 'María Silva', '+56900000003', 'transfer', NULL, DATE_SUB(NOW(), INTERVAL 6 DAY)),
(3, 'polera_unisex', 5, 25.00, 125.00, 5, 118.75, 'Tienda XYZ', '+56900000004', 'card', 'Compra mayorista', DATE_SUB(NOW(), INTERVAL 6 DAY)),

-- Ventas de hace 5 días
(4, 'buzo_mujer_palazzo', 1, 85.00, 85.00, 0, 85.00, 'Carla Fuentes', '+56900000005', 'cash', NULL, DATE_SUB(NOW(), INTERVAL 5 DAY)),
(5, 'polera_unisex', 2, 25.00, 50.00, 0, 50.00, 'Pedro Torres', '+56900000006', 'cash', NULL, DATE_SUB(NOW(), INTERVAL 5 DAY)),
(3, 'buzo_varon', 2, 70.00, 140.00, 0, 140.00, NULL, NULL, 'card', 'Sin datos cliente', DATE_SUB(NOW(), INTERVAL 5 DAY)),

-- Ventas de hace 4 días
(6, 'buzo_mujer_jogger', 1, 75.00, 75.00, 0, 75.00, 'Laura Mendoza', '+56900000007', 'cash', NULL, DATE_SUB(NOW(), INTERVAL 4 DAY)),
(4, 'polera_unisex', 4, 25.00, 100.00, 0, 100.00, 'Gimnasio Fit', '+56900000008', 'transfer', 'Pedido corporativo', DATE_SUB(NOW(), INTERVAL 4 DAY)),

-- Ventas de hace 3 días
(3, 'buzo_mujer_palazzo', 2, 85.00, 170.00, 15, 144.50, 'Andrea Castro', '+56900000009', 'card', 'Cliente frecuente', DATE_SUB(NOW(), INTERVAL 3 DAY)),
(5, 'buzo_varon', 1, 70.00, 70.00, 0, 70.00, 'Roberto Díaz', '+56900000010', 'cash', NULL, DATE_SUB(NOW(), INTERVAL 3 DAY)),
(6, 'polera_unisex', 3, 25.00, 75.00, 0, 75.00, NULL, NULL, 'cash', NULL, DATE_SUB(NOW(), INTERVAL 3 DAY)),

-- Ventas de hace 2 días
(4, 'buzo_mujer_jogger', 3, 75.00, 225.00, 0, 225.00, 'Boutique Style', '+56900000011', 'transfer', 'Pedido especial', DATE_SUB(NOW(), INTERVAL 2 DAY)),
(3, 'polera_unisex', 6, 25.00, 150.00, 10, 135.00, 'Colegio ABC', '+56900000012', 'card', 'Uniformes deportivos', DATE_SUB(NOW(), INTERVAL 2 DAY)),
(5, 'buzo_mujer_palazzo', 1, 85.00, 85.00, 0, 85.00, 'Valentina Rojas', '+56900000013', 'cash', NULL, DATE_SUB(NOW(), INTERVAL 2 DAY)),

-- Ventas de ayer
(6, 'buzo_varon', 2, 70.00, 140.00, 0, 140.00, 'Sebastián Vargas', '+56900000014', 'card', NULL, DATE_SUB(NOW(), INTERVAL 1 DAY)),
(4, 'polera_unisex', 2, 25.00, 50.00, 0, 50.00, 'Camila Ortiz', '+56900000015', 'cash', NULL, DATE_SUB(NOW(), INTERVAL 1 DAY)),
(3, 'buzo_mujer_jogger', 1, 75.00, 75.00, 5, 71.25, 'Fernanda Soto', '+56900000016', 'transfer', 'Descuento cumpleaños', DATE_SUB(NOW(), INTERVAL 1 DAY)),
(5, 'buzo_mujer_palazzo', 2, 85.00, 170.00, 0, 170.00, 'Diana Flores', '+56900000017', 'card', NULL, DATE_SUB(NOW(), INTERVAL 1 DAY)),

-- Ventas de hoy
(3, 'polera_unisex', 1, 25.00, 25.00, 0, 25.00, 'Ricardo Paz', '+56900000018', 'cash', 'Primera venta del día', DATE_SUB(NOW(), INTERVAL 2 HOUR)),
(4, 'buzo_varon', 3, 70.00, 210.00, 0, 210.00, 'Empresa Tech', '+56900000019', 'transfer', 'Pedido corporativo', DATE_SUB(NOW(), INTERVAL 1 HOUR)),
(6, 'buzo_mujer_jogger', 2, 75.00, 150.00, 0, 150.00, 'Paola Herrera', '+56900000020', 'card', NULL, DATE_SUB(NOW(), INTERVAL 30 MINUTE)),

-- Una venta cancelada (para testing)
(3, 'polera_unisex', 2, 25.00, 50.00, 0, 50.00, 'Venta Cancelada', '+56900000021', 'cash', 'Cliente cambió de opinión', DATE_SUB(NOW(), INTERVAL 3 DAY));

-- Marcar la última venta como cancelada
UPDATE sales SET 
    is_cancelled = TRUE, 
    cancelled_at = DATE_SUB(NOW(), INTERVAL 2 DAY),
    cancelled_by = 1
WHERE id = LAST_INSERT_ID();

-- ============================================
-- REGISTROS DE AUDITORÍA
-- ============================================
INSERT INTO audit_log (user_id, action, entity_type, entity_id, details, ip_address, created_at) VALUES
-- Logins
(1, 'login', 'user', 1, '{"success": true}', '192.168.1.100', DATE_SUB(NOW(), INTERVAL 7 DAY)),
(3, 'login', 'user', 3, '{"success": true}', '192.168.1.101', DATE_SUB(NOW(), INTERVAL 7 DAY)),
(4, 'login', 'user', 4, '{"success": true}', '192.168.1.102', DATE_SUB(NOW(), INTERVAL 6 DAY)),

-- Análisis realizados
(1, 'create', 'analysis', 1, '{"predicted_class": "polera_unisex", "confidence": 0.95}', '192.168.1.100', DATE_SUB(NOW(), INTERVAL 5 DAY)),
(1, 'create', 'analysis', 2, '{"predicted_class": "buzo_mujer_jogger", "confidence": 0.92}', '192.168.1.100', DATE_SUB(NOW(), INTERVAL 4 DAY)),

-- Ajustes de inventario
(1, 'update', 'inventory', 1, '{"class": "polera_unisex", "old_count": 100, "new_count": 150}', '192.168.1.100', DATE_SUB(NOW(), INTERVAL 7 DAY)),
(1, 'update', 'inventory', 2, '{"class": "buzo_mujer_jogger", "old_count": 50, "new_count": 80}', '192.168.1.100', DATE_SUB(NOW(), INTERVAL 7 DAY)),

-- Ventas registradas
(3, 'create', 'sale', 1, '{"product": "polera_unisex", "quantity": 3, "total": 75.00}', '192.168.1.101', DATE_SUB(NOW(), INTERVAL 7 DAY)),
(4, 'create', 'sale', 3, '{"product": "buzo_mujer_jogger", "quantity": 2, "total": 150.00}', '192.168.1.102', DATE_SUB(NOW(), INTERVAL 6 DAY)),

-- Cancelación de venta
(1, 'cancel', 'sale', 22, '{"reason": "Cliente cambió de opinión"}', '192.168.1.100', DATE_SUB(NOW(), INTERVAL 2 DAY)),

-- Logins recientes
(1, 'login', 'user', 1, '{"success": true}', '192.168.1.100', NOW()),
(3, 'login', 'user', 3, '{"success": true}', '192.168.1.101', NOW()),
(4, 'login', 'user', 4, '{"success": true}', '192.168.1.102', NOW());

-- ============================================
-- SESIONES ACTIVAS (ejemplo)
-- ============================================
INSERT INTO user_sessions (user_id, token_hash, ip_address, user_agent, expires_at) VALUES
(1, SHA2('admin_token_12345', 256), '192.168.1.100', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)', DATE_ADD(NOW(), INTERVAL 24 HOUR)),
(3, SHA2('juan_token_67890', 256), '192.168.1.101', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)', DATE_ADD(NOW(), INTERVAL 24 HOUR)),
(4, SHA2('ana_token_11111', 256), '192.168.1.102', 'Mozilla/5.0 (Macintosh; Intel Mac OS X)', DATE_ADD(NOW(), INTERVAL 24 HOUR));

-- ============================================
-- HISTORIAL DE INVENTARIO (generado por triggers)
-- ============================================
-- Nota: El historial se genera automáticamente al hacer ventas
-- Aquí agregamos algunos ajustes manuales iniciales

INSERT INTO inventory_history (inventory_id, user_id, action, quantity_change, count_before, count_after, reason, created_at) VALUES
-- Ajuste inicial de inventario por admin
(1, 1, 'add', 150, 0, 150, 'Carga inicial de inventario', DATE_SUB(NOW(), INTERVAL 7 DAY)),
(2, 1, 'add', 80, 0, 80, 'Carga inicial de inventario', DATE_SUB(NOW(), INTERVAL 7 DAY)),
(3, 1, 'add', 95, 0, 95, 'Carga inicial de inventario', DATE_SUB(NOW(), INTERVAL 7 DAY)),
(4, 1, 'add', 65, 0, 65, 'Carga inicial de inventario', DATE_SUB(NOW(), INTERVAL 7 DAY));

-- ============================================
-- VERIFICACIÓN DE DATOS
-- ============================================

-- Resumen de usuarios
SELECT 
    role,
    COUNT(*) AS total,
    SUM(CASE WHEN is_active = TRUE THEN 1 ELSE 0 END) AS active
FROM users
GROUP BY role;

-- Resumen de inventario
SELECT 
    display_name,
    count,
    min_stock,
    unit_price,
    CASE 
        WHEN count <= min_stock THEN 'ALERTA'
        ELSE 'OK'
    END AS status
FROM inventory
ORDER BY count ASC;

-- Resumen de ventas
SELECT 
    DATE(sale_date) AS fecha,
    COUNT(*) AS total_ventas,
    SUM(quantity) AS items_vendidos,
    SUM(final_price) AS ingresos
FROM sales
WHERE is_cancelled = FALSE
GROUP BY DATE(sale_date)
ORDER BY fecha DESC
LIMIT 7;

-- Top vendedores
SELECT 
    u.username,
    u.first_name,
    u.last_name,
    COUNT(s.id) AS ventas_realizadas,
    SUM(s.final_price) AS total_vendido
FROM users u
JOIN sales s ON u.id = s.seller_id
WHERE s.is_cancelled = FALSE
GROUP BY u.id, u.username, u.first_name, u.last_name
ORDER BY total_vendido DESC;

-- Productos más vendidos
SELECT 
    i.display_name,
    COUNT(s.id) AS veces_vendido,
    SUM(s.quantity) AS unidades_vendidas,
    SUM(s.final_price) AS ingresos_totales
FROM sales s
JOIN inventory i ON s.product_class = i.class_name
WHERE s.is_cancelled = FALSE
GROUP BY i.display_name
ORDER BY unidades_vendidas DESC;

-- Total de análisis IA por clase
SELECT 
    predicted_class,
    COUNT(*) AS total_analisis,
    ROUND(AVG(confidence), 2) AS confianza_promedio
FROM analyses
GROUP BY predicted_class
ORDER BY total_analisis DESC;

-- ============================================
-- INFORMACIÓN DE CREDENCIALES
-- ============================================
SELECT '============================================' AS '';
SELECT 'CREDENCIALES DE PRUEBA' AS '';
SELECT '============================================' AS '';
SELECT 'Todos los usuarios tienen la contraseña: password123' AS '';
SELECT '' AS '';
SELECT 'ADMINISTRADORES:' AS '';
SELECT '- admin@clothingai.com (Admin Principal)' AS '';
SELECT '- maria@clothingai.com (María González)' AS '';
SELECT '' AS '';
SELECT 'VENDEDORES:' AS '';
SELECT '- juan@clothingai.com (Juan Pérez)' AS '';
SELECT '- ana@clothingai.com (Ana Martínez)' AS '';
SELECT '- pedro@clothingai.com (Pedro López)' AS '';
SELECT '- sofia@clothingai.com (Sofía Ramírez)' AS '';
SELECT '============================================' AS '';

-- ============================================
-- FIN DE SEEDS
-- ============================================
