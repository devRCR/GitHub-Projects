#!/usr/bin/env python3
"""
Script de prueba para verificar conectividad a la base de datos MariaDB
"""

import mysql.connector
from mysql.connector import Error
import socket
import sys

def test_connection():
    """Prueba básica de conectividad"""
    
    # Datos de conexión
    host = '161.132.37.210'
    port = 3306
    user = 'cmms_user'
    password = 'Inv3st1g@c10n'
    
    print("=== PRUEBA DE CONECTIVIDAD CMMS ===\n")
    print(f"Host: {host}")
    print(f"Puerto: {port}")
    print(f"Usuario: {user}")
    
    # Prueba 1: Conectividad TCP
    print("\n1. Probando conectividad TCP...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)  # Timeout de 10 segundos
        result = sock.connect_ex((host, port))
        sock.close()
        
        if result == 0:
            print("✓ Puerto accesible")
        else:
            print("✗ Puerto no accesible")
            print("  - Verifica que MariaDB esté ejecutándose")
            print("  - Verifica configuración del firewall")
            print("  - Verifica que el puerto 3306 esté abierto")
            return False
            
    except Exception as e:
        print(f"✗ Error de conectividad: {e}")
        return False
    
    # Prueba 2: Conexión MySQL
    print("\n2. Probando conexión MySQL...")
    try:
        connection = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            connection_timeout=10
        )
        
        if connection.is_connected():
            print("✓ Conexión MySQL exitosa")
            
            # Probar consulta básica
            cursor = connection.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"✓ Versión de MariaDB: {version[0]}")
            
            # Listar bases de datos
            cursor.execute("SHOW DATABASES")
            databases = cursor.fetchall()
            print("✓ Bases de datos disponibles:")
            for db in databases:
                if db[0] == 'cmms':
                    print(f"  - {db[0]} ✓")
                else:
                    print(f"  - {db[0]}")
            
            cursor.close()
            connection.close()
            print("✓ Conexión cerrada correctamente")
            return True
            
    except Error as e:
        print(f"✗ Error de MySQL: {e}")
        if "Access denied" in str(e):
            print("  - Verifica usuario y contraseña")
        elif "Can't connect" in str(e):
            print("  - Verifica que MariaDB acepte conexiones remotas")
            print("  - Revisa bind-address en /etc/mysql/mariadb.conf.d/50-server.cnf")
        return False
    except Exception as e:
        print(f"✗ Error inesperado: {e}")
        return False

if __name__ == "__main__":
    success = test_connection()
    if success:
        print("\n🎉 ¡Conexión exitosa! Puedes ejecutar setup_database.py")
    else:
        print("\n⚠️ Hay problemas de conectividad. Revisa la configuración del servidor.")
        sys.exit(1)