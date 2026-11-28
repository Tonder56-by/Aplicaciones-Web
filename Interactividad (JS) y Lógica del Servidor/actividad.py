from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app) 


@app.route('/api/estado', methods=['GET'])
def estado_servicio():
    return jsonify({
        "servicio": "Calculadora de Infraestructura Cloud",
        "estado": "En línea y operando correctamente",
        "version": "1.0"
    })


@app.route('/api/calcular', methods=['POST'])
def calcular_infraestructura():
    datos = request.get_json() or {}

    terabytes = float(datos.get('terabytes', 0))
    tipo_disco = datos.get('tipo_disco', 'HDD')
    redundancia = datos.get('redundancia', 'ninguna')
    usuarios = int(datos.get('usuarios', 1))

    costo_por_tb = 50.0 if tipo_disco == 'SSD' else 20.0
    costo_base = terabytes * costo_por_tb

    # Ajuste por nivel de redundancia
    if redundancia == 'RAID1':
        costo_total = costo_base * 2
    elif redundancia == 'CLOUD_MULTI':
        costo_total = costo_base * 2.5
    else:
        costo_total = costo_base

    # Ancho de banda mínimo recomendado (5 Mbps por usuario)
    ancho_banda = usuarios * 5

    if costo_total > 1000 or ancho_banda > 500:
        nivel_alerta = "Pelirgo"
        categoria = "Infraestructura Empresarial Crítica (Costo alto/ Alta Demanda)"
        recomendacion = "Se requiere enlace dedicado y aprobación de presupuesto."

    elif costo_total > 300 or ancho_banda > 100:
        nivel_alerta = "Advertencia"
        categoria = "Infraestructura Media (Carga Moderada)"
        recomendacion = "Viable para operación estándar. Monitorear picos de usuarios."
    else:
        nivel_alerta = "Seguro"
        categoria = "Infraestructura Básica (Óptima y Económica)"
        recomendacion = "Configuración ideal para despliegue inmediato."

    return jsonify({
        "costo_mensual": round(costo_total, 2),
        "ancho_banda": ancho_banda,
        "categoria": categoria,
        "recomendacion": recomendacion,
        "nivel_alerta": nivel_alerta
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)