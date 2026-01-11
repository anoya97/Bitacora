"""
Launcher para Bitácora Trading
Este script automatiza el inicio de la aplicación:
1. Verifica que Docker esté instalado y corriendo
2. Inicia Docker Desktop si no está corriendo
3. Ejecuta docker-compose up
4. Abre la aplicación en el navegador
"""

import subprocess
import time
import webbrowser
import os
import sys
import tkinter as tk
from tkinter import messagebox
from pathlib import Path


def show_message(title, message, type="info"):
    """Muestra un mensaje en una ventana emergente"""
    root = tk.Tk()
    root.withdraw()
    if type == "error":
        messagebox.showerror(title, message)
    elif type == "warning":
        messagebox.showwarning(title, message)
    else:
        messagebox.showinfo(title, message)
    root.destroy()


def is_docker_running():
    """Verifica si Docker está corriendo"""
    try:
        result = subprocess.run(
            ["docker", "info"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=5
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def start_docker_desktop():
    """Inicia Docker Desktop en Windows"""
    try:
        # Rutas comunes de Docker Desktop en Windows
        docker_paths = [
            r"C:\Program Files\Docker\Docker\Docker Desktop.exe",
            r"C:\Program Files (x86)\Docker\Docker\Docker Desktop.exe",
            os.path.expandvars(r"%ProgramFiles%\Docker\Docker\Docker Desktop.exe"),
        ]
        
        docker_exe = None
        for path in docker_paths:
            if os.path.exists(path):
                docker_exe = path
                break
        
        if not docker_exe:
            show_message(
                "Error",
                "No se encontró Docker Desktop instalado.\n\n"
                "Por favor, instala Docker Desktop desde:\n"
                "https://www.docker.com/products/docker-desktop",
                "error"
            )
            return False
        
        # Iniciar Docker Desktop
        subprocess.Popen([docker_exe])
        
        # Esperar a que Docker inicie (máximo 60 segundos)
        show_message(
            "Iniciando Docker",
            "Docker Desktop se está iniciando...\n"
            "Esto puede tomar unos segundos."
        )
        
        for i in range(60):
            time.sleep(2)
            if is_docker_running():
                return True
        
        show_message(
            "Error",
            "Docker Desktop tardó demasiado en iniciarse.\n"
            "Por favor, inícialo manualmente y vuelve a ejecutar este programa.",
            "error"
        )
        return False
        
    except Exception as e:
        show_message(
            "Error",
            f"Error al iniciar Docker Desktop:\n{str(e)}",
            "error"
        )
        return False


def stop_existing_containers():
    """Detiene contenedores existentes del proyecto"""
    try:
        subprocess.run(
            ["docker-compose", "down"],
            capture_output=True,
            encoding='utf-8',
            errors='replace',
            cwd=get_app_directory()
        )
    except:
        pass


def start_application():
    """Inicia la aplicación con docker-compose"""
    app_dir = get_app_directory()
    
    try:
        # Detener contenedores previos
        stop_existing_containers()
        
        # Crear una ventana de consola para mostrar los logs
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        
        # Iniciar docker-compose
        process = subprocess.Popen(
            ["docker-compose", "up", "--build"],
            cwd=app_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',
            errors='replace',
            bufsize=1,
            universal_newlines=True
        )
        
        # Esperar a que la aplicación esté lista
        print("Iniciando Bitácora Trading...")
        print("Espera mientras se construye y levanta el contenedor...\n")
        
        app_ready = False
        timeout = 120  # 2 minutos de timeout
        start_time = time.time()
        
        for line in process.stdout:
            print(line, end='')
            
            # Buscar indicadores de que la app está lista
            if "Running on" in line or "WARNING" in line or "* Serving Flask app" in line:
                app_ready = True
                break
            
            # Timeout
            if time.time() - start_time > timeout:
                print("\nTimeout esperando que la aplicación inicie.")
                break
        
        if app_ready:
            time.sleep(3)  # Esperar un poco más para asegurar que todo esté listo
            return True
        else:
            return False
            
    except FileNotFoundError:
        show_message(
            "Error",
            "No se encontró docker-compose.\n\n"
            "Asegúrate de que Docker Desktop está correctamente instalado.",
            "error"
        )
        return False
    except Exception as e:
        show_message(
            "Error",
            f"Error al iniciar la aplicación:\n{str(e)}",
            "error"
        )
        return False


def open_browser():
    """Abre el navegador con la aplicación"""
    url = "http://localhost:5099"
    print(f"\nAbriendo navegador en {url}...")
    time.sleep(2)
    webbrowser.open(url)


def get_app_directory():
    """Obtiene el directorio de la aplicación"""
    if getattr(sys, 'frozen', False):
        # Si está ejecutándose como .exe
        return os.path.dirname(sys.executable)
    else:
        # Si está ejecutándose como script
        return os.path.dirname(os.path.abspath(__file__))


def main():
    """Función principal"""
    print("=" * 50)
    print("  BITÁCORA TRADING - LAUNCHER")
    print("=" * 50)
    print()
    
    # Cambiar al directorio de la aplicación
    app_dir = get_app_directory()
    os.chdir(app_dir)
    print(f"Directorio de trabajo: {app_dir}\n")
    
    # Paso 1: Verificar Docker
    print("1. Verificando Docker...")
    if not is_docker_running():
        print("   Docker no está corriendo. Intentando iniciar Docker Desktop...")
        if not start_docker_desktop():
            print("\n❌ No se pudo iniciar Docker.")
            input("\nPresiona Enter para salir...")
            sys.exit(1)
        print("   ✓ Docker Desktop iniciado correctamente")
    else:
        print("   ✓ Docker ya está corriendo")
    
    # Paso 2: Iniciar aplicación
    print("\n2. Iniciando la aplicación...")
    if not start_application():
        print("\n❌ Error al iniciar la aplicación.")
        input("\nPresiona Enter para salir...")
        sys.exit(1)
    
    print("   ✓ Aplicación iniciada correctamente")
    
    # Paso 3: Abrir navegador
    print("\n3. Abriendo navegador...")
    open_browser()
    print("   ✓ Navegador abierto")
    
    print("\n" + "=" * 50)
    print("  ✓ APLICACIÓN LISTA")
    print("=" * 50)
    print("\nLa aplicación está corriendo en: http://localhost:5099")
    print("\nPara detener la aplicación:")
    print("  - Cierra esta ventana")
    print("  - O presiona Ctrl+C")
    print("\n" + "=" * 50)
    
    # Mantener el script corriendo
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nDeteniendo la aplicación...")
        stop_existing_containers()
        print("Aplicación detenida. ¡Hasta luego!")


if __name__ == "__main__":
    main()
