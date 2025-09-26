#!/usr/bin/env python3
"""
Script para ejecutar las migraciones de base de datos del CMMS IPEN
Ejecuta los scripts SQL en orden para crear la estructura completa
"""

import mysql.connector
from mysql.connector import Error
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

def get_database_config():
    """
    Configuración de conexión a la base de datos MariaDB
    Lee la configuración desde el archivo .env
    """
    # Cargar variables del archivo .env
    load_dotenv()
    
    return {
        'host': os.getenv('DB_HOST', '161.132.37.210'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'cmms_user'),
        'password': os.getenv('DB_PASSWORD', 'Inv3st1g@c10n'),
        'database': os.getenv('DB_NAME', 'cmms'),
        'charset': 'utf8mb4',
        'collation': 'utf8mb4_unicode_ci',
        'autocommit': True
    }

def execute_sql_file(cursor, file_path):
    """
    Ejecuta un archivo SQL completo
    """
    try:
        print(f"Ejecutando: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as file:
            sql_content = file.read()
        
        # Dividir por declaraciones SQL (simple, asume que cada ; termina una declaración)
        statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
        
        for i, statement in enumerate(statements):
            if statement:
                try:
                    cursor.execute(statement)
                    print(f"  ✓ Declaración {i+1} ejecutada correctamente")
                except Error as e:
                    if "already exists" in str(e).lower():
                        print(f"  ⚠ Declaración {i+1}: {e}")
                    else:
                        print(f"  ✗ Error en declaración {i+1}: {e}")
                        raise
        
        print(f"✓ Archivo {file_path} ejecutado correctamente\n")
        return True
        
    except Exception as e:
        print(f"✗ Error ejecutando {file_path}: {e}\n")
        return False

def check_database_exists(cursor, db_name):
    """
    Verifica si la base de datos existe
    """
    try:
        cursor.execute(f"SHOW DATABASES LIKE '{db_name}'")
        result = cursor.fetchone()
        return result is not None
    except Error as e:
        print(f"Error verificando base de datos: {e}")
        return False

def create_database_if_not_exists(cursor, db_name):
    """
    Crea la base de datos si no existe
    """
    try:
        if not check_database_exists(cursor, db_name):
            cursor.execute(f"CREATE DATABASE {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            print(f"✓ Base de datos '{db_name}' creada correctamente")
        else:
            print(f"✓ Base de datos '{db_name}' ya existe")
        return True
    except Error as e:
        print(f"✗ Error creando base de datos: {e}")
        return False

def main():
    """
    Función principal para ejecutar las migraciones
    """
    print("=== CMMS IPEN - Configuración de Base de Datos ===\n")
    
    # Obtener directorio del script
    script_dir = Path(__file__).parent
    database_dir = script_dir / "database"
    
    # Archivos SQL a ejecutar en orden
    sql_files = [
        database_dir / "01_create_tables.sql",
        database_dir / "02_initial_data.sql"
    ]
    
    # Verificar que los archivos existen
    for sql_file in sql_files:
        if not sql_file.exists():
            print(f"✗ Error: No se encuentra el archivo {sql_file}")
            sys.exit(1)
    
    # Obtener configuración de base de datos
    config = get_database_config()
    
    print("Configuración de conexión:")
    print(f"  Host: {config['host']}")
    print(f"  Puerto: {config['port']}")
    print(f"  Usuario: {config['user']}")
    print(f"  Base de datos: {config['database']}\n")
    
    connection = None
    cursor = None
    
    try:
        # Conectar sin especificar base de datos primero
        temp_config = config.copy()
        temp_config.pop('database')
        
        print("Conectando a MariaDB...")
        connection = mysql.connector.connect(**temp_config)
        cursor = connection.cursor()
        
        print("✓ Conexión establecida correctamente\n")
        
        # Crear base de datos si no existe
        if not create_database_if_not_exists(cursor, config['database']):
            sys.exit(1)
        
        # Cerrar conexión temporal y reconectar con la base de datos
        cursor.close()
        connection.close()
        
        # Conectar a la base de datos específica
        connection = mysql.connector.connect(**config)
        cursor = connection.cursor()
        
        print("Ejecutando archivos SQL...\n")
        
        # Ejecutar archivos SQL en orden
        success_count = 0
        for sql_file in sql_files:
            if execute_sql_file(cursor, sql_file):
                success_count += 1
        
        if success_count == len(sql_files):
            print("🎉 ¡Base de datos configurada correctamente!")
            print("\nResumen de lo que se creó:")
            print("  • Tablas principales: equipos, usuarios, áreas, ubicaciones")
            print("  • Gestión de órdenes de trabajo completa")
            print("  • Sistema de mantenimiento preventivo")
            print("  • Control de inventario y repuestos")
            print("  • Sistema de notificaciones y alertas")
            print("  • Gestión de costos")
            print("  • Datos iniciales básicos")
            print("  • Vistas para reportes")
            print("  • Funciones y procedimientos útiles")
            
            print("\nCredenciales por defecto:")
            print("  Usuario: admin")
            print("  Contraseña: admin123")
            print("  ⚠️  IMPORTANTE: Cambiar la contraseña en producción")
            
        else:
            print(f"⚠️ Se ejecutaron {success_count} de {len(sql_files)} archivos correctamente")
            
    except Error as e:
        print(f"✗ Error de conexión: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"✗ Error inesperado: {e}")
        sys.exit(1)
    finally:
        # Cerrar conexiones
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
            print("\n✓ Conexión cerrada")

if __name__ == "__main__":
    main()