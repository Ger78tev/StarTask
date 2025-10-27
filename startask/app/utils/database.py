import mysql.connector
from mysql.connector import Error
from config import Config

class Database:
    def __init__(self):
        self.config = Config()
    
    def conectar(self):
        """Establece conexión con la base de datos MySQL"""
        try:
            connection = mysql.connector.connect(
                host=self.config.DB_HOST,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD,
                database=self.config.DB_NAME
            )
            return connection
        except Error as e:
            print(f"Error conectando a MySQL: {e}")
            return None
    
    def crear_base_datos(self):
        """Crea la base de datos si no existe"""
        try:
            conn = mysql.connector.connect(
                host=self.config.DB_HOST,
                user=self.config.DB_USER,
                password=self.config.DB_PASSWORD
            )
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.config.DB_NAME}")
            cursor.close()
            conn.close()
        except Error as e:
            print(f"Error creando base de datos: {e}")
    
    def crear_tablas(self):
        """Crea todas las tablas necesarias"""
        try:
            conn = self.conectar()
            cursor = conn.cursor()
            
            # Tabla de usuarios
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    rol ENUM('Administrador', 'Líder de Proyecto', 'Colaborador') NOT NULL,
                    estado ENUM('activo', 'inactivo') DEFAULT 'activo',
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tabla de proyectos
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS proyectos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nombre VARCHAR(200) NOT NULL,
                    descripcion TEXT,
                    fecha_inicio DATE,
                    fecha_fin DATE,
                    estado ENUM('activo', 'inactivo', 'completado') DEFAULT 'activo',
                    id_lider INT,
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_lider) REFERENCES usuarios(id)
                )
            """)
            
            # Tabla de tareas
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tareas (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    titulo VARCHAR(200) NOT NULL,
                    descripcion TEXT,
                    id_proyecto INT,
                    id_asignado INT,
                    estado ENUM('pendiente', 'en_progreso', 'completada') DEFAULT 'pendiente',
                    prioridad ENUM('baja', 'media', 'alta') DEFAULT 'media',
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    fecha_vencimiento DATE,
                    estado_registro ENUM('activo', 'inactivo') DEFAULT 'activo',
                    FOREIGN KEY (id_proyecto) REFERENCES proyectos(id),
                    FOREIGN KEY (id_asignado) REFERENCES usuarios(id)
                )
            """)
            
            # Tabla de historial de actividades
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS historial_actividades (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    id_usuario INT,
                    accion VARCHAR(200) NOT NULL,
                    tabla_afectada VARCHAR(50),
                    id_registro_afectado INT,
                    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
                )
            """)
            
            conn.commit()
            cursor.close()
            conn.close()
            
        except Error as e:
            print(f"Error creando tablas: {e}")
    
    def insertar_datos_prueba(self):
        """Inserta datos iniciales de prueba"""
        try:
            conn = self.conectar()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute("SELECT COUNT(*) as count FROM usuarios")
            if cursor.fetchone()['count'] == 0:
                
                usuarios = [
                    ("Gerald Baños", "gerald@startask.com", "gerald123", "Administrador"),
                    ("David Salazar", "david@startask.com", "david123", "Líder de Proyecto"),
                    ("Sebastian Suarez", "sebastian@startask.com", "sebastian123", "Colaborador")
                ]
                
                for usuario in usuarios:
                    cursor.execute(
                        "INSERT INTO usuarios (nombre, email, password, rol) VALUES (%s, %s, %s, %s)",
                        usuario
                    )
                
                # Proyecto de ejemplo
                cursor.execute("""
                    INSERT INTO proyectos (nombre, descripcion, id_lider)
                    VALUES ('Proyecto Demo StarTask', 'Proyecto de demostración del sistema', 2)
                """)
                
                # Tareas de ejemplo
                tareas = [
                    ("Diseñar interfaz login", "Crear diseño moderno para página de login", 1, 3, 'pendiente', 'alta'),
                    ("Configurar base de datos", "Implementar modelos y conexión DB", 1, 2, 'en_progreso', 'alta'),
                    ("Documentación del sistema", "Redactar manual de usuario", 1, 3, 'pendiente', 'media')
                ]
                
                for tarea in tareas:
                    cursor.execute("""
                        INSERT INTO tareas (titulo, descripcion, id_proyecto, id_asignado, estado, prioridad)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, tarea)
                
                conn.commit()
                print("✅ Datos de prueba insertados correctamente")
            
            cursor.close()
            conn.close()
            
        except Error as e:
            print(f"Error insertando datos de prueba: {e}")
    
    def inicializar(self):
        """Inicializa toda la base de datos"""
        print("🔄 INICIALIZANDO BASE DE DATOS STARTASK...")
        self.crear_base_datos()
        self.crear_tablas()
        self.insertar_datos_prueba()
        print("✅ Base de datos lista para usar!")