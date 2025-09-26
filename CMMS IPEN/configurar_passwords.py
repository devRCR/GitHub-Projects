#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script para configurar contraseñas estándar para todos los usuarios
"""

import mysql.connector
import bcrypt

def get_db_connection():
    """Crear conexión a la base de datos"""
    return mysql.connector.connect(
        host='161.132.37.210',
        port=3306,
        user='cmms_user',
        password='Inv3st1g@c10n',
        database='cmms',
        charset='utf8mb4'
    )

def configurar_passwords():
    """Configurar contraseñas estándar para todos los usuarios"""
    connection = get_db_connection()
    cursor = connection.cursor()
    
    # Configuración de usuarios y contraseñas (solo usuarios activos)
    usuarios_passwords = {
        'admin': 'admin123',
        'almacenista': 'almacen123',
        'supervisor1': 'supervisor123',
        'tecnico1': 'tecnico123',
        'solicitante1': 'solicitante123'
    }
    
    try:
        print("🔐 Configurando contraseñas estándar para todos los usuarios...")
        print("=" * 60)
        
        for username, password in usuarios_passwords.items():
            # Encriptar contraseña
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            
            # Actualizar en base de datos
            cursor.execute("""
                UPDATE usuarios 
                SET password_hash = %s 
                WHERE username = %s
            """, (hashed.decode('utf-8'), username))
            
            if cursor.rowcount > 0:
                print(f"✅ {username:<12} -> {password}")
            else:
                print(f"⚠️ {username:<12} -> Usuario no encontrado")
        
        connection.commit()
        
        print("\n" + "=" * 60)
        print("✅ Contraseñas configuradas correctamente!")
        print("\n📋 CREDENCIALES PARA LOGIN:")
        print("-" * 40)
        
        for username, password in usuarios_passwords.items():
            print(f"👤 {username:<12} / {password}")
            
    except Exception as e:
        print(f"❌ Error configurando contraseñas: {e}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    configurar_passwords()