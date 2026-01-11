# Instrucciones para crear el ejecutable de Bitácora Trading

## Requisitos previos
- Python 3.8 o superior instalado
- Docker Desktop instalado en Windows

## Pasos para crear el .exe

### 1. Instalar PyInstaller
Abre PowerShell en este directorio y ejecuta:
```powershell
pip install pyinstaller
```

### 2. Crear el ejecutable
Ejecuta el siguiente comando:
```powershell
pyinstaller --onefile --noconsole --name "Bitacora-Trading" --icon=NONE launcher.py
```

O si prefieres ver la consola (recomendado para debugging):
```powershell
pyinstaller --onefile --name "Bitacora-Trading" launcher.py
```

### 3. Encontrar el ejecutable
El archivo .exe se creará en la carpeta `dist/`

### 4. Distribución

#### Opción A: Copiar todo junto (recomendado)
Crea una carpeta para tu padre con:
- El archivo `Bitacora-Trading.exe` (desde la carpeta `dist/`)
- El archivo `docker-compose.yml`
- El archivo `Dockerfile`
- La carpeta `templates/`
- La carpeta `data/` (se creará automáticamente si no existe)
- El archivo `app.py`
- El archivo `bitacora.py`
- El archivo `requirements.txt`

#### Opción B: Colocar el .exe en este directorio
Simplemente copia el `Bitacora-Trading.exe` desde `dist/` a este mismo directorio.

## Uso del ejecutable

1. Hacer doble clic en `Bitacora-Trading.exe`
2. El programa automáticamente:
   - Verificará si Docker está corriendo
   - Iniciará Docker Desktop si es necesario
   - Ejecutará `docker-compose up`
   - Abrirá el navegador en http://localhost:5099

## Solución de problemas

### "Docker no está instalado"
- Instala Docker Desktop desde: https://www.docker.com/products/docker-desktop

### "Error al iniciar Docker Desktop"
- Inicia Docker Desktop manualmente primero
- Espera a que esté completamente iniciado (el icono de Docker en la bandeja del sistema debe estar verde)
- Vuelve a ejecutar el .exe

### "Error al iniciar la aplicación"
- Asegúrate de que todos los archivos necesarios están en el mismo directorio que el .exe
- Verifica que Docker Desktop esté corriendo correctamente

## Notas adicionales

- El ejecutable debe estar en el mismo directorio que `docker-compose.yml` y los demás archivos de la aplicación
- La primera vez que se ejecute, Docker descargará las imágenes necesarias (puede tardar unos minutos)
- Para detener la aplicación, simplemente cierra la ventana del launcher o presiona Ctrl+C
