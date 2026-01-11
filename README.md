# Bitácora de Trading - Aplicación Web

Aplicación web para llevar un registro detallado de tus operaciones de trading con seguimiento de PnL, estadísticas y análisis emocional.

## 🚀 Ejecutar con Docker

### Prerequisitos
- Docker
- Docker Compose

### Instrucciones

1. **Construir y ejecutar la aplicación:**
```bash
docker-compose up -d
```

2. **Acceder a la aplicación:**
Abre tu navegador en: http://localhost:5000

3. **Ver logs:**
```bash
docker-compose logs -f
```

4. **Detener la aplicación:**
```bash
docker-compose down
```

5. **Reiniciar la aplicación:**
```bash
docker-compose restart
```

### Persistencia de Datos
La base de datos se guarda en el directorio `./data/` y se mantiene entre reinicios del contenedor.

## 📊 Características

- **Dashboard** con estadísticas en tiempo real
- **Registro de operaciones** con plan vs ejecución real
- **Cálculo automático** de Risk/Reward y PnL
- **Seguimiento emocional** (antes, durante y después)
- **Estadísticas detalladas** y análisis por activo
- **Exportar a Excel** todas las operaciones

## 🛠️ Ejecutar sin Docker (local)

```bash
# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar
python app.py
```

## 📝 Uso

1. **Nueva Operación**: Registra la entrada con tu plan de trading
2. **Cerrar Operación**: Registra la salida y reflexiona sobre el resultado
3. **Ver Estadísticas**: Analiza tu rendimiento general
4. **Exportar**: Descarga tu bitácora completa en Excel
