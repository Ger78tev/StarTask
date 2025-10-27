from app.utils.database import Database

class UsuarioModel:
    def __init__(self):
        self.db = Database()
    
    def obtener_por_email(self, email):
        """Obtiene un usuario por su email"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM usuarios WHERE email = %s AND estado = 'activo'", (email,))
            usuario = cursor.fetchone()
            cursor.close()
            conn.close()
            return usuario
        return None
    
    def verificar_login(self, email, password):
        """Verifica credenciales de login"""
        usuario = self.obtener_por_email(email)
        if usuario and usuario['password'] == password:
            return usuario
        return None
    
    def obtener_usuarios_activos(self):
        """Obtiene todos los usuarios activos"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id, nombre, email, rol FROM usuarios WHERE estado = 'activo'")
            usuarios = cursor.fetchall()
            cursor.close()
            conn.close()
            return usuarios
        return []
    
    def obtener_por_id(self, id_usuario):
        """Obtiene usuario por ID"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM usuarios WHERE id = %s", (id_usuario,))
            usuario = cursor.fetchone()
            cursor.close()
            conn.close()
            return usuario
        return None
    
    def crear(self, nombre, email, password, rol):
        """Crea un nuevo usuario"""
        conn = self.db.conectar()
        if conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO usuarios (nombre, email, password, rol)
                VALUES (%s, %s, %s, %s)
            """, (nombre, email, password, rol))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        return False