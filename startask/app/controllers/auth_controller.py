from flask import Blueprint, render_template, request, redirect, session, flash, url_for
from app.models.usuario_model import UsuarioModel
from app.utils.helpers import registrar_actividad

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'usuario' in session:
        return redirect(url_for('dashboard.tablero'))
    
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        if not email or not password:
            flash('Por favor, completa todos los campos', 'danger')
            return render_template('login.html')
        
        usuario_model = UsuarioModel()
        usuario = usuario_model.verificar_login(email, password)
        
        if usuario:
            session['usuario'] = {
                'id': usuario['id'],
                'nombre': usuario['nombre'],
                'email': usuario['email'],
                'rol': usuario['rol']
            }
            
            registrar_actividad(usuario['id'], 'Inicio de sesión exitoso')
            flash(f'¡Bienvenido {usuario["nombre"]}!', 'success')
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('dashboard.tablero'))
        else:
            flash('Email o contraseña incorrectos', 'danger')
    
    return render_template('login.html')

@auth_bp.route('/registro', methods=['GET', 'POST'])
def registro():
    if 'usuario' in session:
        return redirect(url_for('dashboard.tablero'))
    
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        password = request.form['password']
        confirmar_password = request.form['confirmar_password']
        
        # Validaciones
        if not nombre or not email or not password or not confirmar_password:
            flash('Por favor, completa todos los campos', 'danger')
            return render_template('registro.html')
        
        if password != confirmar_password:
            flash('Las contraseñas no coinciden', 'danger')
            return render_template('registro.html')
        
        if len(password) < 6:
            flash('La contraseña debe tener al menos 6 caracteres', 'danger')
            return render_template('registro.html')
        
        usuario_model = UsuarioModel()
        
        # Verificar si el email ya existe
        if usuario_model.obtener_por_email(email):
            flash('Este email ya está registrado', 'danger')
            return render_template('registro.html')
        
        try:
            # Crear nuevo usuario (rol Colaborador por defecto)
            usuario_model.crear(nombre, email, password, 'Colaborador')
            registrar_actividad(None, f'Usuario registrado: {email}', 'usuarios')
            flash('¡Registro exitoso! Ahora puedes iniciar sesión', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            flash('Error al registrar usuario: ' + str(e), 'danger')
        
    return render_template('registro.html')

@auth_bp.route('/logout')
def logout():
    if 'usuario' in session:
        registrar_actividad(session['usuario']['id'], 'Cierre de sesión')
        session.pop('usuario', None)
    flash('Has cerrado sesión correctamente', 'info')
    return redirect(url_for('auth.login'))