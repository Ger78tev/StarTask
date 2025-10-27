from flask import Blueprint, render_template, session
from app.utils.helpers import login_required
from app.models.proyecto_model import ProyectoModel
from app.models.tarea_model import TareaModel
from app.models.usuario_model import UsuarioModel

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/tablero')
@login_required
def tablero():
    proyecto_model = ProyectoModel()
    tarea_model = TareaModel()
    usuario_model = UsuarioModel()
    
    # Estadísticas generales
    stats_proyectos = proyecto_model.obtener_estadisticas()
    stats_tareas = tarea_model.obtener_estadisticas()
    usuarios = usuario_model.obtener_usuarios_activos()
    
    # Proyectos recientes
    proyectos_recientes = proyecto_model.obtener_recientes(5)
    
    # Tareas del usuario actual
    mis_tareas = []
    if session['usuario']['rol'] == 'Colaborador':
        mis_tareas = tarea_model.obtener_por_usuario(session['usuario']['id'], 10)
    
    return render_template('tablero.html',
                         total_proyectos=stats_proyectos['total_proyectos'],
                         total_tareas=stats_tareas['total_tareas'],
                         tareas_completadas=stats_tareas['tareas_completadas'],
                         total_usuarios=len(usuarios),
                         proyectos_recientes=proyectos_recientes,
                         mis_tareas=mis_tareas,
                         proyectos_esta_semana=stats_proyectos['proyectos_esta_semana'])