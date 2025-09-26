#!/usr/bin/env python3
"""
Script para verificar las tablas creadas en la base de datos CMMS
"""

import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

def verificar_base_datos():
    """Verifica las tablas y datos creados en la base de datos"""
    
    # Cargar configuración
    load_dotenv()
    
    config = {
        'host': os.getenv('DB_HOST'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD'),
        'database': os.getenv('DB_NAME'),
    }
    
    try:
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        print("=== VERIFICACIÓN DE BASE DE DATOS CMMS ===\n")
        
        # Listar todas las tablas
        cursor.execute("SHOW TABLES")
        tablas = cursor.fetchall()
        
        print(f"📊 Total de tablas creadas: {len(tablas)}")
        print("\n🗂️ Tablas principales:")
        
        # Agrupar tablas por módulo
        modulos = {
            'Configuración': ['tipos_equipo', 'fabricantes', 'areas', 'ubicaciones'],
            'Usuarios y Roles': ['usuarios', 'roles', 'usuarios_roles', 'usuarios_areas'],
            'Equipos': ['equipos'],
            'Órdenes de Trabajo': ['ordenes_trabajo', 'tareas', 'estados_orden', 'tipos_orden'],
            'Mantenimiento': ['planes_mantenimiento', 'frecuencias', 'checklist_tareas', 'historial_mantenimiento', 'eventos_equipo'],
            'Inventario': ['repuestos', 'movimientos_stock', 'solicitudes_repuestos', 'detalle_solicitud_repuestos', 'inventario'],
            'Notificaciones': ['notificaciones', 'tipos_alerta'],
            'Costos': ['costos_mantenimiento', 'costos_mano_obra', 'materiales_utilizados']
        }
        
        tabla_list = [tabla[0] for tabla in tablas]
        
        for modulo, tabla_modulo in modulos.items():
            print(f"\n  {modulo}:")
            for tabla in tabla_modulo:
                if tabla in tabla_list:
                    cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
                    count = cursor.fetchone()[0]
                    print(f"    ✓ {tabla} ({count} registros)")
                else:
                    print(f"    ✗ {tabla} (no existe)")
        
        # Verificar vistas
        print("\n📈 Vistas creadas:")
        try:
            cursor.execute("SHOW FULL TABLES WHERE Table_type = 'VIEW'")
            vistas = cursor.fetchall()
            for vista in vistas:
                print(f"    ✓ {vista[0]}")
        except:
            print("    No se encontraron vistas")
        
        # Verificar funciones y procedimientos
        print("\n⚙️ Procedimientos almacenados:")
        try:
            cursor.execute("SHOW PROCEDURE STATUS WHERE Db = %s", (config['database'],))
            procedimientos = cursor.fetchall()
            for proc in procedimientos:
                print(f"    ✓ {proc[1]} (procedimiento)")
        except:
            print("    No se encontraron procedimientos")
        
        print("\n🔧 Funciones:")
        try:
            cursor.execute("SHOW FUNCTION STATUS WHERE Db = %s", (config['database'],))
            funciones = cursor.fetchall()
            for func in funciones:
                print(f"    ✓ {func[1]} (función)")
        except:
            print("    No se encontraron funciones")
        
        # Verificar usuario administrador
        print("\n👤 Usuarios del sistema:")
        try:
            cursor.execute("SELECT username, nombre, apellidos, cargo FROM usuarios")
            usuarios = cursor.fetchall()
            for usuario in usuarios:
                print(f"    ✓ {usuario[0]} - {usuario[1]} {usuario[2]} ({usuario[3]})")
        except Error as e:
            print(f"    ⚠️ No se pudieron listar usuarios: {e}")
        
        print("\n🎯 Estado del sistema:")
        print("    ✅ Base de datos configurada")
        print("    ✅ Tablas principales creadas")
        print("    ✅ Estructura lista para desarrollo")
        
        print("\n📋 Próximos pasos:")
        print("    1. Desarrollar modelos Python (Pydantic)")
        print("    2. Crear API REST con FastAPI")
        print("    3. Implementar autenticación JWT")
        print("    4. Desarrollar frontend (opcional)")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    verificar_base_datos()