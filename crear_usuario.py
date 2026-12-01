import sys
from werkzeug.security import generate_password_hash
import db


def main():
    if len(sys.argv) != 4:
        print("Uso: python crear_usuario.py <username> <password> <rol>")
        print("Roles permitidos: admin | editor")
        sys.exit(1)

    username = sys.argv[1].strip()
    password = sys.argv[2]
    rol = sys.argv[3].strip().lower()

    if not username or not password:
        print("Error: username y password no pueden estar vacíos.")
        sys.exit(1)

    if rol not in ("admin", "editor"):
        print("Error: el rol debe ser 'admin' o 'editor'.")
        sys.exit(1)

    if db.obtener_usuario(username):
        print(f"Error: el usuario '{username}' ya existe.")
        sys.exit(1)

    password_hash = generate_password_hash(password)
    nuevo_id = db.crear_usuario(username, password_hash, rol)
    print(f"Usuario '{username}' creado con id={nuevo_id} y rol='{rol}'.")


if __name__ == "__main__":
    main()