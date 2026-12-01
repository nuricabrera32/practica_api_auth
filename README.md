# Práctica N° 03 — API REST con Flask, MySQL, JWT y Roles

* **Apellidos:** Cabrera Carvajal
* **Nombres:** Nuriel Ramiro
* **Paralelo:** B
* **CI:** 9875445
* **Fecha:** 01/12/2026

## Descripción
API REST desarrollada con Python, Flask y MySQL (`academico1`) para la gestión de `estudiantes` vinculados a `carreras`, implementando autenticación mediante JSON Web Tokens (JWT con expiración de 30 minutos) y control de acceso basado en roles (`admin` y `editor`).

## Estructura del proyecto
```text
practica_api_auth/
├── app.py              # Configuración de Flask y JWT, login y endpoints de estudiantes
├── db.py               # Conexión a MySQL desde variables de entorno y consultas SQL
├── auth.py             # Decorador @roles_requeridos para validar JWT y roles
├── crear_usuario.py    # Script CLI para registrar usuarios con contraseña cifrada
├── requirements.txt    # Dependencias del proyecto
├── academico1.sql      # Exportación de la base de datos desde phpMyAdmin
├── capturas/           # Capturas de pruebas realizadas en Thunder Client
└── README.md           # Documentación, datos de entrega y pasos de ejecución