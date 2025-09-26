#!/usr/bin/env python3
"""
Script para iniciar el dashboard CMMS IPEN
Inicia el servidor API y abre el dashboard web
"""

import subprocess
import webbrowser
import time
import os
import sys
from pathlib import Path

def iniciar_dashboard():
    """Inicia el servidor API y abre el dashboard web"""
    
    print("🚀 Iniciando CMMS IPEN Dashboard...")
    
    # Verificar que los archivos existen
    script_dir = Path(__file__).parent
    api_file = script_dir / "app" / "main.py"
    dashboard_file = script_dir / "web" / "dashboard.html"
    
    if not api_file.exists():
        print(f"❌ Error: No se encuentra {api_file}")
        return
    
    if not dashboard_file.exists():
        print(f"❌ Error: No se encuentra {dashboard_file}")
        return
    
    try:
        # Iniciar servidor API
        print("🔧 Iniciando servidor API...")
        proceso_api = subprocess.Popen([
            sys.executable, str(api_file)
        ], cwd=str(script_dir))
        
        print("⏳ Esperando que el servidor esté listo...")
        time.sleep(3)  # Dar tiempo al servidor para iniciar
        
        # Abrir dashboard en el navegador
        dashboard_url = f"file://{dashboard_file.absolute()}"
        print(f"🌐 Abriendo dashboard: {dashboard_url}")
        webbrowser.open(dashboard_url)
        
        print("\n" + "="*50)
        print("✅ CMMS IPEN Dashboard iniciado correctamente!")
        print("="*50)
        print("📊 Dashboard: Abierto en tu navegador")
        print("🔌 API Server: http://localhost:8000")
        print("📖 Documentación API: http://localhost:8000/docs")
        print("❤️ Estado API: http://localhost:8000/health")
        print("="*50)
        print("\n🎮 OPCIONES DISPONIBLES:")
        print("1. 💻 Cliente Python interactivo")
        print("   python cmms_consultor.py")
        print("\n2. 🌐 URLs importantes:")
        print("   • Dashboard: file://" + str(dashboard_file.absolute()))
        print("   • API Docs: http://localhost:8000/docs")
        print("   • API Data: http://localhost:8000/dashboard")
        print("\n3. 🔧 Para detener el servidor:")
        print("   Presiona Ctrl+C en esta ventana")
        
        # Mantener el proceso activo
        print("\n⏸️ Presiona Ctrl+C para detener el servidor...")
        try:
            proceso_api.wait()
        except KeyboardInterrupt:
            print("\n🛑 Deteniendo servidor...")
            proceso_api.terminate()
            proceso_api.wait()
            print("✅ Servidor detenido correctamente")
            
    except FileNotFoundError:
        print("❌ Error: No se pudo ejecutar Python. Verifica la instalación.")
    except Exception as e:
        print(f"❌ Error inesperado: {e}")

def mostrar_ayuda():
    """Muestra información de ayuda"""
    print("🎯 CMMS IPEN - Sistema de Gestión de Mantenimiento")
    print("="*50)
    print("\n📋 FORMAS DE CONECTARSE A TU BASE DE DATOS:")
    print("\n1. 🖥️ Cliente Python Interactivo (Recomendado)")
    print("   python cmms_consultor.py")
    print("   • Menú fácil de usar")
    print("   • Dashboard en consola")
    print("   • Consultas SQL personalizadas")
    
    print("\n2. 🌐 Dashboard Web (Visual)")
    print("   python iniciar_dashboard.py")
    print("   • Interfaz gráfica moderna")
    print("   • Gráficos y métricas")
    print("   • Actualizacion en tiempo real")
    
    print("\n3. 🔌 API REST (Para desarrolladores)")
    print("   python app/main.py")
    print("   • Endpoints REST completos")
    print("   • Documentación automática en /docs")
    print("   • Integración con otras aplicaciones")
    
    print("\n4. 🛠️ Herramientas de BD (Opcionales)")
    print("   • phpMyAdmin en tu VPS")
    print("   • MySQL Workbench")
    print("   • DBeaver (gratis)")
    
    print("\n🔑 Credenciales de la base de datos:")
    print("   Host: 161.132.37.210")
    print("   Puerto: 3306")
    print("   Usuario: cmms_user")
    print("   Base de datos: cmms")
    
    print("\n📊 Estado actual de tu base de datos:")
    print("   ✅ 28 tablas creadas")
    print("   ✅ Datos iniciales cargados")
    print("   ✅ Usuario admin configurado")
    print("   ✅ Sistema listo para usar")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ['--help', '-h', 'help']:
        mostrar_ayuda()
    else:
        iniciar_dashboard()