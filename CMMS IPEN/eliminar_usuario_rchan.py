#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script para eliminar usuarios innecesarios de la base de datos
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
        charset='utf8mb4'
    )

def eliminar_usuario_rchan():
    """Eliminar el usuario rchan de la base de datos"""
    connection = get_db_connection()
    cursor = connection.cursor()
    
    try:
        # Verificar si existe el usuario
        cursor.execute("SELECT id, username, nombre, apellidos FROM usuarios WHERE username = 'rchan'")
        user = cursor.fetchone()
        
        if user:
            user_id, username, nombre, apellidos = user
            print(f"🔍 Usuario encontrado: {username} - {nombre} {apellidos}")
            
            # Eliminar relaciones primero (si las hay)
            cursor.execute("DELETE FROM usuarios_roles WHERE usuario_id = %s", (user_id,))
            deleted_roles = cursor.rowcount
            print(f"🗑️ Eliminadas {deleted_roles} asignaciones de roles")
            
            # Eliminar el usuario
            cursor.execute("DELETE FROM usuarios WHERE id = %s", (user_id,))
            deleted_users = cursor.rowcount
            
            if deleted_users > 0:
                connection.commit()
                print(f"✅ Usuario '{username}' eliminado correctamente")
            else:
                print(f"❌ Error eliminando usuario '{username}'")
        else:
            print("⚠️ Usuario 'rchan' no encontrado en la base de datos")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        connection.rollback()
    finally:
        cursor.close()
        connection.close()

def listar_usuarios_restantes():
    """Listar usuarios que quedaron en la base de datos"""
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    try:
        cursor.execute("""
            SELECT username, nombre, apellidos, email, cargo, activo
            FROM usuarios 
            WHERE activo = TRUE
            ORDER BY username
        """)
        
        usuarios = cursor.fetchall()
        
        print(f"\n👥 USUARIOS RESTANTES EN EL SISTEMA ({len(usuarios)}):")
        print("=" * 80)
        
        for user in usuarios:
            print(f"🟢 {user['username']:<12} - {user['nombre']} {user['apellidos']}")
            print(f"   📧 {user['email']}")
            print(f"   💼 {user['cargo']}")
            print()
            
    except Exception as e:
        print(f"❌ Error listando usuarios: {e}")
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    print("🧹 ELIMINANDO USUARIO RCHAN")
    print("=" * 50)
    
    eliminar_usuario_rchan()
    listar_usuarios_restantes()
    
    print("✅ Proceso completado")