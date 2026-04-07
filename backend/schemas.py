from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, time

class UsuarioCreate(BaseModel):
    email: EmailStr
    password: str
    primer_nombre: str
    segundo_nombre: Optional[str] = None
    apellido_paterno: str
    apellido_materno: Optional[str] = None
    rut: str

class UsuarioLogin(BaseModel):
    email: EmailStr
    password: str

class EvaluacionCreate(BaseModel):
    titulo: str
    descripcion: Optional[str] = None
    tipo: str
    fecha: date
    hora: Optional[time] = None
    curso_id: int
    asignatura_id: int
    porcentaje: Optional[float] = None

class NotaCreate(BaseModel):
    evaluacion_id: int
    estudiante_id: int
    nota: float
    observacion: Optional[str] = None


class NotaResponse(BaseModel):
    evaluacion_id: int
    evaluacion_titulo: str
    evaluacion_fecha: date
    asignatura_nombre: str
    nota: float
    observacion: Optional[str] = None
    porcentaje: Optional[float] = None


class PublicacionCreate(BaseModel):
    contenido: str
    imagen_url: Optional[str] = None
    curso_id: Optional[int] = None
    tipo: str