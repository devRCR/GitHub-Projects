#!/usr/bin/env python3
"""
Script para insertar datos iniciales esenciales en la base de datos CMMS
Solo inserta si no existen para evitar duplicados
"""

import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

def insertar_datos_iniciales():
    """Inserta datos iniciales básicos si no existen"""
    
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
        
        print("=== INSERTANDO DATOS INICIALES CMMS ===\n")
        
        # 1. Frecuencias
        print("📅 Insertando frecuencias...")
        frecuencias = [
            ('Diaria', 'Cada día', 'tiempo', 1, 'dias'),
            ('Semanal', 'Cada semana', 'tiempo', 1, 'semanas'),
            ('Quincenal', 'Cada 15 días', 'tiempo', 15, 'dias'),
            ('Mensual', 'Cada mes', 'tiempo', 1, 'meses'),
            ('Trimestral', 'Cada 3 meses', 'tiempo', 3, 'meses'),
            ('Semestral', 'Cada 6 meses', 'tiempo', 6, 'meses'),
            ('Anual', 'Cada año', 'tiempo', 1, 'años'),
            ('100 Horas', 'Cada 100 horas de operación', 'uso', 100, 'horas'),
        ]
        
        for freq in frecuencias:
            try:
                cursor.execute("""
                    INSERT IGNORE INTO frecuencias (nombre, descripcion, tipo, intervalo_valor, intervalo_unidad)
                    VALUES (%s, %s, %s, %s, %s)
                """, freq)
            except Error as e:
                print(f"  ⚠️ {e}")
        
        # 2. Tipos de alerta
        print("🚨 Insertando tipos de alerta...")
        tipos_alerta = [
            ('Mantenimiento Vencido', 'Mantenimiento preventivo vencido', 'calendar-times', '#dc3545', 'alta'),
            ('Mantenimiento Próximo', 'Mantenimiento preventivo próximo a vencer', 'calendar-check', '#ffc107', 'media'),
            ('Orden Atrasada', 'Orden de trabajo atrasada', 'clock', '#fd7e14', 'alta'),
            ('Stock Bajo', 'Repuesto con stock por debajo del mínimo', 'boxes', '#17a2b8', 'media'),
            ('Equipo Fuera de Servicio', 'Equipo no operativo', 'exclamation-triangle', '#dc3545', 'critica'),
        ]
        
        for alerta in tipos_alerta:
            try:
                cursor.execute("""
                    INSERT IGNORE INTO tipos_alerta (nombre, descripcion, icono, color, prioridad)
                    VALUES (%s, %s, %s, %s, %s)
                """, alerta)
            except Error as e:
                print(f"  ⚠️ {e}")
        
        # 3. Áreas básicas para IPEN
        print("🏢 Insertando áreas...")
        areas = [
            ('Mantenimiento', 'Departamento de Mantenimiento', 'MAN'),
            ('Operaciones', 'Área de Operaciones', 'OPE'),
            ('Laboratorio', 'Laboratorios de Investigación', 'LAB'),
            ('Administración', 'Área Administrativa', 'ADM'),
            ('Reactores', 'Área de Reactores', 'REA'),
            ('Servicios Generales', 'Servicios Generales y Infraestructura', 'SER'),
        ]
        
        for area in areas:
            try:
                cursor.execute("""
                    INSERT IGNORE INTO areas (nombre, descripcion, codigo)
                    VALUES (%s, %s, %s)
                """, area)
            except Error as e:
                print(f"  ⚠️ {e}")
        
        # 4. Ubicaciones básicas
        print("📍 Insertando ubicaciones...")
        ubicaciones = [
            ('Edificio Principal', 'EP', 'planta'),
            ('Edificio Reactor', 'ER', 'planta'),
            ('Laboratorio Central', 'LC', 'planta'),
            ('Almacén General', 'AG', 'planta'),
        ]
        
        for ubicacion in ubicaciones:
            try:
                cursor.execute("""
                    INSERT IGNORE INTO ubicaciones (nombre, codigo, tipo)
                    VALUES (%s, %s, %s)
                """, ubicacion)
            except Error as e:
                print(f"  ⚠️ {e}")
        
        # 5. Fabricantes
        print("🏭 Insertando fabricantes...")
        fabricantes = [
            ('ABB', 'Departamento Técnico', 'info@abb.com', 'www.abb.com'),
            ('Siemens', 'Soporte Técnico', 'support@siemens.com', 'www.siemens.com'),
            ('General Electric', 'Customer Service', 'service@ge.com', 'www.ge.com'),
            ('Schneider Electric', 'Technical Support', 'support@schneider-electric.com', 'www.schneider-electric.com'),
        ]
        
        for fabricante in fabricantes:
            try:
                cursor.execute("""
                    INSERT IGNORE INTO fabricantes (nombre, contacto, email, sitio_web)
                    VALUES (%s, %s, %s, %s)
                """, fabricante)
            except Error as e:
                print(f"  ⚠️ {e}")
        
        # 6. Usuario administrador
        print("👤 Insertando usuario administrador...")
        # Password hash para 'admin123' usando bcrypt
        password_hash = '$2b$12$LQv3c1yqBwlVHpPjrCeyAuwnHdiO19LR5d7EyVRBNyb7tsBuC7TCG'
        
        try:
            cursor.execute("""
                INSERT IGNORE INTO usuarios (username, email, password_hash, nombre, apellidos, cargo, area_id)
                VALUES ('admin', 'admin@ipen.gob.pe', %s, 'Administrador', 'Sistema', 'Administrador del Sistema', 1)
            """, (password_hash,))
            
            # Asignar rol de administrador
            cursor.execute("""
                INSERT IGNORE INTO usuarios_roles (usuario_id, rol_id, asignado_por)
                SELECT u.id, r.id, u.id
                FROM usuarios u, roles r
                WHERE u.username = 'admin' AND r.nombre = 'Administrador'
            """)
        except Error as e:
            print(f"  ⚠️ {e}")
        
        # Confirmar cambios
        connection.commit()
        
        print("\n✅ Datos iniciales insertados correctamente!")
        print("\n📊 Resumen:")
        
        # Verificar conteos
        tablas_verificar = [
            'frecuencias', 'tipos_alerta', 'areas', 'ubicaciones', 
            'fabricantes', 'usuarios', 'roles', 'estados_orden', 'tipos_orden'
        ]
        
        for tabla in tablas_verificar:
            cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
            count = cursor.fetchone()[0]
            print(f"  • {tabla}: {count} registros")
        
        print("\n🔑 Credenciales de acceso:")
        print("  Usuario: admin")
        print("  Contraseña: admin123")
        print("  ⚠️ CAMBIAR LA CONTRASEÑA EN PRODUCCIÓN")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    insertar_datos_iniciales()