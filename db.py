import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def obtener_conexion():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "academico1"),
    )


def listar_estudiantes():
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor(dictionary=True)
        sql = """
            SELECT
                e.id,
                e.nombre,
                e.apellido,
                e.correo,
                e.carrera_id,
                c.nombre AS carrera_nombre
            FROM estudiantes e
            INNER JOIN carreras c ON e.carrera_id = c.id
            ORDER BY e.id ASC
        """
        cursor.execute(sql)
        return cursor.fetchall()
    finally:
        cursor.close()
        conexion.close()


def obtener_estudiante_por_id(estudiante_id):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor(dictionary=True)
        sql = """
            SELECT
                e.id,
                e.nombre,
                e.apellido,
                e.correo,
                e.carrera_id,
                c.nombre AS carrera_nombre
            FROM estudiantes e
            INNER JOIN carreras c ON e.carrera_id = c.id
            WHERE e.id = %s
        """
        cursor.execute(sql, (estudiante_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conexion.close()


def existe_carrera(carrera_id):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("SELECT id FROM carreras WHERE id = %s", (carrera_id,))
        return cursor.fetchone() is not None
    finally:
        cursor.close()
        conexion.close()


def correo_en_uso(correo, excluir_id=None):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor(dictionary=True)
        if excluir_id is not None:
            cursor.execute(
                "SELECT id FROM estudiantes WHERE correo = %s AND id != %s",
                (correo, excluir_id),
            )
        else:
            cursor.execute(
                "SELECT id FROM estudiantes WHERE correo = %s",
                (correo,),
            )
        return cursor.fetchone() is not None
    finally:
        cursor.close()
        conexion.close()


def crear_estudiante(nombre, apellido, correo, carrera_id):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor()
        sql = """
            INSERT INTO estudiantes (nombre, apellido, correo, carrera_id)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (nombre, apellido, correo, carrera_id))
        conexion.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conexion.close()


def actualizar_estudiante(estudiante_id, nombre, apellido, correo, carrera_id):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor()
        sql = """
            UPDATE estudiantes
            SET nombre = %s, apellido = %s, correo = %s, carrera_id = %s
            WHERE id = %s
        """
        cursor.execute(sql, (nombre, apellido, correo, carrera_id, estudiante_id))
        conexion.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conexion.close()


def eliminar_estudiante(estudiante_id):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM estudiantes WHERE id = %s", (estudiante_id,))
        conexion.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conexion.close()


def obtener_usuario(username):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, username, password_hash, rol FROM usuarios WHERE username = %s",
            (username,),
        )
        return cursor.fetchone()
    finally:
        cursor.close()
        conexion.close()


def crear_usuario(username, password_hash, rol):
    conexion = obtener_conexion()
    try:
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO usuarios (username, password_hash, rol) VALUES (%s, %s, %s)",
            (username, password_hash, rol),
        )
        conexion.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conexion.close()