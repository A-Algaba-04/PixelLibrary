from flask import Flask, render_template, request, redirect, url_for

import mysql.connector

from mysql.connector import IntegrityError, DataError

from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user

from werkzeug.security import   generate_password_hash, check_password_hash

import os

app = Flask(__name__)

def get_db():
        database = mysql.connector.connect(
            host = os.environ.get("DB_HOST"),
            user = os.environ.get("DB_USER"),
            password = os.environ.get("DB_PASSWORD"),
            db = os.environ.get("DB_NAME")
            )
        return database

app.secret_key = os.environ.get("SECRET_KEY")

loginManager = LoginManager(app)
loginManager.login_view = "login"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/menuLibros", methods=["GET","POST"])
@login_required
def insertarLibro():

    if request.method == "POST":
        try:

            database = get_db()

            cursor = database.cursor()
    
            sql = "insert into libros(isbn, titulo, genero, anio_publicacion, numero_paginas, editorial, autor) values (%s, %s,%s, %s, %s, %s, %s)"

            val = (
            request.form["isbn"],
            request.form["titulos"],
            request.form["generos"],
            request.form["anio_publicaciones"],
            request.form["num_paginas"],
            request.form["editoriales"],
            request.form["autores"],
            )

            cursor.execute(sql, val)

            database.commit()

            return render_template("menuLibros.html", mensaje = "libro insertado con exito")
    

        except IntegrityError:
            return render_template("menuLibros.html", error = "No se permiten datos duplicados")
        except DataError:
            return render_template("menuLibros.html", error = "datos incorrectos, vuelve a intentarlo")
        except mysql.connector.Error as mce:
            return render_template("menuLibros.html", error = str(mce))
        except Exception as e:
            return render_template("menuLibros.html",  error = str(e))
    else:
        return render_template("menuLibros.html")
        

@app.route("/infoLibros")
@login_required
def mostrarLibros():

    try:

        database = get_db()

        cursor = database.cursor(dictionary=True)

        cursor.execute("select * from libros")

        resultado = cursor.fetchall()

        resultados = []

        for elemento in resultado:
            resultados.append(elemento)
        

        return render_template("infoLibros.html" ,datos = resultados)
    except mysql.connector.Error as mce:
        return render_template("errorbd.html")
    except Exception as e:
        return render_template("error.html", error = e)


@app.route("/infoSocios")
@login_required
def mostrarDatosSocios():

    try:

        database = get_db()

        cursor = database.cursor(dictionary = True)

        cursor.execute("select * from socios")

        resultado = cursor.fetchall()

        resultados = []

        for item in resultado:
            resultados.append(item)

        return render_template("infoSocios.html",  datos = resultados)
        
    except mysql.connector.Error as mce:
        return render_template("errorbd.html")
    except Exception as e:
        return render_template("error.html")


@app.route("/infoPrestamos")
@login_required
def mostrarInfoPrestamos():

    try:

        database = get_db()

        cursor = database.cursor(dictionary = True)

        cursor.execute("select * from prestamos")

        resultado = cursor.fetchall()

        resultados = []

        for item in resultado:
            resultados.append(item)
        
        return render_template("infoPrestamos.html", datos = resultados)
    
    except mysql.connector.Error as mce:
        return render_template("errordb.html", error = mce)
    except Exception as e:
        return render_template("error.html", error = e)

@app.route("/eliminarLibros", methods = ["GET", "POST"])
@login_required
def eliminarLibro():

    if request.method == "POST":
        try:

            database = get_db()

            cursor = database.cursor()

            sql = "Delete from libros where isbn = %s"

            val = (
            request.form["eliminar"],
            )

            cursor.execute(sql, val)

            database.commit()

            resultado =  cursor.rowcount

            if resultado == 0:
                return render_template("eliminarLibros.html", error = "No existe ningun libro con ese id")
            else:
                return render_template("eliminarLibros.html", mensaje = "Libro eliminado correctamente")

        except mysql.connector.Error as mce:
            return render_template("eliminarLibros.html", error = "Error de base de datos, disculpa las molestias " + mce)
        except Exception as e:
            return render_template("eliminarLibros.html",  error = "Error desconocido, disculpen las molestias " + e)

    else:
        return render_template("eliminarLibros.html")


