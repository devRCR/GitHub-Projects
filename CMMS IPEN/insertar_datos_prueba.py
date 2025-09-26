#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script para insertar datos de prueba en las tablas del CMMS
para verificar que las métricas del dashboard funcionen correctamente.
"""

import mysql.connector
from datetime import datetime, date
import random

# Configuración de conexión
DB_CONFIG = {
    'host': '161.132.37.210',
    'port': 3306,
    'user': 'cmms_user',
    'password': 'Inv3st1g@c10n',
    'database': 'cmms',
    'charset': 'utf8mb4',
    'autocommit': True
}

def get_db_connection():
    """Crear conexión a la base de datos"""
    return mysql.connector.connect(**DB_CONFIG)

def insertar_datos_prueba():
    """Insertar datos de prueba para las métricas"""
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        print("🔧 Insertando datos de prueba para métricas...")
        
        # 1. Insertar áreas si no existen
        cursor.execute("""
            INSERT IGNORE INTO areas (nombre, descripcion, activo, fecha_creacion)
            VALUES 
            ('Mantenimiento', 'Área de Mantenimiento', TRUE, NOW()),
            ('Producción', 'Área de Producción', TRUE, NOW()),
            ('Laboratorio', 'Laboratorio de Análisis', TRUE, NOW())
        """)
        
        # 2. Insertar tipos de equipo
        cursor.execute("""
            INSERT IGNORE INTO tipos_equipo (nombre, descripcion, activo, fecha_creacion)
            VALUES 
            ('Bomba', 'Equipos de bombeo', TRUE, NOW()),
            ('Motor', 'Motores eléctricos', TRUE, NOW()),
            ('Instrumento', 'Instrumentos de medición', TRUE, NOW())
        """)
        
        # 3. Insertar fabricantes
        cursor.execute("""
            INSERT IGNORE INTO fabricantes (nombre, contacto, activo, fecha_creacion)
            VALUES 
            ('Siemens', 'info@siemens.com', TRUE, NOW()),
            ('ABB', 'info@abb.com', TRUE, NOW()),
            ('Schneider', 'info@schneider.com', TRUE, NOW())
        """)
        
        # 4. Insertar equipos de prueba
        cursor.execute("SELECT COUNT(*) FROM equipos")
        count_equipos = cursor.fetchone()[0]
        
        if count_equipos < 10:
            # Obtener IDs necesarios
            cursor.execute("SELECT id FROM areas LIMIT 3")
            area_ids = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("SELECT id FROM tipos_equipo LIMIT 3")
            tipo_ids = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("SELECT id FROM fabricantes LIMIT 3")
            fabricante_ids = [row[0] for row in cursor.fetchall()]
            
            estados = ['Operativo', 'Mantenimiento', 'Fuera de Servicio']
            
            for i in range(1, 16):  # 15 equipos
                cursor.execute("""
                    INSERT INTO equipos (
                        codigo, nombre, descripcion, area_id, tipo_equipo_id, 
                        fabricante_id, estado, activo, fecha_creacion
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE, NOW())
                """, (
                    f"EQ-{i:03d}",
                    f"Equipo de Prueba {i}",
                    f"Descripción del equipo {i}",
                    random.choice(area_ids),
                    random.choice(tipo_ids),
                    random.choice(fabricante_ids),
                    random.choice(estados)
                ))
            
            print(f"✅ Insertados 15 equipos de prueba")
        
        # 5. Insertar estados de orden si no existen
        cursor.execute("""
            INSERT IGNORE INTO estados_orden (nombre, descripcion, orden_visualizacion, activo, fecha_creacion)
            VALUES 
            ('Pendiente', 'Orden pendiente', 1, TRUE, NOW()),
            ('En Proceso', 'Orden en proceso', 2, TRUE, NOW()),
            ('Completada', 'Orden completada', 3, TRUE, NOW()),
            ('Cancelada', 'Orden cancelada', 4, TRUE, NOW())
        """)
        
        # 6. Insertar prioridades de orden
        cursor.execute("""
            INSERT IGNORE INTO prioridades_orden (nombre, nivel, descripcion, activo, fecha_creacion)
            VALUES 
            ('Baja', 1, 'Prioridad baja', TRUE, NOW()),
            ('Media', 2, 'Prioridad media', TRUE, NOW()),
            ('Alta', 3, 'Prioridad alta', TRUE, NOW()),
            ('Crítica', 4, 'Prioridad crítica', TRUE, NOW())
        """)
        
        # 7. Insertar tipos de trabajo
        cursor.execute("""
            INSERT IGNORE INTO tipos_trabajo (nombre, descripcion, activo, fecha_creacion)
            VALUES 
            ('Correctivo', 'Mantenimiento correctivo', TRUE, NOW()),
            ('Preventivo', 'Mantenimiento preventivo', TRUE, NOW()),
            ('Predictivo', 'Mantenimiento predictivo', TRUE, NOW())
        """)
        
        # 8. Insertar órdenes de trabajo
        cursor.execute("SELECT COUNT(*) FROM ordenes_trabajo")
        count_ordenes = cursor.fetchone()[0]
        
        if count_ordenes < 5:
            # Obtener IDs necesarios
            cursor.execute("SELECT id FROM equipos LIMIT 10")
            equipo_ids = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("SELECT id FROM usuarios LIMIT 2")
            usuario_ids = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("SELECT id FROM estados_orden")
            estado_orden_ids = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("SELECT id FROM prioridades_orden")
            prioridad_ids = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("SELECT id FROM tipos_trabajo")
            tipo_trabajo_ids = [row[0] for row in cursor.fetchall()]
            
            for i in range(1, 21):  # 20 órdenes
                cursor.execute("""
                    INSERT INTO ordenes_trabajo (
                        numero_orden, titulo, descripcion, equipo_id, 
                        tipo_trabajo_id, prioridad_id, estado_id,
                        solicitado_por, asignado_a, fecha_creacion, activo
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(), TRUE)
                """, (
                    f"OT-{i:04d}",
                    f"Orden de Trabajo {i}",
                    f"Descripción de la orden {i}",
                    random.choice(equipo_ids),
                    random.choice(tipo_trabajo_ids),
                    random.choice(prioridad_ids),
                    random.choice(estado_orden_ids),
                    random.choice(usuario_ids),
                    random.choice(usuario_ids)
                ))
            
            print(f"✅ Insertadas 20 órdenes de trabajo")
        
        # 9. Insertar planes de mantenimiento
        cursor.execute("SELECT COUNT(*) FROM planes_mantenimiento")
        count_planes = cursor.fetchone()[0]
        
        if count_planes < 3:
            cursor.execute("SELECT id FROM equipos LIMIT 5")
            equipo_ids = [row[0] for row in cursor.fetchall()]
            
            for i, equipo_id in enumerate(equipo_ids, 1):
                # Algunos vencidos, algunos no
                dias_vencimiento = -10 if i <= 2 else 30
                cursor.execute("""
                    INSERT INTO planes_mantenimiento (
                        equipo_id, nombre, descripcion, frecuencia_dias,
                        ultimo_mantenimiento, proximo_mantenimiento,
                        activo, fecha_creacion
                    ) VALUES (%s, %s, %s, %s, CURDATE() - INTERVAL 30 DAY, 
                             CURDATE() + INTERVAL %s DAY, TRUE, NOW())
                """, (
                    equipo_id,
                    f"Plan Mantenimiento {i}",
                    f"Plan de mantenimiento para equipo {equipo_id}",
                    30,  # cada 30 días
                    dias_vencimiento
                ))
            
            print(f"✅ Insertados 5 planes de mantenimiento (2 vencidos)")
        
        # 10. Insertar repuestos
        cursor.execute("SELECT COUNT(*) FROM repuestos")
        count_repuestos = cursor.fetchone()[0]
        
        if count_repuestos < 5:
            cursor.execute("""
                INSERT IGNORE INTO categorias_repuesto (nombre, descripcion, activo, fecha_creacion)
                VALUES 
                ('Eléctricos', 'Componentes eléctricos', TRUE, NOW()),
                ('Mecánicos', 'Componentes mecánicos', TRUE, NOW()),
                ('Hidráulicos', 'Componentes hidráulicos', TRUE, NOW())
            """)
            
            cursor.execute("SELECT id FROM categorias_repuesto LIMIT 3")
            categoria_ids = [row[0] for row in cursor.fetchall()]
            
            repuestos = [
                ('REP-001', 'Filtro de Aceite', 'Filtro para motores', 10, 5, 25.50),
                ('REP-002', 'Correa de Transmisión', 'Correa tipo A', 8, 3, 35.75),
                ('REP-003', 'Rodamiento 6205', 'Rodamiento radial', 15, 5, 18.90),
                ('REP-004', 'Sello Mecánico', 'Sello para bomba centrífuga', 6, 2, 125.00),
                ('REP-005', 'Válvula Check 2"', 'Válvula antirretorno', 4, 2, 85.30),
            ]
            
            for codigo, nombre, descripcion, stock_actual, stock_minimo, precio in repuestos:
                cursor.execute("""
                    INSERT INTO repuestos (
                        codigo, nombre, descripcion, categoria_id,
                        stock_actual, stock_minimo, precio_unitario,
                        activo, fecha_creacion
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE, NOW())
                """, (
                    codigo, nombre, descripcion,
                    random.choice(categoria_ids),
                    stock_actual, stock_minimo, precio
                ))
            
            print(f"✅ Insertados 5 repuestos")
        
        print("\n📊 Verificando métricas:")
        
        # Verificar métricas
        cursor.execute("SELECT COUNT(*) FROM equipos WHERE activo = TRUE")
        total_equipos = cursor.fetchone()[0]
        print(f"   📦 Total Equipos: {total_equipos}")
        
        cursor.execute("SELECT COUNT(*) FROM ordenes_trabajo WHERE activo = TRUE")
        total_ordenes = cursor.fetchone()[0]
        print(f"   📋 Total Órdenes: {total_ordenes}")
        
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE activo = TRUE")
        total_usuarios = cursor.fetchone()[0]
        print(f"   👥 Total Usuarios: {total_usuarios}")
        
        cursor.execute("""
            SELECT COUNT(*) FROM planes_mantenimiento 
            WHERE activo = TRUE AND proximo_mantenimiento <= CURDATE()
        """)
        mantenimientos_vencidos = cursor.fetchone()[0]
        print(f"   ⚠️ Mantenimientos Vencidos: {mantenimientos_vencidos}")
        
        cursor.execute("SELECT COUNT(*) FROM repuestos WHERE activo = TRUE")
        total_repuestos = cursor.fetchone()[0]
        print(f"   🔧 Total Repuestos: {total_repuestos}")
        
        print("\n✅ Datos de prueba insertados correctamente!")
        print("🌐 Ahora puedes recargar el dashboard para ver las métricas.")
        
    except Exception as e:
        print(f"❌ Error insertando datos: {e}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()

def limpiar_datos_prueba():
    """Limpiar datos de prueba"""
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        print("🧹 Limpiando datos de prueba...")
        
        # Eliminar en orden correcto (respetando foreign keys)
        cursor.execute("DELETE FROM ordenes_trabajo WHERE numero_orden LIKE 'OT-%'")
        cursor.execute("DELETE FROM planes_mantenimiento WHERE nombre LIKE 'Plan Mantenimiento%'")
        cursor.execute("DELETE FROM equipos WHERE codigo LIKE 'EQ-%'")
        cursor.execute("DELETE FROM repuestos WHERE codigo LIKE 'REP-%'")
        
        print("✅ Datos de prueba eliminados")
        
    except Exception as e:
        print(f"❌ Error limpiando datos: {e}")
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "limpiar":
        limpiar_datos_prueba()
    else:
        insertar_datos_prueba()