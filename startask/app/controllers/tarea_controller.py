from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from app.utils.helpers import login_required, roles_required, registrar_actividad
from app.models.tarea_model import TareaModel
from app.models.proyecto_model import ProyectoModel
from app.models.usuario_model import UsuarioModel

tarea_bp = Blueprint('tarea', __name__)

@tarea_bp.route('/tareas')
@login_required
def listar_tareas():
    tarea_model = TareaModel()
    proyecto_model = ProyectoModel()
    usuario_model = UsuarioModel()
    
    usuario_actual = session['usuario']
    
    if usuario_actual['rol'] == 'Colaborador':
        tareas = tarea_model.obtener_por_usuario(usuario_actual['id'])
    else:
        tareas = tarea_model.obtener_todas()
    
    proyectos = proyecto_model.obtener_todos()
    usuarios = usuario_model.obtener_usuarios_activos()
    
    return render_template('tareas.html', tareas=tareas, proyectos=proyectos, usuarios=usuarios)

@tarea_bp.route('/tareas/crear', methods=['POST'])
@login_required
@roles_required('Administrador', 'Líder de Proyecto')
def crear_tarea():
    titulo = request.form['titulo']
    descripcion = request.form['descripcion']
    id_proyecto = request.form['id_proyecto']
    id_asignado = request.form['id_asignado']
    
    tarea_model = TareaModel()
    resultado = tarea_model.crear(titulo, descripcion, id_proyecto, id_asignado)
    
    if resultado:
        registrar_actividad(session['usuario']['id'], f"Creó la tarea '{titulo}'", 'tareas')
        flash('Tarea creada exitosamente', 'success')
    else:
        flash('Error al crear tarea', 'danger')
    
    return redirect(url_for('tarea.listar_tareas'))

@tarea_bp.route('/tareas/editar/<int:id>', methods=['POST'])
@login_required
def editar_tarea(id):
    estado = request.form['estado']
    
    tarea_model = TareaModel()
    resultado = tarea_model.actualizar_estado(id, estado)
    
    if resultado:
        registrar_actividad(session['usuario']['id'], f"Actualizó estado de tarea ID {id} a {estado}", 'tareas', id)
        flash('Estado de tarea actualizado', 'success')
    else:
        flash('Error al actualizar tarea', 'danger')
    
    return redirect(url_for('tarea.listar_tareas'))

@tarea_bp.route('/tareas/eliminar/<int:id>')
@login_required
@roles_required('Administrador', 'Líder de Proyecto')
def eliminar_tarea(id):
    tarea_model = TareaModel()
    resultado = tarea_model.eliminar(id)
    
    if resultado:
        registrar_actividad(session['usuario']['id'], f"Eliminó la tarea ID {id}", 'tareas', id)
        flash('Tarea eliminada exitosamente', 'success')
    else:
        flash('Error al eliminar tarea', 'danger')
    
    return redirect(url_for('tarea.listar_tareas'))