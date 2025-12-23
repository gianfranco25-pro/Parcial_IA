"""
Script para ejecutar la migración add_size_columns.sql
"""

import pymysql
from config import DevelopmentConfig

def run_migration():
    """Ejecutar migración para agregar columna size"""
    
    # Conectar a la base de datos
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='123456789',
        database='clothing_ai_db',
        charset='utf8mb4'
    )
    
    try:
        with connection.cursor() as cursor:
            print("🔧 Verificando si columna 'size' existe en tabla 'sales'...")
            
            # Verificar si la columna ya existe
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = 'clothing_ai_db' 
                AND TABLE_NAME = 'sales' 
                AND COLUMN_NAME = 'size'
            """)
            
            result = cursor.fetchone()
            
            if result:
                print("✅ La columna 'size' ya existe en la tabla 'sales'")
            else:
                print("➕ Agregando columna 'size' a la tabla 'sales'...")
                cursor.execute("""
                    ALTER TABLE sales 
                    ADD COLUMN size ENUM('S', 'M', 'L', 'XL') DEFAULT NULL
                    AFTER quantity
                """)
                connection.commit()
                print("✅ Columna 'size' agregada exitosamente")
            
            # Verificar columnas de inventario
            print("\n🔧 Verificando columnas de tallas en 'inventory'...")
            cursor.execute("""
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = 'clothing_ai_db' 
                AND TABLE_NAME = 'inventory' 
                AND COLUMN_NAME IN ('count_s', 'count_m', 'count_l', 'count_xl')
            """)
            
            inv_columns = cursor.fetchall()
            
            if len(inv_columns) >= 4:
                print("✅ Las columnas de tallas ya existen en 'inventory'")
            else:
                print("➕ Agregando columnas de tallas a 'inventory'...")
                
                # Agregar columnas de tallas
                cursor.execute("""
                    ALTER TABLE inventory 
                    ADD COLUMN count_s INT DEFAULT 0 NOT NULL,
                    ADD COLUMN count_m INT DEFAULT 0 NOT NULL,
                    ADD COLUMN count_l INT DEFAULT 0 NOT NULL,
                    ADD COLUMN count_xl INT DEFAULT 0 NOT NULL
                """)
                
                # Agregar columna total calculada
                cursor.execute("""
                    ALTER TABLE inventory 
                    ADD COLUMN count_total INT GENERATED ALWAYS AS (count_s + count_m + count_l + count_xl) STORED
                """)
                
                connection.commit()
                print("✅ Columnas de tallas agregadas exitosamente a 'inventory'")
            
            # Mostrar estructura final
            print("\n📋 Estructura actual de 'sales':")
            cursor.execute("SHOW COLUMNS FROM sales")
            for column in cursor.fetchall():
                print(f"   - {column[0]}: {column[1]}")
            
            print("\n✅ Migración completada exitosamente")
            
    except Exception as e:
        print(f"❌ Error durante la migración: {e}")
        connection.rollback()
    finally:
        connection.close()


if __name__ == '__main__':
    run_migration()
