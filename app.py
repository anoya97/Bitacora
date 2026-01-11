from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pandas as pd
from io import BytesIO
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'tu-clave-secreta-aqui')

# Configurar la base de datos para que se persista en un volumen
db_path = os.path.join(os.path.dirname(__file__), 'data', 'bitacora.db')
os.makedirs(os.path.dirname(db_path), exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo de datos
class Operacion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    hora_entrada = db.Column(db.String(10))  # HH:MM
    hora_salida = db.Column(db.String(10))  # HH:MM
    
    # Básicos
    activo = db.Column(db.String(20), nullable=False)  # BTC, ETH, AAPL, TSLA, EUR/USD
    mercado = db.Column(db.String(50))  # Criptos, Acciones, Forex, Opciones
    tipo = db.Column(db.String(10), nullable=False)  # Long o Short
    estilo = db.Column(db.String(20))  # Scalp, Day, Swing, Mediano Plazo
    marco_temporal = db.Column(db.String(20))  # 1m, 5m, 15m, 1H, 4H, Diario
    
    # Plan de la operación
    motivo_entrada = db.Column(db.Text)  # Por qué entras
    setup_tecnico = db.Column(db.String(100))  # ruptura, pullback, FVG, SMC, EMA bounce, volumen
    contexto_mercado = db.Column(db.String(100))  # tendencia, rango, volatilidad
    
    # Precios planificados
    precio_entrada_plan = db.Column(db.Float)
    sl_plan = db.Column(db.Float)  # Stop Loss planificado
    tp_plan = db.Column(db.Float)  # Take Profit planificado
    
    # Precios reales
    precio_entrada_real = db.Column(db.Float, nullable=False)
    sl_real = db.Column(db.Float)
    tp_real = db.Column(db.Float)
    precio_salida = db.Column(db.Float)
    
    cantidad = db.Column(db.Float, nullable=False)
    comisiones = db.Column(db.Float, default=0)
    
    # Opciones sobre Acciones
    tipo_opcion = db.Column(db.String(10))  # Call o Put
    operacion_opcion = db.Column(db.String(20))  # Compra o Venta
    strike = db.Column(db.Float)
    expiracion = db.Column(db.Date)
    prima_pagada = db.Column(db.Float)
    prima_cobrada = db.Column(db.Float)
    iv = db.Column(db.Float)  # Implied Volatility
    delta = db.Column(db.Float)
    theta = db.Column(db.Float)
    vega = db.Column(db.Float)
    fecha_rollover = db.Column(db.Date)
    tipo_rollover = db.Column(db.String(20))  # Up, Down, Out, Forward
    prima_rollover = db.Column(db.Float)
    estrategia_opcion = db.Column(db.String(50))  # Long Call, Covered Call, Iron Condor, etc
    riesgo_maximo = db.Column(db.Float)
    beneficio_maximo = db.Column(db.Float)
    
    # Resultado
    resultado = db.Column(db.String(20))  # Ganancia, Pérdida, Break Even
    pnl = db.Column(db.Float)  # Profit and Loss en $
    pnl_porcentaje = db.Column(db.Float)  # % ganancia/pérdida
    
    # Gestión y emociones
    porcentaje_arriesgado = db.Column(db.Float)
    seguiste_plan = db.Column(db.Boolean)
    emocion_antes = db.Column(db.String(50))
    emocion_durante = db.Column(db.String(50))
    emocion_despues = db.Column(db.String(50))
    
    # Notas
    notas = db.Column(db.Text)
    que_salio_bien = db.Column(db.Text)
    que_salio_mal = db.Column(db.Text)
    mejora_proxima = db.Column(db.Text)
    
    fecha_cierre = db.Column(db.DateTime)
    estado = db.Column(db.String(20), default='Abierta')  # Abierta, Cerrada
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def rr_plan(self):
        """Calcula el Risk/Reward planificado"""
        if self.precio_entrada_plan and self.sl_plan and self.tp_plan:
            riesgo = abs(self.precio_entrada_plan - self.sl_plan)
            if riesgo > 0:
                beneficio = abs(self.tp_plan - self.precio_entrada_plan)
                return round(beneficio / riesgo, 2)
        return None

    @property
    def rr_real(self):
        """Calcula el Risk/Reward real"""
        if self.precio_entrada_real and self.sl_real and self.precio_salida:
            riesgo = abs(self.precio_entrada_real - self.sl_real)
            if riesgo > 0:
                beneficio = abs(self.precio_salida - self.precio_entrada_real)
                return round(beneficio / riesgo, 2)
        return None

# Crear tablas
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    """Dashboard principal"""
    # Estadísticas generales
    total_ops = Operacion.query.filter_by(estado='Cerrada').count()
    ops_ganadoras = Operacion.query.filter_by(resultado='Ganancia').count()
    ops_perdedoras = Operacion.query.filter_by(resultado='Pérdida').count()
    ops_abiertas = Operacion.query.filter_by(estado='Abierta').count()
    
    # PnL total
    pnl_total = db.session.query(db.func.sum(Operacion.pnl)).scalar() or 0
    pnl_promedio = db.session.query(db.func.avg(Operacion.pnl)).filter(Operacion.pnl.isnot(None)).scalar() or 0
    
    # Win rate
    win_rate = (ops_ganadoras / total_ops * 100) if total_ops > 0 else 0
    
    # Mejor y peor operación
    mejor_op = Operacion.query.filter(Operacion.pnl.isnot(None)).order_by(Operacion.pnl.desc()).first()
    peor_op = Operacion.query.filter(Operacion.pnl.isnot(None)).order_by(Operacion.pnl.asc()).first()
    
    # Últimas operaciones
    ultimas_ops = Operacion.query.order_by(Operacion.fecha.desc()).limit(5).all()
    
    # PnL por mes (últimos 6 meses)
    operaciones_cerradas = Operacion.query.filter_by(estado='Cerrada').order_by(Operacion.fecha_cierre.desc()).limit(100).all()
    
    stats = {
        'total_operaciones': total_ops,
        'ganadoras': ops_ganadoras,
        'perdedoras': ops_perdedoras,
        'abiertas': ops_abiertas,
        'pnl_total': round(pnl_total, 2),
        'pnl_promedio': round(pnl_promedio, 2),
        'win_rate': round(win_rate, 1),
        'mejor_operacion': mejor_op,
        'peor_operacion': peor_op
    }
    
    return render_template('index.html', operaciones=ultimas_ops, stats=stats)

@app.route('/operaciones')
def listar_operaciones():
    """Lista todas las operaciones con posibilidad de agregar nuevas"""
    operaciones = Operacion.query.order_by(Operacion.fecha.desc()).all()
    return render_template('operaciones.html', operaciones=operaciones)

@app.route('/api/operacion/<int:id>')
def get_operacion(id):
    """API para obtener los datos de una operación en formato JSON"""
    operacion = Operacion.query.get_or_404(id)
    return jsonify({
        'id': operacion.id,
        'fecha': operacion.fecha.isoformat() if operacion.fecha else None,
        'hora_entrada': operacion.hora_entrada,
        'hora_salida': operacion.hora_salida,
        'activo': operacion.activo,
        'mercado': operacion.mercado,
        'tipo': operacion.tipo,
        'estilo': operacion.estilo,
        'marco_temporal': operacion.marco_temporal,
        'motivo_entrada': operacion.motivo_entrada,
        'setup_tecnico': operacion.setup_tecnico,
        'contexto_mercado': operacion.contexto_mercado,
        'precio_entrada_plan': operacion.precio_entrada_plan,
        'sl_plan': operacion.sl_plan,
        'tp_plan': operacion.tp_plan,
        'precio_entrada_real': operacion.precio_entrada_real,
        'sl_real': operacion.sl_real,
        'tp_real': operacion.tp_real,
        'precio_salida': operacion.precio_salida,
        'cantidad': operacion.cantidad,
        'comisiones': operacion.comisiones,
        'tipo_opcion': operacion.tipo_opcion,
        'operacion_opcion': operacion.operacion_opcion,
        'strike': operacion.strike,
        'expiracion': operacion.expiracion.isoformat() if operacion.expiracion else None,
        'prima_pagada': operacion.prima_pagada,
        'prima_cobrada': operacion.prima_cobrada,
        'iv': operacion.iv,
        'delta': operacion.delta,
        'theta': operacion.theta,
        'vega': operacion.vega,
        'estrategia_opcion': operacion.estrategia_opcion,
        'notas': operacion.notas,
        'resultado': operacion.resultado,
        'pnl': operacion.pnl,
        'pnl_porcentaje': operacion.pnl_porcentaje
    })

@app.route('/operacion/nueva', methods=['POST'])
def nueva_operacion():
    """Crear nueva operación (API endpoint)"""
    try:
        fecha_str = request.form.get('fecha')
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d') if fecha_str else datetime.now()
        
        # Determinar si es una operación cerrada o abierta
        precio_salida = request.form.get('precio_salida')
        estado = 'Cerrada' if precio_salida else 'Abierta'
        
        operacion = Operacion(
            fecha=fecha,
            hora_entrada=request.form.get('hora_entrada'),
            hora_salida=request.form.get('hora_salida'),
            activo=request.form.get('activo', '').upper(),
            mercado=request.form.get('mercado'),
            tipo=request.form.get('tipo'),
            estilo=request.form.get('estilo'),
            marco_temporal=request.form.get('marco_temporal'),
            
            # Plan
            motivo_entrada=request.form.get('motivo_entrada'),
            setup_tecnico=request.form.get('setup_tecnico'),
            contexto_mercado=request.form.get('contexto_mercado'),
            
            # Precios planificados
            precio_entrada_plan=float(request.form.get('precio_entrada_plan') or 0) or None,
            sl_plan=float(request.form.get('sl_plan') or 0) or None,
            tp_plan=float(request.form.get('tp_plan') or 0) or None,
            
            # Precios reales
            precio_entrada_real=float(request.form.get('precio_entrada_real')),
            cantidad=float(request.form.get('cantidad')),
            comisiones=float(request.form.get('comisiones') or 0),
            
            # Opciones
            tipo_opcion=request.form.get('tipo_opcion') or None,
            operacion_opcion=request.form.get('operacion_opcion') or None,
            strike=float(request.form.get('strike') or 0) or None,
            expiracion=datetime.strptime(request.form.get('expiracion'), '%Y-%m-%d').date() if request.form.get('expiracion') else None,
            prima_pagada=float(request.form.get('prima_pagada') or 0) or None,
            prima_cobrada=float(request.form.get('prima_cobrada') or 0) or None,
            estrategia_opcion=request.form.get('estrategia_opcion') or None,
            iv=float(request.form.get('iv') or 0) or None,
            delta=float(request.form.get('delta') or 0) or None,
            theta=float(request.form.get('theta') or 0) or None,
            vega=float(request.form.get('vega') or 0) or None,
            
            notas=request.form.get('notas'),
            estado=estado
        )
        
        # Si tiene precio de salida, calcular PnL
        if precio_salida:
            operacion.precio_salida = float(precio_salida)
            operacion.fecha_cierre = datetime.now()
            
            # Calcular PnL
            if operacion.tipo == 'Long':
                pnl = (operacion.precio_salida - operacion.precio_entrada_real) * operacion.cantidad
            else:  # Short
                pnl = (operacion.precio_entrada_real - operacion.precio_salida) * operacion.cantidad
            
            pnl -= operacion.comisiones or 0
            operacion.pnl = round(pnl, 2)
            
            # Calcular porcentaje
            costo_total = operacion.precio_entrada_real * operacion.cantidad
            operacion.pnl_porcentaje = round((pnl / costo_total) * 100, 2) if costo_total > 0 else 0
            
            # Determinar resultado
            if pnl > 0:
                operacion.resultado = 'Ganancia'
            elif pnl < 0:
                operacion.resultado = 'Pérdida'
            else:
                operacion.resultado = 'Break Even'
        
        db.session.add(operacion)
        db.session.commit()
        flash('Operación registrada exitosamente!', 'success')
        return redirect(url_for('listar_operaciones'))
        
    except Exception as e:
        flash(f'Error al crear operación: {str(e)}', 'error')
        return redirect(url_for('listar_operaciones'))

@app.route('/operacion/<int:id>/cerrar', methods=['GET', 'POST'])
def cerrar_operacion(id):
    """Cerrar una operación abierta"""
    operacion = Operacion.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            precio_salida = float(request.form.get('precio_salida'))
            operacion.precio_salida = precio_salida
            operacion.fecha_cierre = datetime.now()
            operacion.estado = 'Cerrada'
            
            # Calcular PnL
            if operacion.tipo == 'Compra':
                pnl = (precio_salida - operacion.precio_entrada_real) * operacion.cantidad
            else:  # Venta (short)
                pnl = (operacion.precio_entrada_real - precio_salida) * operacion.cantidad
            
            pnl -= operacion.comisiones or 0
            operacion.pnl = round(pnl, 2)
            
            # Calcular porcentaje
            costo_total = operacion.precio_entrada_real * operacion.cantidad
            operacion.pnl_porcentaje = round((pnl / costo_total) * 100, 2) if costo_total > 0 else 0
            
            # Determinar resultado
            if pnl > 0:
                operacion.resultado = 'Ganancia'
            elif pnl < 0:
                operacion.resultado = 'Pérdida'
            else:
                operacion.resultado = 'Break Even'
            
            # Emociones y notas post-operación
            operacion.emocion_despues = request.form.get('emocion_despues')
            operacion.seguiste_plan = request.form.get('seguiste_plan') == 'si'
            operacion.que_salio_bien = request.form.get('que_salio_bien')
            operacion.que_salio_mal = request.form.get('que_salio_mal')
            operacion.mejora_proxima = request.form.get('mejora_proxima')
            
            db.session.commit()
            flash('Operación cerrada exitosamente!', 'success')
            return redirect(url_for('listar_operaciones'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error al cerrar operación: {str(e)}', 'error')
    
    return render_template('cerrar_operacion.html', operacion=operacion)

@app.route('/operacion/<int:id>/editar', methods=['GET', 'POST'])
def editar_operacion(id):
    """Editar una operación"""
    operacion = Operacion.query.get_or_404(id)
    
    if request.method == 'POST':
        try:
            # Información básica
            if request.form.get('fecha'):
                operacion.fecha = datetime.strptime(request.form.get('fecha'), '%Y-%m-%d')
            operacion.hora_entrada = request.form.get('hora_entrada')
            operacion.hora_salida = request.form.get('hora_salida')
            operacion.activo = request.form.get('activo', '').upper()
            operacion.mercado = request.form.get('mercado')
            operacion.tipo = request.form.get('tipo')
            operacion.estilo = request.form.get('estilo')
            operacion.marco_temporal = request.form.get('marco_temporal')
            
            # Plan de la operación
            operacion.motivo_entrada = request.form.get('motivo_entrada')
            operacion.setup_tecnico = request.form.get('setup_tecnico')
            operacion.contexto_mercado = request.form.get('contexto_mercado')
            
            # Precios planificados
            operacion.precio_entrada_plan = float(request.form.get('precio_entrada_plan')) if request.form.get('precio_entrada_plan') else None
            operacion.sl_plan = float(request.form.get('sl_plan')) if request.form.get('sl_plan') else None
            operacion.tp_plan = float(request.form.get('tp_plan')) if request.form.get('tp_plan') else None
            
            # Ejecución real
            operacion.precio_entrada_real = float(request.form.get('precio_entrada_real'))
            operacion.precio_salida = float(request.form.get('precio_salida')) if request.form.get('precio_salida') else None
            operacion.cantidad = float(request.form.get('cantidad'))
            operacion.comisiones = float(request.form.get('comisiones')) if request.form.get('comisiones') else 0
            
            # Opciones
            operacion.tipo_opcion = request.form.get('tipo_opcion')
            operacion.operacion_opcion = request.form.get('operacion_opcion')
            operacion.strike = float(request.form.get('strike')) if request.form.get('strike') else None
            if request.form.get('expiracion'):
                operacion.expiracion = datetime.strptime(request.form.get('expiracion'), '%Y-%m-%d').date()
            operacion.prima_pagada = float(request.form.get('prima_pagada')) if request.form.get('prima_pagada') else None
            operacion.prima_cobrada = float(request.form.get('prima_cobrada')) if request.form.get('prima_cobrada') else None
            operacion.estrategia_opcion = request.form.get('estrategia_opcion')
            operacion.iv = float(request.form.get('iv')) if request.form.get('iv') else None
            operacion.delta = float(request.form.get('delta')) if request.form.get('delta') else None
            operacion.theta = float(request.form.get('theta')) if request.form.get('theta') else None
            operacion.vega = float(request.form.get('vega')) if request.form.get('vega') else None
            
            # Notas
            operacion.notas = request.form.get('notas')
            
            # Recalcular PnL si hay precio de salida
            if operacion.precio_salida:
                if operacion.tipo == 'Long':
                    pnl = (operacion.precio_salida - operacion.precio_entrada_real) * operacion.cantidad
                else:  # Short
                    pnl = (operacion.precio_entrada_real - operacion.precio_salida) * operacion.cantidad
                
                pnl -= operacion.comisiones or 0
                operacion.pnl = round(pnl, 2)
                
                # Calcular porcentaje
                costo_total = operacion.precio_entrada_real * operacion.cantidad
                operacion.pnl_porcentaje = round((pnl / costo_total) * 100, 2) if costo_total > 0 else 0
                
                # Determinar resultado
                if pnl > 0:
                    operacion.resultado = 'Ganancia'
                elif pnl < 0:
                    operacion.resultado = 'Pérdida'
                else:
                    operacion.resultado = 'Break Even'
                    
                operacion.estado = 'Cerrada'
            
            db.session.commit()
            flash('Operación actualizada!', 'success')
            return redirect(url_for('listar_operaciones'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'error')
    
    return render_template('editar_operacion.html', operacion=operacion)

@app.route('/operacion/<int:id>/eliminar', methods=['POST'])
def eliminar_operacion(id):
    """Eliminar una operación"""
    operacion = Operacion.query.get_or_404(id)
    db.session.delete(operacion)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/exportar')
def exportar_excel():
    """Exportar operaciones a Excel"""
    operaciones = Operacion.query.order_by(Operacion.fecha.desc()).all()
    
    data = []
    for op in operaciones:
        data.append({
            'Fecha': op.fecha.strftime('%Y-%m-%d %H:%M') if op.fecha else '',
            'Activo': op.activo,
            'Tipo': op.tipo,
            'Precio Entrada': op.precio_entrada_real,
            'Precio Salida': op.precio_salida if op.precio_salida else '',
            'Cantidad': op.cantidad,
            'Comisiones': op.comisiones,
            'Estado': op.estado,
            'Resultado': op.resultado if op.resultado else '',
            'PnL ($)': op.pnl if op.pnl else '',
            'PnL (%)': op.pnl_porcentaje if op.pnl_porcentaje else '',
            'Notas': op.notas if op.notas else '',
            'Fecha Cierre': op.fecha_cierre.strftime('%Y-%m-%d %H:%M') if op.fecha_cierre else ''
        })
    
    df = pd.DataFrame(data)
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Bitácora Trading')
    output.seek(0)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'bitacora_trading_{datetime.now().strftime("%Y%m%d")}.xlsx'
    )

if __name__ == '__main__':
    # Configuración para Docker: escuchar en todas las interfaces
    port = int(os.environ.get('PORT', 5099))
    debug = os.environ.get('FLASK_ENV') != 'production'
    app.run(host='0.0.0.0', port=port, debug=debug)
