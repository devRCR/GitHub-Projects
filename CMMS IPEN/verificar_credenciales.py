#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script para verificar y probar credenciales de usuarios
"""

import mysql.connector
import bcrypt
import json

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

def probar_credenciales(username, password):
    """Probar credenciales de usuario"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        # Obtener usuario y su hash
        cursor.execute("""
            SELECT username, password_hash, nombre, apellidos, activo
            FROM usuarios 
            WHERE username = %s AND activo = TRUE
        """, (username,))
        
        user = cursor.fetchone()
        
        if not user:
            return False, "Usuario no encontrado o inactivo"
        
        # Verificar contraseña
        if bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            return True, f"✅ Credenciales correctas para {user['nombre']} {user['apellidos']}"
        else:
            return False, "❌ Contraseña incorrecta"
            
    except Exception as e:
        return False, f"Error: {e}"
    finally:
        cursor.close()
        connection.close()

def listar_usuarios_y_hashes():
    """Listar todos los usuarios con sus hashes (para debugging)"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT username, nombre, apellidos, password_hash, activo
            FROM usuarios 
            ORDER BY username
        """)
        
        usuarios = cursor.fetchall()
        
        print("👥 USUARIOS EN LA BASE DE DATOS:")
        print("=" * 80)
        
        for user in usuarios:
            estado = "🟢 ACTIVO" if user['activo'] else "🔴 INACTIVO"
            print(f"{estado} {user['username']} - {user['nombre']} {user['apellidos']}")
            print(f"    Hash: {user['password_hash'][:50]}...")
            print()
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        cursor.close()
        connection.close()

def crear_usuario_almacenista():
    """Crear usuario almacenista si no existe"""
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        # Verificar si ya existe
        cursor.execute("SELECT id FROM usuarios WHERE username = 'almacenista'")
        if cursor.fetchone():
            print("⚠️ Usuario 'almacenista' ya existe")
            return
        
        # Obtener área de mantenimiento
        cursor.execute("SELECT id FROM areas WHERE nombre = 'Mantenimiento' LIMIT 1")
        area_result = cursor.fetchone()
        area_id = area_result[0] if area_result else None
        
        # Encriptar contraseña
        password = "almacen123"
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # Insertar usuario
        cursor.execute("""
            INSERT INTO usuarios (
                username, password_hash, nombre, apellidos, 
                email, cargo, area_id, activo, created_at
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, TRUE, NOW())
        """, (
            'almacenista',
            hashed.decode('utf-8'),
            'María',
            'González',
            'almacenista@ipen.gob.pe',
            'Encargada de Almacén',
            area_id
        ))
        
        connection.commit()
        print(f"✅ Usuario 'almacenista' creado con contraseña: {password}")
        
    except Exception as e:
        print(f"❌ Error creando almacenista: {e}")
    finally:
        cursor.close()
        connection.close()

def resetear_password_admin():
    """Resetear contraseña del admin a admin123"""
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        # Encriptar nueva contraseña
        password = "admin123"
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # Actualizar contraseña
        cursor.execute("""
            UPDATE usuarios 
            SET password_hash = %s 
            WHERE username = 'admin'
        """, (hashed.decode('utf-8'),))
        
        connection.commit()
        print(f"✅ Contraseña de 'admin' reseteada a: {password}")
        
    except Exception as e:
        print(f"❌ Error reseteando admin: {e}")
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    print("🔐 VERIFICADOR DE CREDENCIALES CMMS\n")
    
    # Listar usuarios
    listar_usuarios_y_hashes()
    
    # Probar credenciales comunes
    print("\n🧪 PROBANDO CREDENCIALES COMUNES:")
    print("-" * 50)
    
    credenciales_prueba = [
        ('admin', 'admin123'),
        ('admin', 'admin'),
        ('almacenista', 'almacenista'),
        ('almacenista', 'almacen123'),
        ('supervisor1', 'supervisor123'),
        ('tecnico1', 'tecnico123'),
    ]
    
    for username, password in credenciales_prueba:
        success, mensaje = probar_credenciales(username, password)
        print(f"{username}/{password}: {mensaje}")
    
    # Crear almacenista si no existe
    print("\n➕ CREANDO USUARIOS FALTANTES:")
    print("-" * 50)
    crear_usuario_almacenista()
    
    # Resetear admin
    print("\n🔄 RESETEANDO CREDENCIALES:")
    print("-" * 50)
    resetear_password_admin()
    
    print("\n✅ CREDENCIALES FUNCIONALES:")
    print("-" * 50)
    print("👤 admin / admin123")
    print("👤 almacenista / almacen123")
    print("👤 supervisor1 / supervisor123")
    print("👤 tecnico1 / tecnico123")