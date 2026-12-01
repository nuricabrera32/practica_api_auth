from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt, verify_jwt_in_request


def roles_requeridos(*roles_permitidos):
    def decorador(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            rol = claims.get("rol")

            if rol not in roles_permitidos:
                return jsonify({
                    "error": "No tienes permisos suficientes para realizar esta acción.",
                    "rol_actual": rol,
                    "roles_permitidos": list(roles_permitidos),
                }), 403

            return fn(*args, **kwargs)

        return wrapper

    return decorador