@app.route("/menuSocios", methods = ["GET", "POST"])
@login_required
def insertarSocios():
    
    if request.method == "POST":

        try:
        
            database = get_db()

            cursor = database.cursor()

            sql = "insert into socios(nombre, apellido, email, telefono, fecha_registro, ciudad) values  (%s, %s, %s, %s, %s, %s)"

            val = (
                request.form["nombreSocios"],
                request.form["apellidosSocios"],
                request.form["emailSocios"],
                request.form["telefonoSocios"],
                request.form["fechaSocios"],
                request.form["ciudadSocios"],
            )

            cursor.execute(sql, val)

            database.commit()

            return render_template("menuSocios.html", mensaje = "Socio insertado con exito")

        except Exception:
            return render_template()
    else:
            return render_template("menuSocios.html")



@app.route("/eliminarSocios", methods = ["GET", "POST"])
@login_required
def eliminarSocios():
    
    if request.method == "POST":
        try:

            database = get_db()

            cursor = database.cursor()

            sql = "delete from socios where email = %s"

            val = (
                request.form["eliminar"],
            )

            cursor.execute(sql, val)

            database.commit()

            resultado = cursor.rowcount

            if resultado == 0:  
                return render_template("eliminarSocios.html", mensaje = "No existe ningun socio con ese email")
            else:
                return render_template("eliminarSocios.html", mensaje = "Socio  eliminado correctamente")
            
        except Exception:
            return render_template("eliminarSocio.html")
    else:
        return render_template("eliminarSocios.html")
    
@app.route("/menuPrestamos", methods = ["GET", "POST"])
@login_required
def insertarPrestamos():

    if request.method == "POST":

        try:

            database = get_db()

            cursor = database.cursor()

            sql = "insert into prestamos(codigo_prestamo, email_socio, isbn, fecha_prestamo, fecha_devolucion_prevista, fecha_devolucion_real, estado) values(%s, %s, %s, %s, %s, %s, %s)"

            fechaReal = request.form["fechaReal"]
            if fechaReal == "":
                fechaReal = None


            val = (
                request.form ["codigoPrestamos"],
                request.form["emailSocios"],
                request.form["isbn"],
                request.form["fechaPrestamos"],
                request.form["fechaPrevia"],
                fechaReal,
                request.form["estadoPrestamos"],
            )

            cursor.execute(sql, val)

            database.commit()

            return render_template("menuPrestamos.html", mensaje = "El prestamo se ha insertado correctamente")

        except IntegrityError as ie:
            return render_template("menuPrestamos.html", error = "no se permiten datos duplicados" + ie)
        except DataError as de:
            return render_template("menuPrestamos.html", error = "datos incorrectos, vuelve a intentarlo" + de)
        except mysql.connector.Error as mce:
            return render_template("menuPrestamos.html", error = "error de base de datos" + mce)
        except Exception as e:
            return render_template("menuPrestamos.html", error = "error desconocido" + e)
    
    else:
        return render_template("menuPrestamos.html")
    
@app.route("/eliminarPrestamos", methods = ["GET", "POST"])
@login_required
def eliminarPrestamos():

    if request.method == "POST":

        try:

            database = get_db()

            cursor = database.cursor()

            sql = "delete from prestamos where codigo_prestamo = %s"

            val = (
                request.form["eliminar"],
            )

            cursor.execute(sql, val)

            database.commit()

            resultado = cursor.rowcount

            if resultado == 0:
                return render_template("eliminarPrestamo.html", error = "no existe ningun prestamo con ese codigo")
            else:
                return render_template("eliminarPrestamos.html", mensaje = "prestamo eliminado correctamente")


        except IntegrityError as ie:
            return render_template("eliminarPrestamos.html", error = "no se permiten datos duplicados" + ie)
        except DataError as de:
            return render_template("eliminarPrestamos.html", error = "datos incorrectos, vuelve a intentarlo" + de)
        except mysql.connector.Error as mce:
            return render_template("eliminarPrestamo.html", error = "error de base de datos, disculpen las molestias" + mce)
        except Exception  as e:
            return render_template("eliminarPrestamos.html", error = "error desconocido, disculpen las molestias")
    else:
        return render_template("eliminarPrestamos.html")


