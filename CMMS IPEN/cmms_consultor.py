#!/usr/bin/env python3
"""
Cliente interactivo para consultar la base de datos CMMS IPEN
Permite ejecutar consultas comunes y ver el estado del sistema
"""

import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta
import json

class CMSConsultor:
    def __init__(self):
        load_dotenv()
        self.config = {
            'host': os.getenv('DB_HOST'),
            'port': int(os.getenv('DB_PORT', 3306)),
            'user': os.getenv('DB_USER'),
            'password': os.getenv('DB_PASSWORD'),
            'database': os.getenv('DB_NAME'),
        }
        self.connection = None
        self.cursor = None
    
    def conectar(self):
        """Establece conexión con la base de datos"""
        try:
            self.connection = mysql.connector.connect(**self.config)
            self.cursor = self.connection.cursor()
            print(f"✅ Conectado a CMMS en {self.config['host']}")
            return True
        except Error as e:
            print(f"❌ Error de conexión: {e}")
            return False
    
    def desconectar(self):
        """Cierra la conexión"""
        if self.cursor:
            self.cursor.close()
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("🔌 Conexión cerrada")
    
    def dashboard_resumen(self):
        """Muestra un resumen tipo dashboard"""
        print("\n" + "="*60)
        print("🎯 DASHBOARD CMMS IPEN")
        print("="*60)
        
        # Equipos por estado
        print("\n📊 EQUIPOS POR ESTADO:")
        self.cursor.execute("""
            SELECT estado, COUNT(*) as cantidad
            FROM equipos 
            WHERE activo = TRUE
            GROUP BY estado
        """)
        equipos_estado = self.cursor.fetchall()
        
        if equipos_estado:
            for estado, cantidad in equipos_estado:
                print(f"  • {estado.title()}: {cantidad}")
        else:
            print("  📝 No hay equipos registrados aún")
        
        # Órdenes de trabajo por estado
        print("\n📋 ÓRDENES DE TRABAJO:")
        self.cursor.execute("""
            SELECT eo.nombre, COUNT(ot.id) as cantidad
            FROM estados_orden eo
            LEFT JOIN ordenes_trabajo ot ON eo.id = ot.estado_id AND ot.activo = TRUE
            GROUP BY eo.id, eo.nombre
            ORDER BY eo.orden_visualizacion
        """)
        ordenes_estado = self.cursor.fetchall()
        
        for estado, cantidad in ordenes_estado:
            emoji = "🔄" if "proceso" in estado.lower() else "✅" if "completada" in estado.lower() else "⏳"
            print(f"  {emoji} {estado}: {cantidad}")
        
        # Stock crítico
        print("\n📦 INVENTARIO:")
        self.cursor.execute("""
            SELECT COUNT(*) as total_repuestos,
                   SUM(CASE WHEN stock_actual <= stock_minimo THEN 1 ELSE 0 END) as stock_critico,
                   SUM(stock_actual * precio_unitario) as valor_total
            FROM repuestos 
            WHERE activo = TRUE
        """)
        stock_info = self.cursor.fetchone()
        
        if stock_info and stock_info[0] > 0:
            print(f"  📊 Total repuestos: {stock_info[0]}")
            print(f"  ⚠️ Stock crítico: {stock_info[1]}")
            print(f"  💰 Valor inventario: ${stock_info[2]:,.2f}" if stock_info[2] else "  💰 Valor inventario: $0.00")
        else:
            print("  📝 No hay repuestos registrados aún")
        
        # Usuarios activos
        print("\n👥 USUARIOS:")
        self.cursor.execute("""
            SELECT COUNT(*) as total_usuarios,
                   COUNT(CASE WHEN ultimo_acceso >= DATE_SUB(NOW(), INTERVAL 30 DAY) THEN 1 END) as activos_mes
            FROM usuarios 
            WHERE activo = TRUE
        """)
        usuarios_info = self.cursor.fetchone()
        print(f"  👤 Total usuarios: {usuarios_info[0]}")
        print(f"  🟢 Activos último mes: {usuarios_info[1]}")
        
    def listar_equipos(self, limite=10):
        """Lista los equipos registrados"""
        print(f"\n🔧 EQUIPOS REGISTRADOS (últimos {limite}):")
        self.cursor.execute("""
            SELECT e.codigo, e.nombre, te.nombre as tipo, a.nombre as area, e.estado
            FROM equipos e
            JOIN tipos_equipo te ON e.tipo_equipo_id = te.id
            JOIN areas a ON e.area_id = a.id
            WHERE e.activo = TRUE
            ORDER BY e.created_at DESC
            LIMIT %s
        """, (limite,))
        
        equipos = self.cursor.fetchall()
        if equipos:
            for codigo, nombre, tipo, area, estado in equipos:
                estado_emoji = "🟢" if estado == "operativo" else "🔴" if estado == "fuera_servicio" else "🟡"
                print(f"  {estado_emoji} {codigo} - {nombre}")
                print(f"      Tipo: {tipo} | Área: {area} | Estado: {estado}")
        else:
            print("  📝 No hay equipos registrados")
    
    def listar_ordenes(self, limite=10):
        """Lista las órdenes de trabajo"""
        print(f"\n📋 ÓRDENES DE TRABAJO (últimas {limite}):")
        self.cursor.execute("""
            SELECT ot.numero, ot.titulo, eo.nombre as estado, e.codigo as equipo,
                   ot.prioridad, ot.fecha_programada
            FROM ordenes_trabajo ot
            JOIN estados_orden eo ON ot.estado_id = eo.id
            JOIN equipos e ON ot.equipo_id = e.id
            WHERE ot.activo = TRUE
            ORDER BY ot.created_at DESC
            LIMIT %s
        """, (limite,))
        
        ordenes = self.cursor.fetchall()
        if ordenes:
            for numero, titulo, estado, equipo, prioridad, fecha in ordenes:
                prioridad_emoji = "🔴" if prioridad in ["urgente", "critica"] else "🟡" if prioridad == "alta" else "🟢"
                print(f"  {prioridad_emoji} {numero} - {titulo}")
                print(f"      Equipo: {equipo} | Estado: {estado} | Prioridad: {prioridad}")
                if fecha:
                    print(f"      Programada: {fecha}")
        else:
            print("  📝 No hay órdenes de trabajo")
    
    def estadisticas_mantenimiento(self):
        """Muestra estadísticas de mantenimiento"""
        print("\n📊 ESTADÍSTICAS DE MANTENIMIENTO:")
        
        # Planes activos
        self.cursor.execute("""
            SELECT COUNT(*) as total_planes,
                   COUNT(CASE WHEN proximo_mantenimiento <= CURDATE() THEN 1 END) as vencidos,
                   COUNT(CASE WHEN proximo_mantenimiento BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL 7 DAY) THEN 1 END) as proximos
            FROM planes_mantenimiento
            WHERE activo = TRUE
        """)
        stats = self.cursor.fetchone()
        
        print(f"  📅 Total planes: {stats[0]}")
        print(f"  ⚠️ Vencidos: {stats[1]}")
        print(f"  📍 Próximos (7 días): {stats[2]}")
        
        # Frecuencias más usadas
        print("\n🔄 FRECUENCIAS MÁS UTILIZADAS:")
        self.cursor.execute("""
            SELECT f.nombre, COUNT(pm.id) as uso
            FROM frecuencias f
            LEFT JOIN planes_mantenimiento pm ON f.id = pm.frecuencia_id AND pm.activo = TRUE
            GROUP BY f.id, f.nombre
            ORDER BY uso DESC
            LIMIT 5
        """)
        frecuencias = self.cursor.fetchall()
        
        for nombre, uso in frecuencias:
            print(f"  • {nombre}: {uso} planes")
    
    def alertas_pendientes(self):
        """Muestra alertas y notificaciones pendientes"""
        print("\n🔔 ALERTAS PENDIENTES:")
        
        # Mantenimientos vencidos
        self.cursor.execute("""
            SELECT e.codigo, e.nombre, pm.nombre as plan, pm.proximo_mantenimiento
            FROM planes_mantenimiento pm
            JOIN equipos e ON pm.equipo_id = e.id
            WHERE pm.activo = TRUE 
            AND pm.proximo_mantenimiento <= CURDATE()
            ORDER BY pm.proximo_mantenimiento
            LIMIT 5
        """)
        vencidos = self.cursor.fetchall()
        
        if vencidos:
            print("  ⚠️ MANTENIMIENTOS VENCIDOS:")
            for codigo, nombre, plan, fecha in vencidos:
                dias_vencido = (datetime.now().date() - fecha).days if fecha else 0
                print(f"    🔴 {codigo} - {nombre}")
                print(f"        Plan: {plan} | Vencido hace {dias_vencido} días")
        else:
            print("  ✅ No hay mantenimientos vencidos")
        
        # Stock bajo
        self.cursor.execute("""
            SELECT codigo, nombre, stock_actual, stock_minimo
            FROM repuestos
            WHERE activo = TRUE 
            AND stock_actual <= stock_minimo
            AND stock_minimo > 0
            ORDER BY (stock_actual - stock_minimo)
            LIMIT 5
        """)
        stock_bajo = self.cursor.fetchall()
        
        if stock_bajo:
            print("\n  📦 STOCK CRÍTICO:")
            for codigo, nombre, actual, minimo in stock_bajo:
                print(f"    🟡 {codigo} - {nombre}")
                print(f"        Stock: {actual} | Mínimo: {minimo}")
        else:
            print("\n  ✅ Stock en niveles normales")
    
    def consulta_personalizada(self, query):
        """Ejecuta una consulta SQL personalizada"""
        try:
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            
            # Obtener nombres de columnas
            columnas = [desc[0] for desc in self.cursor.description]
            
            print(f"\n📊 RESULTADOS ({len(resultados)} filas):")
            if resultados:
                # Mostrar cabeceras
                print("  " + " | ".join(columnas))
                print("  " + "-" * (len(" | ".join(columnas))))
                
                # Mostrar datos
                for fila in resultados:
                    fila_str = []
                    for valor in fila:
                        if valor is None:
                            fila_str.append("NULL")
                        else:
                            fila_str.append(str(valor))
                    print("  " + " | ".join(fila_str))
            else:
                print("  No hay resultados")
                
        except Error as e:
            print(f"❌ Error en consulta: {e}")
    
    def menu_principal(self):
        """Menú principal interactivo"""
        while True:
            print("\n" + "="*50)
            print("🎯 CMMS IPEN - CONSULTOR")
            print("="*50)
            print("1. 📊 Dashboard resumen")
            print("2. 🔧 Listar equipos")
            print("3. 📋 Listar órdenes de trabajo")
            print("4. 📅 Estadísticas mantenimiento")
            print("5. 🔔 Alertas pendientes")
            print("6. 💻 Consulta personalizada")
            print("7. 🔄 Reconectar")
            print("0. 🚪 Salir")
            
            try:
                opcion = input("\n🎮 Selecciona una opción: ").strip()
                
                if opcion == "1":
                    self.dashboard_resumen()
                elif opcion == "2":
                    limite = input("📝 Límite (10): ").strip() or "10"
                    self.listar_equipos(int(limite))
                elif opcion == "3":
                    limite = input("📝 Límite (10): ").strip() or "10"
                    self.listar_ordenes(int(limite))
                elif opcion == "4":
                    self.estadisticas_mantenimiento()
                elif opcion == "5":
                    self.alertas_pendientes()
                elif opcion == "6":
                    print("\n💻 Ingresa tu consulta SQL:")
                    print("Ejemplos:")
                    print("  SELECT COUNT(*) FROM equipos;")
                    print("  SELECT * FROM usuarios WHERE activo = TRUE;")
                    query = input("SQL> ").strip()
                    if query:
                        self.consulta_personalizada(query)
                elif opcion == "7":
                    self.desconectar()
                    if self.conectar():
                        print("✅ Reconectado exitosamente")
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

def main():
    """Función principal"""
    consultor = CMSConsultor()
    
    if consultor.conectar():
        try:
            consultor.menu_principal()
        finally:
            consultor.desconectar()
    else:
        print("❌ No se pudo conectar a la base de datos")

if __name__ == "__main__":
    main()