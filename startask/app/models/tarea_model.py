from app.utils.database import Database

class TareaModel:
    def __init__(self):
        self.db = Database()
    
    def obtener_todas(self):
        """Obtiene todas las tareas activas"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("""
                SELECT t.*, p.nombre as proyecto_nombre, u.nombre as asignado_nombre 
                FROM tareas t 
                LEFT JOIN proyectos p ON t.id_proyecto = p.id 
                LEFT JOIN usuarios u ON t.id_asignado = u.id 
                WHERE t.estado_registro = 'activo'
                ORDER BY t.prioridad DESC, t.fecha_vencimiento ASC
            """)
            tareas = cursor.fetchall()
            cursor.close()
            conn.close()
            return tareas
        return []
    
    def obtener_por_usuario(self, id_usuario, limite=None):
        """Obtiene tareas asignadas a un usuario específico"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor(dictionary=True)
            query = """
                SELECT t.*, p.nombre as proyecto_nombre 
                FROM tareas t 
                LEFT JOIN proyectos p ON t.id_proyecto = p.id 
                WHERE t.estado_registro = 'activo' AND t.id_asignado = %s
                ORDER BY t.prioridad DESC, t.fecha_vencimiento ASC
            """
            if limite:
                query += " LIMIT %s"
                cursor.execute(query, (id_usuario, limite))
            else:
                cursor.execute(query, (id_usuario,))
            tareas = cursor.fetchall()
            cursor.close()
            conn.close()
            return tareas
        return []
    
    def crear(self, titulo, descripcion, id_proyecto, id_asignado):
        """Crea una nueva tarea"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO tareas (titulo, descripcion, id_proyecto, id_asignado, prioridad)
                VALUES (%s, %s, %s, %s, 'media')
            """, (titulo, descripcion, id_proyecto, id_asignado))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        return False
    
    def actualizar_estado(self, id_tarea, estado):
        """Actualiza el estado de una tarea"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE tareas SET estado = %s WHERE id = %s", (estado, id_tarea))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        return False
    
    def eliminar(self, id_tarea):
        """Elimina una tarea (cambia estado a inactivo)"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE tareas SET estado_registro = 'inactivo' WHERE id = %s", (id_tarea,))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        return False
    
    def obtener_estadisticas(self):
        """Obtiene estadísticas de tareas"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT COUNT(*) as total FROM tareas WHERE estado_registro = 'activo'")
            total_tareas = cursor.fetchone()
            
            cursor.execute("SELECT COUNT(*) as total FROM tareas WHERE estado = 'completada' AND estado_registro = 'activo'")
            tareas_completadas = cursor.fetchone()
            
            cursor.close()
            conn.close()
            
            return {
                'total_tareas': total_tareas['total'],
                'tareas_completadas': tareas_completadas['total']
            }
        return {'total_tareas': 0, 'tareas_completadas': 0}