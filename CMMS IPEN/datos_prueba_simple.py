#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script simplificado para insertar datos de prueba en las tablas del CMMS
"""

import mysql.connector

def get_db_connection():
    """Crear conexión a la base de datos"""
    return mysql.connector.connect(
        host='161.132.37.210',
        port=3306,
        user='cmms_user',
        password='Inv3st1g@c10n',
        database='cmms',
        charset='utf8mb4',
        autocommit=True
    )

def insertar_datos_simples():
    """Insertar datos simples para probar métricas"""
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        print("🔧 Insertando datos de prueba básicos...")
        
        # Verificar equipos existentes
        cursor.execute("SELECT COUNT(*) FROM equipos")
        count_equipos = cursor.fetchone()[0]
        print(f"📦 Equipos actuales: {count_equipos}")
        
        # Verificar usuarios existentes
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        count_usuarios = cursor.fetchone()[0]
        print(f"👥 Usuarios actuales: {count_usuarios}")
        
        # Verificar órdenes existentes
        cursor.execute("SELECT COUNT(*) FROM ordenes_trabajo")
        count_ordenes = cursor.fetchone()[0]
        print(f"📋 Órdenes actuales: {count_ordenes}")
        
        # Si no hay suficientes datos, insertar algunos básicos
        if count_equipos < 5:
            print("➕ Insertando equipos básicos...")
            # Insertar equipos simples
            for i in range(1, 6):
                try:
                    cursor.execute("""
                        INSERT INTO equipos (codigo, nombre, descripcion, estado, activo) 
                        VALUES (%s, %s, %s, 'Operativo', TRUE)
                    """, (f"EQ-{i:03d}", f"Equipo {i}", f"Equipo de prueba número {i}"))
                    print(f"   ✅ Equipo EQ-{i:03d}")
                except Exception as e:
                    print(f"   ⚠️ Error insertando equipo {i}: {e}")
        
        # Verificar tablas que afectan las métricas
        print("\n📊 Verificando métricas finales:")
        
        cursor.execute("SELECT COUNT(*) FROM equipos WHERE activo = TRUE")
        total_equipos = cursor.fetchone()[0]
        print(f"   📦 Total Equipos: {total_equipos}")
        
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE activo = TRUE")
        total_usuarios = cursor.fetchone()[0]
        print(f"   👥 Total Usuarios: {total_usuarios}")
        
        cursor.execute("SELECT COUNT(*) FROM ordenes_trabajo WHERE activo = TRUE")
        total_ordenes = cursor.fetchone()[0] if cursor.fetchone() else 0
        print(f"   📋 Total Órdenes: {total_ordenes}")
        
        # Contar mantenimientos vencidos (si la tabla existe)
        try:
            cursor.execute("SELECT COUNT(*) FROM planes_mantenimiento WHERE activo = TRUE AND proximo_mantenimiento <= CURDATE()")
            mantenimientos_vencidos = cursor.fetchone()[0]
            print(f"   ⚠️ Mantenimientos Vencidos: {mantenimientos_vencidos}")
        except:
            print(f"   ⚠️ Mantenimientos Vencidos: 0 (tabla no disponible)")
        
        print("\n✅ Datos básicos verificados!")
        print("🌐 Recarga el dashboard para ver las métricas actualizadas.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        cursor.close()
        connection.close()

def verificar_estructura():
    """Verificar estructura de tablas principales"""
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        print("🔍 Verificando estructura de tablas...")
        
        tablas = ['equipos', 'usuarios', 'ordenes_trabajo', 'planes_mantenimiento']
        
        for tabla in tablas:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
                count = cursor.fetchone()[0]
                print(f"   📊 {tabla}: {count} registros")
            except Exception as e:
                print(f"   ❌ {tabla}: Error - {e}")
                
        # Ver columnas de equipos
        print("\n📋 Columnas de la tabla equipos:")
        cursor.execute("DESCRIBE equipos")
        for col in cursor.fetchall():
            print(f"   - {col[0]} ({col[1]})")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "verificar":
        verificar_estructura()
    else:
        insertar_datos_simples()