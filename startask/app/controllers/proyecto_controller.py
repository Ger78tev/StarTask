from flask import Blueprint, render_template, request, flash, redirect, url_for, session, make_response
from app.utils.helpers import login_required, roles_required, registrar_actividad
from app.models.proyecto_model import ProyectoModel
from datetime import datetime
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

proyecto_bp = Blueprint('proyecto', __name__)

@proyecto_bp.route('/proyectos')
@login_required
def listar_proyectos():
    proyecto_model = ProyectoModel()
    usuario_actual = session['usuario']
    
    if usuario_actual['rol'] == 'Colaborador':
        proyectos = proyecto_model.obtener_por_usuario(usuario_actual['id'])
    else:
        proyectos = proyecto_model.obtener_todos()
    
    return render_template('proyectos.html', proyectos=proyectos)

@proyecto_bp.route('/proyectos/crear', methods=['POST'])
@login_required
@roles_required('Administrador', 'Líder de Proyecto')
def crear_proyecto():
    nombre = request.form['nombre']
    descripcion = request.form['descripcion']
    id_lider = session['usuario']['id']
    
    proyecto_model = ProyectoModel()
    resultado = proyecto_model.crear(nombre, descripcion, id_lider)
    
    if resultado:
        registrar_actividad(id_lider, f"Creó el proyecto '{nombre}'", 'proyectos')
        flash('Proyecto creado exitosamente', 'success')
    else:
        flash('Error al crear proyecto', 'danger')
    
    return redirect(url_for('proyecto.listar_proyectos'))

@proyecto_bp.route('/proyectos/editar/<int:id>', methods=['POST'])
@login_required
@roles_required('Administrador', 'Líder de Proyecto')
def editar_proyecto(id):
    nombre = request.form['nombre']
    descripcion = request.form['descripcion']
    
    proyecto_model = ProyectoModel()
    proyecto = proyecto_model.obtener_por_id(id)
    
    if not proyecto:
        flash('Proyecto no encontrado', 'danger')
        return redirect(url_for('proyecto.listar_proyectos'))
    
    resultado = proyecto_model.actualizar(id, nombre, descripcion)
    
    if resultado:
        registrar_actividad(session['usuario']['id'], f"Editó el proyecto '{nombre}'", 'proyectos', id)
        flash('Proyecto actualizado exitosamente', 'success')
    else:
        flash('Error al actualizar proyecto', 'danger')
    
    return redirect(url_for('proyecto.listar_proyectos'))

@proyecto_bp.route('/proyectos/eliminar/<int:id>')
@login_required
@roles_required('Administrador', 'Líder de Proyecto')
def eliminar_proyecto(id):
    proyecto_model = ProyectoModel()
    proyecto = proyecto_model.obtener_por_id(id)
    
    if not proyecto:
        flash('Proyecto no encontrado', 'danger')
        return redirect(url_for('proyecto.listar_proyectos'))
    
    resultado = proyecto_model.eliminar(id)
    
    if resultado:
        registrar_actividad(session['usuario']['id'], f"Eliminó el proyecto ID {id}", 'proyectos', id)
        flash('Proyecto eliminado exitosamente', 'success')
    else:
        flash('Error al eliminar proyecto', 'danger')
    
    return redirect(url_for('proyecto.listar_proyectos'))

@proyecto_bp.route('/reporte/proyectos')
@login_required
def reporte_proyectos():
    proyecto_model = ProyectoModel()
    proyectos = proyecto_model.obtener_todos()
    
    # Crear PDF
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Título
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, height - 100, "Reporte de Proyectos - StarTask")
    
    # Información
    p.setFont("Helvetica", 10)
    p.drawString(100, height - 130, f"Generado por: {session['usuario']['nombre']}")
    p.drawString(100, height - 150, f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    
    # Tabla de proyectos
    y = height - 200
    p.setFont("Helvetica-Bold", 12)
    p.drawString(100, y, "Proyectos Activos:")
    
    y -= 30
    p.setFont("Helvetica", 10)
    
    for proyecto in proyectos:
        if y < 100:
            p.showPage()
            p.setFont("Helvetica", 10)
            y = height - 100
        
        p.drawString(120, y, f"• {proyecto['nombre']}")
        p.drawString(140, y - 15, f"Líder: {proyecto['lider_nombre']}")
        y -= 40
    
    p.save()
    buffer.seek(0)
    
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=reporte_proyectos.pdf'
    return response