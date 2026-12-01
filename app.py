
from flask import Flask, render_template, request, redirect
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Carpeta para guardar las imágenes
CARPETA_IMAGENES = os.path.join("static", "imagenes")
os.makedirs(CARPETA_IMAGENES, exist_ok=True)

# Extensiones permitidas para las imágenes
EXTENSIONES_PERMITIDAS = {"png", "jpg", "jpeg", "webp"}


# Crear la base de datos
def crear_base_datos():
    conexion = sqlite3.connect("deportivo.db")
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS deportes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            beneficios TEXT NOT NULL,
            imagen TEXT NOT NULL
        )
    """)

    conexion.commit()
    conexion.close()


# Mostrar el catálogo de deportes
@app.route("/")
def inicio():
    conexion = sqlite3.connect("deportivo.db")
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM deportes ORDER BY nombre")
    deportes = cursor.fetchall()

    conexion.close()

    return render_template("index.html", deportes=deportes)


# Agregar un deporte al catálogo
@app.route("/agregar", methods=["POST"])
def agregar():
    nombre = request.form["nombre"]
    categoria = request.form["categoria"]
    descripcion = request.form["descripcion"]
    beneficios = request.form["beneficios"]

    archivo = request.files.get("imagen")

    # Verificar que se haya seleccionado una imagen
    if not archivo or archivo.filename == "":
        return "Debes seleccionar una imagen.", 400

    # Verificar la extensión del archivo
    extension = archivo.filename.rsplit(".", 1)[-1].lower()

    if "." not in archivo.filename or extension not in EXTENSIONES_PERMITIDAS:
        return "Formato de imagen no permitido.", 400

    # Guardar la imagen en static/imagenes
    nombre_archivo = secure_filename(archivo.filename)
    ruta_imagen = os.path.join(CARPETA_IMAGENES, nombre_archivo)
    archivo.save(ruta_imagen)

    # Guardar los datos del deporte en SQLite
    conexion = sqlite3.connect("deportivo.db")
    cursor = conexion.cursor()

    cursor.execute("""
        INSERT INTO deportes
        (nombre, categoria, descripcion, beneficios, imagen)
        VALUES (?, ?, ?, ?, ?)
    """, (
        nombre,
        categoria,
        descripcion,
        beneficios,
        nombre_archivo
    ))

    conexion.commit()
    conexion.close()

    return redirect("/")


# Eliminar un deporte del catálogo
@app.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    conexion = sqlite3.connect("deportivo.db")
    cursor = conexion.cursor()

    cursor.execute(
        "DELETE FROM deportes WHERE id = ?",
        (id,)
    )

    conexion.commit()
    conexion.close()

    return redirect("/")


# Consultar horarios
@app.route("/horarios")
def horarios():
    return render_template("horarios.html")
crear_base_datos()

# Ejecutar la aplicación
if __name__ == "__main__":
   
    app.run(debug=True)