@app.route("/actualizarPrestamos", methods = ["GET", "POST"])
@login_required
def actualizarPrestamos():

    if request.method ==  "POST":

        try:

            database = get_db()

            cursor = database.cursor()

            sql = "update prestamos set fecha_devolucion_real = %s, estado = %s where codigo_prestamo = %s"

            val = (
                request.form["fechaReal"],
                request.form["estadoPrestamos"],
                request.form["codigoPrestamos"],
            )

            cursor.execute(sql, val)

            database.commit()

            resultado = cursor.rowcount

            if resultado == 0:
                return render_template("actualizarPrestamos.html", error = "no existe ningun prestamo con ese codigo")
            else:
                return render_template("actualizarPrestamos.html", mensaje = "Se ha actualizado el prestamo correctamente")

        except IntegrityError as ie:
            return render_template("actualizarPrestamos.html", error = "No se permiten datos duplicados")
        except DataError as de:
            return render_template("actualizarPrestamos.html", error = "datos incorrectos, vuelve a intentarlo")
        except mysql.Error:
            return render_template("actualizarPrestamos.html", error = "error de base de datos, disculpen las molestias")
        except Exception:
            return  render_template("actualizarPrestamos.html", error ="error desconocido, disculpen las molestias")
        
    else:
        return render_template("actualizarPrestamos.html")
    

class Usuario(UserMixin):
    def __init__(self, id_usuario, email, contrasenia):
        self.id = id_usuario
        self.email = email
        self.contrasenia = contrasenia

@loginManager.user_loader
def load_user(id_usuario):

    database = get_db()

    cursor = database.cursor(dictionary = True)

    sql = "select * from usuarios where id_usuario = %s"

    cursor.execute(sql, (id_usuario,))
    usuario = cursor.fetchone()

    if usuario:
        idUser = usuario["id_usuario"]
        email = usuario["email"]
        contrasenia = usuario["contrasenia"]
        return Usuario(idUser, email, contrasenia)
    return None

#metodo especial para el login, este es el que el usuario va a interactuar
@app.route("/login",  methods = ["GET", "POST"])
def login():

    if request.method == "POST":

        try:

                database = get_db()

                email = request.form["email"]
                contrasenia = request.form["contrasenia"]

                cursor = database.cursor(dictionary = True)

                sql = "select * from usuarios where email = %s"

                cursor.execute(sql, (email,))

                usuario = cursor.fetchone()

                if usuario and check_password_hash(usuario["contrasenia"], contrasenia):

                    user = Usuario(usuario["id_usuario"] , usuario["email"], usuario["contrasenia"])

                    remember = True if request.form.get("recuerdame") else False
                    login_user(user, remember=remember)
                    return redirect(url_for("insertarLibro"))
            
                else:
                    print("login fallido, usuario:", usuario)
                    return render_template("login.html", error = "Email o contraseña incorrectos")
                
        except mysql.connector.Error as mce:
            return render_template("errorbd.html")
        except Exception as e:
            return render_template("error.html")
        
    else:
        return render_template("login.html")


@app.route("/registro", methods = ["GET", "POST"])
def registro():
    if request.method == "POST":

        email = request.form["email"]
        contrasenia = generate_password_hash(request.form["contrasenia"])

        try:

            database = get_db()

            cursor = database.cursor()

            sql = "insert into usuarios(email, contrasenia) values (%s, %s)"

            cursor.execute(sql, (email, contrasenia))

            database.commit()

            return redirect(url_for("login"))
    
        except mysql.connector.IntegrityError:
            return render_template("registro.html", error = "Este email ya esta registrado")
        except Exception as e:
            return render_template("registro.html", error = "Error desconocido, disculpen las molestias" + str(e))
    else:
        return render_template("registro.html")


@app.route("/opcionesUsuario")
@login_required
def opcionesUsuario():
    return render_template("opcionesUsuario.html")


@app.route("/eliminarUsuario",  methods  = ["GET", "POST"])
@login_required
def eliminarUsuario():

    if request.method == "POST":
        contrasenia = request.form["contrasenia"]

        print("resultado check:", check_password_hash(current_user.contrasenia, contrasenia))
        if check_password_hash(current_user.contrasenia, contrasenia):

            try:

                database = get_db()

                cursor = database.cursor(dictionary = True)

                cursor.execute("delete from usuarios where id_usuario = %s", (int(current_user.id),))

                database.commit()

                logout_user()

                return redirect(url_for("index"))
            except Exception as e:
                return render_template("eliminarUsuario.html", error = "error para eliminar la cuenta" + str(e))
        else:
            print("contrasenia current_user:", current_user.contrasenia)
            print("contrasenia formulario:", contrasenia)
            return render_template("eliminarUsuario.html", error = "usuario o contraseña incorrectos")
    else:
        return render_template("eliminarUsuario.html")


@app.route("/privacidad")
def privacy():
    return render_template("privacy.html")

@app.route("/terminos")
def terms():
    return render_template("terms.html")


if __name__ == "__main__":
    app.run(debug=True)