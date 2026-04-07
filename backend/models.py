# Importamos los tipos de columnas que vamos a usar
from sqlalchemy import Column, DateTime, DECIMAL, Time, Integer, Text, String, Boolean, Date, Enum, ForeignKey
# Importamos relationship para definir relaciones entre tablas
from sqlalchemy.orm import relationship
# Importamos la Base desde connection.py (la clase base para todos los modelos)
from database.connection import Base
# Importamos enum para crear tipos enumerados
import enum
from datetime import datetime

# Definimos una clase que hereda de str y de enum.Enum
class RolEnum(str, enum.Enum):
    # Cada línea es un posible valor
    estudiante = "estudiante"   # Cuando usemos RolEnum.estudiante, su valor será "estudiante"
    profesor = "profesor"
    apoderado = "apoderado"
    director = "director"
    visitante = "visitante"

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    rut = Column(String(12), unique=True, nullable=False)
    primer_nombre = Column(String(100), nullable=False)
    segundo_nombre = Column(String(100), nullable= True)
    apellido_paterno = Column(String(100), nullable=False)
    apellido_materno = Column(String(100), nullable=True)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    telefono = Column(String(20))
    fecha_nacimiento = Column(Date)
    rol = Column(Enum(RolEnum), nullable=False, default=RolEnum.estudiante)
    activo = Column(Boolean, default=True)
    colegio_id = Column(Integer, ForeignKey("colegios.id"), nullable=True)
    curso_id = Column(Integer, ForeignKey("cursos.id"), nullable=True)

    colegio = relationship("Colegio", back_populates="usuarios")
    curso = relationship("Curso", back_populates="usuarios", foreign_keys=[curso_id])


class Colegio(Base):
    __tablename__ = "colegios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(200), nullable=False)
    codigo_acceso = Column(String(20), unique=True, nullable=False)
    direccion = Column(Text, nullable=True)
    telefono = Column(String(20), nullable=True)
    
    cursos = relationship("Curso", back_populates="colegio")
    usuarios = relationship("Usuario", back_populates="colegio")


class Curso(Base):
    __tablename__ = "cursos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(50), nullable=False)
    colegio_id = Column(Integer, ForeignKey("colegios.id"), nullable=False)
    profesor_jefe_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)

    colegio = relationship("Colegio", back_populates="cursos")
    profesor_jefe = relationship("Usuario", foreign_keys=[profesor_jefe_id])
    usuarios = relationship("Usuario", back_populates="curso", foreign_keys=[Usuario.curso_id])
    evaluaciones = relationship("Evaluacion", back_populates="curso")

class Asignatura(Base):
    __tablename__ = "asignaturas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text, nullable=True)


class CursoAsignatura(Base):
    __tablename__ = "curso_asignaturas"

    id= Column(Integer, primary_key=True, autoincrement=True)
    curso_id = Column(Integer, ForeignKey("cursos.id"), nullable=False)
    asignatura_id = Column(Integer, ForeignKey("asignaturas.id"), nullable=False)

class Evaluacion(Base):
    __tablename__ = "evaluaciones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    titulo = Column(String(200), nullable=False)
    descripcion = Column(Text, nullable=True)
    tipo = Column(Enum("prueba", "trabajo", "proyecto", "otro"), nullable=False)
    fecha = Column(Date, nullable=False)
    hora = Column(Time, nullable=True)
    curso_id = Column(Integer,  ForeignKey("cursos.id"), nullable=False)
    asignatura_id = Column(Integer, ForeignKey("asignaturas.id"), nullable=False)
    profesor_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    porcentaje = Column(DECIMAL(5,2), nullable=True)
    activo = Column(Boolean, default=True)

    curso = relationship("Curso", back_populates="evaluaciones")
    asignatura = relationship("Asignatura")
    profesor = relationship("Usuario", foreign_keys=[profesor_id])
    notas = relationship("Nota", back_populates="evaluacion")

class Nota(Base):
    __tablename__ = "notas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    evaluacion_id = Column(Integer, ForeignKey("evaluaciones.id"), nullable=False)
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    nota = Column(DECIMAL(5,2), nullable=True)
    observacion = Column(Text, nullable=True)

    evaluacion = relationship("Evaluacion", back_populates="notas")
    estudiante = relationship("Usuario", foreign_keys=[estudiante_id])


class HorarioDisponible(Base):
    __tablename__ = "horarios_disponibles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profesor_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    dia_semana = Column(Integer, nullable=False)
    hora_inicio = Column(Time, nullable=False)
    hora_fin = Column(Time, nullable=False)
    activo = Column(Boolean, default=False)

