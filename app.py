from datetime import timedelta
import os
import re
from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token
from dotenv import load_dotenv
from werkzeug.security import check_password_hash
import db
from auth import roles_requeridos

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("JWT_SECRET", "clave_por_defecto_insegura")
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET", "clave_por_defecto_insegura")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)

jwt = JWTManager(app)

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validar_payload_estudiante(data, estudiante_id=None):
    if not isinstance(data, dict):
        return {"error": "El cuerpo de la petición debe ser un objeto JSON válido."}, 400

    nombre = str(data.get("nombre", "")).strip()
    apellido = str(data.get("apellido", "")).strip()
    correo = str(data.get("correo", "")).strip().lower()
    carrera_id = data.get("carrera_id")

    if not nombre or not apellido or not correo or carrera_id is None or str(carrera_id).strip() == "":
        return {
            "error": "Los campos nombre, apellido, correo y carrera_id son obligatorios."
        }, 400

    if not EMAIL_REGEX.match(correo):
        return {"error": "El formato del correo electrónico no es válido."}, 400

    try:
        carrera_id_int = int(carrera_id)
    except (ValueError, TypeError):
        return {"error": "El campo carrera_id debe ser un número entero válido."}, 400

    if not db.existe_carrera(carrera_id_int):
        return {"error": "La carrera especificada no existe."}, 400

    if db.correo_en_uso(correo, excluir_id=estudiante_id):
        return {"error": "Ya existe un estudiante registrado con ese correo."}, 409

    return None, {
        "nombre": nombre,
        "apellido": apellido,
        "correo": correo,
        "carrera_id": carrera_id_int,
    }


@app.post("/api/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Debes enviar un JSON con username y password."}), 400

    username = str(data.get("username", "")).strip()
    password = str(data.get("password", ""))

    if not username or not password:
        return jsonify({"error": "Los campos username y password son obligatorios."}), 400

    usuario = db.obtener_usuario(username)
    if not usuario or not check_password_hash(usuario["password_hash"], password):
        return jsonify({"error": "Credenciales incorrectas."}), 401

    rol = usuario["rol"]
    access_token = create_access_token(
        identity=usuario["username"],
        additional_claims={"rol": rol},
    )
    return jsonify({
        "access_token": access_token,
        "token_type": "Bearer",
        "expires_in_minutes": 30,
        "usuario": {
            "username": usuario["username"],
            "rol": rol,
        },
    }), 200


@app.get("/api/estudiantes")
def listar_estudiantes():
    estudiantes = db.listar_estudiantes()
    return jsonify(estudiantes), 200


@app.post("/api/estudiantes")
@roles_requeridos("editor", "admin")
def crear_estudiante():
    data = request.get_json(silent=True)
    error_resp, status_code = validar_payload_estudiante(data)
    if error_resp:
        return jsonify(error_resp), status_code

    limpio = status_code
    nuevo_id = db.crear_estudiante(
        limpio["nombre"],
        limpio["apellido"],
        limpio["correo"],
        limpio["carrera_id"],
    )
    estudiante = db.obtener_estudiante_por_id(nuevo_id)
    return jsonify({"mensaje": "Estudiante creado correctamente.", "estudiante": estudiante}), 201


@app.put("/api/estudiantes/<int:estudiante_id>")
@roles_requeridos("editor", "admin")
def editar_estudiante(estudiante_id):
    existente = db.obtener_estudiante_por_id(estudiante_id)
    if not existente:
        return jsonify({"error": "Estudiante no encontrado."}), 404

    data = request.get_json(silent=True)
    error_resp, status_code = validar_payload_estudiante(data, estudiante_id=estudiante_id)
    if error_resp:
        return jsonify(error_resp), status_code

    limpio = status_code
    db.actualizar_estudiante(
        estudiante_id,
        limpio["nombre"],
        limpio["apellido"],
        limpio["correo"],
        limpio["carrera_id"],
    )
    estudiante = db.obtener_estudiante_por_id(estudiante_id)
    return jsonify({"mensaje": "Estudiante actualizado correctamente.", "estudiante": estudiante}), 200


@app.delete("/api/estudiantes/<int:estudiante_id>")
@roles_requeridos("admin")
def eliminar_estudiante(estudiante_id):
    existente = db.obtener_estudiante_por_id(estudiante_id)
    if not existente:
        return jsonify({"error": "Estudiante no encontrado."}), 404

    db.eliminar_estudiante(estudiante_id)
    return jsonify({"mensaje": "Estudiante eliminado correctamente."}), 200


if __name__ == "__main__":
    app.run(debug=True)