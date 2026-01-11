# 📊 Bitácora Trading - Guía Rápida

## 🚀 Cómo usar la aplicación

### Forma más fácil (con el ejecutable)

1. **Haz doble clic** en `Bitacora-Trading.exe`
2. **Espera** unos segundos mientras se inicia
3. **Listo** - La aplicación se abrirá automáticamente en tu navegador

### ⚠️ Requisitos

- **Docker Desktop** debe estar instalado
  - Si no lo tienes: [Descargar Docker Desktop](https://www.docker.com/products/docker-desktop)
  - La primera vez que lo instales, reinicia el ordenador

### ❓ Problemas comunes

#### "Docker no está instalado"
- Descarga e instala Docker Desktop desde el enlace de arriba
- Reinicia el ordenador después de instalarlo

#### "Docker no se inicia"
- Abre Docker Desktop manualmente (icono en el escritorio)
- Espera a que el icono de la ballena en la barra de tareas esté quieto
- Vuelve a hacer doble clic en `Bitacora-Trading.exe`

#### "La aplicación no abre"
- Asegúrate de que todos los archivos están en la misma carpeta
- Cierra el programa (Ctrl+C en la ventana negra) e inténtalo de nuevo

### 🛑 Cómo cerrar la aplicación

- **Cierra la ventana negra** que se abre con el programa
- O presiona **Ctrl+C** en esa ventana

### 📱 Acceder a la aplicación

Una vez iniciada, puedes acceder en:
- **http://localhost:5099**

Si cierras el navegador por accidente, solo vuelve a abrir esa dirección.

---

## 🔧 Para desarrolladores

### Crear el ejecutable (solo necesitas hacer esto una vez)

**Opción 1: Automático (recomendado)**
```powershell
.\crear-exe.ps1
```

**Opción 2: Manual**
```powershell
pip install pyinstaller
pyinstaller --onefile --name "Bitacora-Trading" launcher.py
```

El ejecutable estará en la carpeta `dist/`

### Archivos necesarios junto al .exe

Asegúrate de que estos archivos estén en la misma carpeta que el .exe:
- `docker-compose.yml`
- `Dockerfile`
- `app.py`
- `bitacora.py`
- `requirements.txt`
- Carpeta `templates/`
- Carpeta `data/` (se crea automáticamente)

### Más información

Consulta [INSTRUCCIONES-EXE.md](INSTRUCCIONES-EXE.md) para detalles técnicos.