class Cita(Base):
    __tablename__ = "citas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    profesor_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    horario_disponible_id = Column(Integer, ForeignKey("horarios_disponibles.id"), nullable=False)
    fecha = Column(Date, nullable=False)
    estado = Column(Enum("pendiente", "confirmada", "cancelada", "completada"), default="pendiente")
    motivo = Column(Text, nullable=True)

    estudiante = relationship("Usuario", foreign_keys=[estudiante_id])
    profesor = relationship("Usuario", foreign_keys=[profesor_id])
    horario_disponible = relationship("HorarioDisponible")


class Publicacion(Base):
    __tablename__ = "publicaciones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    contenido = Column(Text, nullable=False)
    imagen_url = Column(String(500), nullable=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    curso_id = Column(Integer, ForeignKey("cursos.id"), nullable=True)
    activo = Column(Boolean, default=True)
    tipo = Column(Enum("institucional", "estudiantil"), nullable=False)
    alcance = Column(Enum("global", "por_curso"), nullable=False, default="por_curso")
    
    usuario = relationship("Usuario")
    curso = relationship("Curso")
    comentarios = relationship("Comentario", back_populates="publicacion")

class Comentario(Base):
    __tablename__ = "comentarios"

    id = Column(Integer, primary_key=True, autoincrement=True)
    publicacion_id = Column(Integer, ForeignKey("publicaciones.id"), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    contenido = Column(Text, nullable=False)
    padre_id = Column(Integer, ForeignKey("comentarios.id"), nullable=True)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    activo = Column(Boolean, default=True)

    publicacion = relationship("Publicacion", back_populates="comentarios")
    usuario = relationship("Usuario")
    respuestas = relationship("Comentario", backref="padre", remote_side=[id])


class Mensaje(Base):
    __tablename__ = "mensajes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    emisor_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    receptor_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    contenido = Column(Text, nullable=True)
    tipo_archivo = Column(Enum("imagen", "video"), nullable=True)
    archivo_url = Column(String(500), nullable=True)
    fecha_envio = Column(DateTime, default=datetime.utcnow)
    leido = Column(Boolean, default=False)

    emisor = relationship("Usuario", foreign_keys=[emisor_id])
    receptor = relationship("Usuario", foreign_keys=[receptor_id])


class Atraso(Base):
    __tablename__ = "atrasos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    fecha = Column(Date, nullable=False)
    hora_llegada = Column(Time, nullable=True)
    tipo = Column(Enum("atraso", "inasistencia", "justificado"), nullable=False)
    motivo = Column(Text, nullable=True)
    registrado_por = Column(Integer, ForeignKey("usuarios.id"), nullable=False)

    estudiante = relationship("Usuario", foreign_keys=[estudiante_id])
    registrador = relationship("Usuario", foreign_keys=[registrado_por])


class Anotacion(Base):
    __tablename__ = "anotaciones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    profesor_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    titulo = Column(String(200), nullable=False)
    contenido = Column(Text, nullable=False)
    fecha = Column(DateTime, default=datetime.utcnow)
    visible_apoderado = Column(Boolean, default=False)

    estudiante = relationship("Usuario", foreign_keys=[estudiante_id])
    profesor = relationship("Usuario", foreign_keys=[profesor_id])


class ApoderadoEstudiante(Base):
    __tablename__ = "apoderados_estudiantes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    apoderado_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
"""
Resumen final de modelos creados:
Modelo	Tabla en MySQL	Propósito
Usuario	usuarios	Todos los usuarios del sistema
Colegio	colegios	Instituciones educativas
Curso	cursos	Cursos de cada colegio
Asignatura	asignaturas	Materias (Matemáticas, Lenguaje, etc.)
CursoAsignatura	curso_asignaturas	Relación muchos a muchos entre cursos y asignaturas
Evaluacion	evaluaciones	Pruebas, trabajos programados
Nota	notas	Calificaciones de estudiantes
HorarioDisponible	horarios_disponibles	Franjas de atención de profesores
Cita	citas	Reservas de tutorías
Publicacion	publicaciones	Muro social
Comentario	comentarios	Comentarios en publicaciones (con respuestas)
Mensaje	mensajes	Chat privado entre usuarios
Atraso	atrasos	Registro de llegadas tarde o inasistencias
Anotacion	anotaciones	Observaciones internas (visibles o no al apoderado)
"""