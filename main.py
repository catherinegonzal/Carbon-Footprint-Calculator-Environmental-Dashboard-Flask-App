import base64
import io
from matplotlib import pyplot as plt
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta
from app.controllers import obtener_datos, obtener_mapa, obtener_datos2, generar_grafica_co2, generar_grafica_electricidad

# ----- Configuración de la app -----
app = Flask(__name__, template_folder='app/templates', static_folder='app/static')
app.secret_key = "tu_clave_secreta_aqui"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(minutes=60)

db = SQLAlchemy(app)

# -------------------------------
# Modelos
# -------------------------------
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    pais = db.Column(db.String(50))
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

# -------------------------------
# Rutas
# -------------------------------

@app.route('/')
def home():
    if 'usuario_id' in session:
        return redirect(url_for('index'))
    return redirect(url_for('login'))

# ---- Login ----
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'usuario_id' in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        usuario = Usuario.query.filter_by(username=username).first()
        
        if usuario and usuario.check_password(password):
            session.permanent = True
            session['usuario_id'] = usuario.id
            session['username'] = usuario.username
            flash(f'¡Bienvenido, {usuario.username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Usuario o contraseña incorrectos', 'danger')
    
    return render_template('login.html')

# ---- Registro ----
@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        pais = request.form['pais']

        if Usuario.query.filter_by(username=username).first():
            flash('El nombre de usuario ya existe', 'danger')
            return redirect(url_for('registro'))
        if Usuario.query.filter_by(email=email).first():
            flash('El correo ya está registrado', 'danger')
            return redirect(url_for('registro'))
        
        nuevo_usuario = Usuario(username=username, email=email, pais=pais)
        nuevo_usuario.set_password(password)
        db.session.add(nuevo_usuario)
        db.session.commit()
        
        flash('Registro exitoso. Ahora inicia sesión.', 'success')
        return redirect(url_for('login'))
    
    return render_template('registro.html')

# ---- Logout ----
@app.route('/logout', methods=['GET', 'POST'])
def logout():
    session.clear()
    flash('Has cerrado sesión', 'info')
    return redirect(url_for('login'))

# ---- Index protegido ----
@app.route('/index')
def index():
    if 'usuario_id' not in session:
        flash('Inicia sesión para continuar', 'warning')
        return redirect(url_for('login'))
    
    return render_template('index.html', username=session['username'])

# ---- Gráficas ----
@app.route("/grafica1")
def grafica1():
    grafica = generar_grafica_co2()
    return render_template("grafica1.html", grafica=grafica)

@app.route("/grafica2")
def grafica2():
    grafica_html = obtener_mapa()  # <-- esto genera el HTML del mapa
    return render_template("grafica2.html", grafica_html=grafica_html)

@app.route("/grafica3")
def grafica3():
    grafica_base64 = generar_grafica_electricidad()
    return render_template("grafica3.html", grafica_base64=grafica_base64)

# Promedio global de CO2
promedio_global = {"co2": 4.8, "energia": 200}

# Datos de consumo promedio por país
datos_paises = {
    "México": 195, "Estados Unidos": 1460, "Canadá": 1581, "España": 644,
    "Japón": 868, "Francia": 851, "China": 248, "India": 50.5,
    "Brasil": 226, "Sudáfrica": 581, "Chile": 338, "Argentina": 120,
    "Reino Unido": 667
}

@app.route("/calculadora", methods=["GET", "POST"])
def calculadora():
    huella = None
    grafica_base64 = None
    mensaje_pais = None
    valores = {"transporte": "", "dieta": "", "electricidad": "", "reciclaje": "", "pais": ""}

    if request.method == "POST":
        # Obtener datos del formulario
        transporte = request.form.get("transporte")
        dieta = request.form.get("dieta")
        reciclaje = request.form.get("reciclaje")
        pais = request.form.get("pais")
        electricidad_input = request.form.get("electricidad")

        valores.update({
            "transporte": transporte,
            "dieta": dieta,
            "reciclaje": reciclaje,
            "pais": pais,
            "electricidad": electricidad_input
        })

        # Si seleccionó un país, usar su promedio
        if pais in datos_paises:
            electricidad = datos_paises[pais]
            mensaje_pais = f"{pais}: consumo promedio estimado de {electricidad} kWh / mes"
            valores["electricidad"] = str(electricidad)  # para mostrar en el input
        else:
            electricidad = float(electricidad_input or 0)

        # Cálculo de huella
        huella = 0
        if transporte == 'auto': huella += 2.5
        if transporte == 'publico': huella += 1
        if transporte == 'bicicleta': huella += 0.2
        if transporte == 'avion': huella += 5

        if dieta == 'carnivora': huella += 3
        if dieta == 'mixta': huella += 2
        if dieta == 'vegetariana': huella += 1
        if dieta == 'vegana': huella += 0.5

        huella += electricidad * 0.01

        if reciclaje == 'si': huella *= 0.9
        if reciclaje == 'parcial': huella *= 0.95

        # Generar gráfica
        fig, ax = plt.subplots(figsize=(6,4))
        ax.bar(['Tu Huella', 'Promedio Global'], [huella, promedio_global["co2"]], color=['#0b3d91','#ff6f61'])
        ax.set_ylabel("Toneladas CO₂ eq / año")
        ax.set_title("Tu huella vs Promedio Global")
        plt.tight_layout()

        # Convertir a base64
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        grafica_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        plt.close(fig)

    return render_template("calculadora.html",
                           datos_paises=datos_paises,
                           grafica_base64=grafica_base64,
                           huella=huella,
                           mensaje_pais=mensaje_pais,
                           valores=valores)

@app.route("/perfil")
def perfil():
    if 'usuario_id' not in session:
        flash('Inicia sesión para ver tu perfil', 'warning')
        return redirect(url_for('login'))
    
    # Obtiene el usuario desde la base de datos usando su ID en sesión
    usuario = Usuario.query.get(session['usuario_id'])

    if not usuario:
        flash('Usuario no encontrado', 'danger')
        return redirect(url_for('login'))

    # Manda los datos al HTML
    return render_template("perfil.html", usuario=usuario)


@app.route("/config")
def config():
    return render_template("config.html")

# ---- Página admin para ver usuarios ----
@app.route('/admin/usuarios')
def admin_usuarios():
    if 'usuario_id' not in session:
        flash('Inicia sesión para continuar', 'warning')
        return redirect(url_for('login'))
    
    usuarios = Usuario.query.all()
    return render_template('admin_usuarios.html', usuarios=usuarios)

# -----------------------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
