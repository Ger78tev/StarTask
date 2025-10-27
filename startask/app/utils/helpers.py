from functools import wraps
from flask import session, redirect, url_for, flash
from app.utils.database import Database

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'usuario' not in session:
            flash('Por favor inicia sesión para acceder a esta página', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def roles_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'usuario' not in session:
                flash('Por favor inicia sesión para acceder a esta página', 'warning')
                return redirect(url_for('auth.login'))
            
            if session['usuario']['rol'] not in roles:
                flash('No tienes permisos para acceder a esta página', 'danger')
                return redirect(url_for('dashboard.tablero'))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def registrar_actividad(id_usuario, accion, tabla_afectada=None, id_registro_afectado=None):
    """Registra actividad en el historial"""
    db = Database()
    conn = db.conectar()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO historial_actividades (id_usuario, accion, tabla_afectada, id_registro_afectado) VALUES (%s, %s, %s, %s)",
                (id_usuario, accion, tabla_afectada, id_registro_afectado)
            )
            conn.commit()
        except Exception as e:
            print(f"Error registrando actividad: {e}")
        finally:
            cursor.close()
            conn.close()