import os
import sqlite3
from contextlib import closing
from flask import Flask, jsonify, request, session, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "licencias.db")

app = Flask(__name__)
# Clave secreta obligatoria para firmar las cookies de sesión en Flask
app.secret_key = "clave_secreta_papu"
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Credenciales de admin
ADMIN_CREDENTIALS = {
    "admin": "admin123",
}


def obtener_conexion():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar_bd():

    with closing(obtener_conexion()) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS licencias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_software TEXT NOT NULL,
                clave_licencia TEXT NOT NULL,
                proveedor TEXT NOT NULL,
                estatus TEXT NOT NULL CHECK (estatus IN ('Activa', 'Vencida'))
            )
            """
        )
        conn.commit()


@app.after_request
def agregar_cabeceras_cors(response):
    origin = request.headers.get("Origin")
    if origin:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


@app.route("/", methods=["GET"])
def inicio():
    return send_from_directory(BASE_DIR, "cliente_licencias.html")


@app.route("/api/login", methods=["POST", "OPTIONS"])
def login():
    if request.method == "OPTIONS":
        return ("", 204)

    datos = request.get_json(silent=True) or {}
    usuario = (datos.get("usuario") or "").strip()
    password = datos.get("password") or ""

    if ADMIN_CREDENTIALS.get(usuario) == password and usuario != "":
        session["usuario"] = usuario
        session["rol"] = "Administrador de TI"
        return jsonify(
            {
                "mensaje": "Sesión iniciada correctamente.",
                "usuario": usuario,
                "rol": session["rol"],
            }
        ), 200

    return jsonify({"error": "Credenciales invalidas."}), 401


@app.route("/api/logout", methods=["POST", "OPTIONS"])
def logout():
    """Cierra la sesión activa."""
    if request.method == "OPTIONS":
        return ("", 204)

    session.clear()
    return jsonify({"mensaje": "Sesión cerrada correctamente."}), 200


@app.route("/api/sesion", methods=["GET"])
def verificar_sesion():
    """Indica si existe una sesión activa."""
    if "usuario" in session:
        return jsonify(
            {
                "autenticado": True,
                "usuario": session["usuario"],
                "rol": session.get("rol", "Administrador de TI"),
            }
        ), 200
    return jsonify({"autenticado": False}), 200


@app.route("/api/licencias/crear", methods=["POST", "OPTIONS"])
def crear_licencia():
    """Registra una nueva licencia en SQLite (requiere sesión activa)."""
    if request.method == "OPTIONS":
        return ("", 204)

    if "usuario" not in session:
        return jsonify({"error": "Acceso denegado. Debes iniciar sesión primero."}), 401

    datos = request.get_json(silent=True) or {}
    nombre_software = (datos.get("nombre_software") or "").strip()
    clave_licencia = (datos.get("clave_licencia") or "").strip()
    proveedor = (datos.get("proveedor") or "").strip()
    estatus = (datos.get("estatus") or "").strip()

    if not all([nombre_software, clave_licencia, proveedor, estatus]):
        return jsonify({"error": "Todos los campos son obligatorios."}), 400

    if estatus not in ("Activa", "Vencida"):
        return jsonify({"error": "El estatus debe ser 'Activa' o 'Vencida'."}), 400

    # Consulta parametrizada con tupla para prevenir Inyección SQL
    sql = """
        INSERT INTO licencias (nombre_software, clave_licencia, proveedor, estatus)
        VALUES (?, ?, ?, ?)
    """
    parametros = (nombre_software, clave_licencia, proveedor, estatus)

    with closing(obtener_conexion()) as conn:
        cursor = conn.execute(sql, parametros)
        conn.commit()
        nuevo_id = cursor.lastrowid

    return jsonify(
        {
            "mensaje": "Licencia registrada correctamente.",
            "licencia": {
                "id": nuevo_id,
                "nombre_software": nombre_software,
                "clave_licencia": clave_licencia,
                "proveedor": proveedor,
                "estatus": estatus,
            },
        }
    ), 201


@app.route("/api/licencias/listar", methods=["GET", "OPTIONS"])
def listar_licencias():
    """Devuelve en formato JSON todas las licencias."""
    if request.method == "OPTIONS":
        return ("", 204)

    if "usuario" not in session:
        return jsonify({"error": "Acceso denegado. Debes iniciar sesión primero."}), 401

    # Consulta parametrizada
    sql = """
        SELECT id, nombre_software, clave_licencia, proveedor, estatus
        FROM licencias
        ORDER BY id DESC
    """
    with closing(obtener_conexion()) as conn:
        filas = conn.execute(sql, ()).fetchall()

    licencias = [dict(fila) for fila in filas]
    return jsonify({"licencias": licencias}), 200


if __name__ == "__main__":
    inicializar_bd()
    app.run(host="127.0.0.1", port=5000, debug=True)
