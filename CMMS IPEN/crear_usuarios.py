#!/usr/bin/env python3
"""
Script para crear usuarios estáticos con contraseñas encriptadas
Genera hashes seguros usando bcrypt y los almacena en la base de datos
"""

import mysql.connector
from mysql.connector import Error
import bcrypt
import getpass
from dotenv import load_dotenv
import os

class GestorUsuarios:
    def __init__(self):
        load_dotenv()
        self.config = {
            'host': os.getenv('DB_HOST'),
            'port': int(os.getenv('DB_PORT', 3306)),
            'user': os.getenv('DB_USER'),
            'password': os.getenv('DB_PASSWORD'),
            'database': os.getenv('DB_NAME'),
        }
    
    def conectar(self):
        """Conecta a la base de datos"""
        try:
            self.connection = mysql.connector.connect(**self.config)
            self.cursor = self.connection.cursor(dictionary=True)
            return True
        except Error as e:
            print(f"❌ Error de conexión: {e}")
            return False
    
    def desconectar(self):
        """Cierra la conexión"""
        if hasattr(self, 'cursor'):
            self.cursor.close()
        if hasattr(self, 'connection'):
            self.connection.close()
    
    def encriptar_password(self, password):
        """Encripta una contraseña usando bcrypt"""
        # Generar salt y hash
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    def verificar_password(self, password, hashed):
        """Verifica si una contraseña coincide con el hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    def crear_usuario(self, username, password, email, nombre, apellidos, cargo, area_id, roles):
        """Crea un nuevo usuario con contraseña encriptada"""
        try:
            # Verificar si el usuario ya existe
            self.cursor.execute("SELECT id FROM usuarios WHERE username = %s OR email = %s", (username, email))
            if self.cursor.fetchone():
                print(f"⚠️ El usuario '{username}' o email '{email}' ya existe")
                return False
            
            # Encriptar contraseña
            password_hash = self.encriptar_password(password)
            
            # Insertar usuario
            self.cursor.execute("""
                INSERT INTO usuarios (username, email, password_hash, nombre, apellidos, cargo, area_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (username, email, password_hash, nombre, apellidos, cargo, area_id))
            
            usuario_id = self.cursor.lastrowid
            
            # Asignar roles
            for rol_nombre in roles:
                self.cursor.execute("SELECT id FROM roles WHERE nombre = %s", (rol_nombre,))
                rol = self.cursor.fetchone()
                if rol:
                    self.cursor.execute("""
                        INSERT INTO usuarios_roles (usuario_id, rol_id, asignado_por)
                        VALUES (%s, %s, %s)
                    """, (usuario_id, rol['id'], usuario_id))
            
            self.connection.commit()
            print(f"✅ Usuario '{username}' creado exitosamente")
            return True
            
        except Error as e:
            print(f"❌ Error creando usuario: {e}")
            self.connection.rollback()
            return False
    
    def listar_usuarios(self):
        """Lista todos los usuarios del sistema"""
        try:
            self.cursor.execute("""
                SELECT 
                    u.id, u.username, u.email, u.nombre, u.apellidos,
                    u.cargo, u.activo, u.created_at,
                    a.nombre as area,
                    GROUP_CONCAT(r.nombre) as roles
                FROM usuarios u
                LEFT JOIN areas a ON u.area_id = a.id
                LEFT JOIN usuarios_roles ur ON u.id = ur.usuario_id AND ur.activo = TRUE
                LEFT JOIN roles r ON ur.rol_id = r.id AND r.activo = TRUE
                GROUP BY u.id
                ORDER BY u.created_at
            """)
            
            usuarios = self.cursor.fetchall()
            
            print(f"\n👥 USUARIOS EN EL SISTEMA ({len(usuarios)}):")
            print("-" * 80)
            
            for usuario in usuarios:
                estado = "🟢" if usuario['activo'] else "🔴"
                roles = usuario['roles'] if usuario['roles'] else "Sin roles"
                print(f"{estado} {usuario['username']} - {usuario['nombre']} {usuario['apellidos']}")
                print(f"    Email: {usuario['email']}")
                print(f"    Cargo: {usuario['cargo']}")
                print(f"    Área: {usuario['area'] or 'No asignada'}")
                print(f"    Roles: {roles}")
                print(f"    Creado: {usuario['created_at']}")
                print()
            
        except Error as e:
            print(f"❌ Error listando usuarios: {e}")
    
    def crear_usuarios_predeterminados(self):
        """Crea usuarios predeterminados del sistema"""
        usuarios_default = [
            {
                'username': 'admin',
                'password': 'Admin123!',
                'email': 'admin@ipen.gob.pe',
                'nombre': 'Administrador',
                'apellidos': 'del Sistema',
                'cargo': 'Administrador General',
                'area_id': 1,  # Mantenimiento
                'roles': ['Administrador']
            },
            {
                'username': 'supervisor1',
                'password': 'Super123!',
                'email': 'supervisor@ipen.gob.pe',
                'nombre': 'Carlos',
                'apellidos': 'Rodriguez',
                'cargo': 'Supervisor de Mantenimiento',
                'area_id': 1,  # Mantenimiento
                'roles': ['Supervisor']
            },
            {
                'username': 'tecnico1',
                'password': 'Tecnico123!',
                'email': 'tecnico1@ipen.gob.pe',
                'nombre': 'Ana',
                'apellidos': 'Martinez',
                'cargo': 'Técnico de Mantenimiento',
                'area_id': 1,  # Mantenimiento
                'roles': ['Técnico']
            },
            {
                'username': 'tecnico2',
                'password': 'Tecnico123!',
                'email': 'tecnico2@ipen.gob.pe',
                'nombre': 'Luis',
                'apellidos': 'Gonzalez',
                'cargo': 'Técnico Especialista',
                'area_id': 7,  # Reactores
                'roles': ['Técnico']
            },
            {
                'username': 'almacenista',
                'password': 'Almacen123!',
                'email': 'almacen@ipen.gob.pe',
                'nombre': 'Maria',
                'apellidos': 'Lopez',
                'cargo': 'Encargada de Almacén',
                'area_id': 8,  # Servicios Generales
                'roles': ['Almacenista']
            },
            {
                'username': 'solicitante1',
                'password': 'Solicita123!',
                'email': 'laboratorio@ipen.gob.pe',
                'nombre': 'Pedro',
                'apellidos': 'Silva',
                'cargo': 'Jefe de Laboratorio',
                'area_id': 3,  # Laboratorio
                'roles': ['Solicitante']
            }
        ]
        
        print("🔐 Creando usuarios predeterminados...")
        print("=" * 50)
        
        exitosos = 0
        for usuario_data in usuarios_default:
            if self.crear_usuario(**usuario_data):
                exitosos += 1
        
        print(f"\n✅ Se crearon {exitosos}/{len(usuarios_default)} usuarios exitosamente")
        
        if exitosos > 0:
            print("\n🔑 CREDENCIALES DE ACCESO:")
            print("=" * 50)
            for usuario_data in usuarios_default:
                print(f"👤 {usuario_data['username']}")
                print(f"   Contraseña: {usuario_data['password']}")
                print(f"   Rol: {', '.join(usuario_data['roles'])}")
                print(f"   Área: {usuario_data['cargo']}")
                print()
        
        print("⚠️ IMPORTANTE: Cambiar contraseñas en producción")
    
    def cambiar_password(self, username, nueva_password):
        """Cambia la contraseña de un usuario"""
        try:
            # Verificar que el usuario existe
            self.cursor.execute("SELECT id FROM usuarios WHERE username = %s", (username,))
            usuario = self.cursor.fetchone()
            
            if not usuario:
                print(f"❌ Usuario '{username}' no encontrado")
                return False
            
            # Encriptar nueva contraseña
            password_hash = self.encriptar_password(nueva_password)
            
            # Actualizar contraseña
            self.cursor.execute("""
                UPDATE usuarios 
                SET password_hash = %s, updated_at = CURRENT_TIMESTAMP
                WHERE username = %s
            """, (password_hash, username))
            
            self.connection.commit()
            print(f"✅ Contraseña de '{username}' actualizada exitosamente")
            return True
            
        except Error as e:
            print(f"❌ Error cambiando contraseña: {e}")
            return False
    
    def menu_principal(self):
        """Menú principal interactivo"""
        while True:
            print("\n" + "="*50)
            print("🔐 GESTOR DE USUARIOS CMMS IPEN")
            print("="*50)
            print("1. 📋 Listar usuarios existentes")
            print("2. 👤 Crear nuevo usuario")
            print("3. 🔑 Cambiar contraseña")
            print("4. 🎯 Crear usuarios predeterminados")
            print("5. 🧪 Verificar encriptación")
            print("0. 🚪 Salir")
            
            try:
                opcion = input("\n🎮 Selecciona una opción: ").strip()
                
                if opcion == "1":
                    self.listar_usuarios()
                    
                elif opcion == "2":
                    self.crear_usuario_interactivo()
                    
                elif opcion == "3":
                    self.cambiar_password_interactivo()
                    
                elif opcion == "4":
                    confirmar = input("¿Crear usuarios predeterminados? (s/N): ").lower()
                    if confirmar == 's':
                        self.crear_usuarios_predeterminados()
                    
                elif opcion == "5":
                    self.test_encriptacion()
                    
                elif opcion == "0":
                    break
                    
                else:
                    print("❌ Opción no válida")
                    
                input("\n⏸️ Presiona Enter para continuar...")
                
            except KeyboardInterrupt:
                print("\n\n👋 Saliendo...")
                break
            except Exception as e:
                print(f"❌ Error: {e}")
    
    def crear_usuario_interactivo(self):
        """Crea un usuario de forma interactiva"""
        print("\n👤 CREAR NUEVO USUARIO:")
        print("-" * 30)
        
        try:
            username = input("Usuario: ").strip()
            if not username:
                print("❌ El usuario es obligatorio")
                return
            
            password = getpass.getpass("Contraseña: ")
            if len(password) < 6:
                print("❌ La contraseña debe tener al menos 6 caracteres")
                return
            
            email = input("Email: ").strip()
            nombre = input("Nombre: ").strip()
            apellidos = input("Apellidos: ").strip()
            cargo = input("Cargo: ").strip()
            
            # Mostrar áreas disponibles
            self.cursor.execute("SELECT id, nombre FROM areas WHERE activo = TRUE ORDER BY nombre")
            areas = self.cursor.fetchall()
            
            print("\nÁreas disponibles:")
            for area in areas:
                print(f"  {area['id']}. {area['nombre']}")
            
            area_id = int(input("ID del área: "))
            
            # Mostrar roles disponibles
            self.cursor.execute("SELECT nombre FROM roles WHERE activo = TRUE ORDER BY nombre")
            roles_disponibles = [r['nombre'] for r in self.cursor.fetchall()]
            
            print("\nRoles disponibles:")
            for i, rol in enumerate(roles_disponibles, 1):
                print(f"  {i}. {rol}")
            
            roles_input = input("Roles (separados por coma, ej: 1,3): ").strip()
            roles = []
            for rol_num in roles_input.split(','):
                try:
                    idx = int(rol_num.strip()) - 1
                    if 0 <= idx < len(roles_disponibles):
                        roles.append(roles_disponibles[idx])
                except:
                    pass
            
            if not roles:
                print("❌ Debe asignar al menos un rol")
                return
            
            # Crear usuario
            self.crear_usuario(username, password, email, nombre, apellidos, cargo, area_id, roles)
            
        except ValueError:
            print("❌ ID de área inválido")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def cambiar_password_interactivo(self):
        """Cambia contraseña de forma interactiva"""
        print("\n🔑 CAMBIAR CONTRASEÑA:")
        print("-" * 30)
        
        username = input("Usuario: ").strip()
        if not username:
            print("❌ El usuario es obligatorio")
            return
        
        nueva_password = getpass.getpass("Nueva contraseña: ")
        if len(nueva_password) < 6:
            print("❌ La contraseña debe tener al menos 6 caracteres")
            return
        
        self.cambiar_password(username, nueva_password)
    
    def test_encriptacion(self):
        """Prueba el sistema de encriptación"""
        print("\n🧪 TEST DE ENCRIPTACIÓN:")
        print("-" * 30)
        
        password = "MiPassword123!"
        
        # Encriptar
        hash1 = self.encriptar_password(password)
        hash2 = self.encriptar_password(password)
        
        print(f"Password original: {password}")
        print(f"Hash 1: {hash1[:50]}...")
        print(f"Hash 2: {hash2[:50]}...")
        print(f"¿Hashes iguales?: {hash1 == hash2} (debe ser False)")
        print(f"¿Verificación 1?: {self.verificar_password(password, hash1)} (debe ser True)")
        print(f"¿Verificación 2?: {self.verificar_password(password, hash2)} (debe ser True)")
        print(f"¿Password incorrecta?: {self.verificar_password('incorrecta', hash1)} (debe ser False)")

def main():
    """Función principal"""
    gestor = GestorUsuarios()
    
    if gestor.conectar():
        try:
            gestor.menu_principal()
        finally:
            gestor.desconectar()
    else:
        print("❌ No se pudo conectar a la base de datos")

if __name__ == "__main__":
    main()