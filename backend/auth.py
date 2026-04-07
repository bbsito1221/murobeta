from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
from database.connection import get_db
import models

def crear_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verificar_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None

def obtener_usuario_actual(token: str, db):
    payload = verificar_token(token)
    if payload is None:
        return None
    
    usuario_id = payload.get("sub")
    if usuario_id is None:
        return None
    
    usuario = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    return usuario

# Dependencia para FastAPI
security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials
    usuario = obtener_usuario_actual(token, db)
    
    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return usuario

def get_current_estudiante(
    usuario: models.Usuario = Depends(get_current_user)
) -> models.Usuario:
    """
    Dependencia que solo permite acceso a usuarios con rol 'estudiante'.
    Si el usuario no es estudiante, lanza error 403.
    """
    if usuario.rol != models.RolEnum.estudiante:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado. Se requiere rol de estudiante."
        )
    return usuario

def get_current_profesor(
    usuario: models.Usuario = Depends(get_current_user)
) -> models.Usuario:
    """
    Dependencia que solo permite acceso a usuarios con rol 'profesor'.
    Si el usuario no es profesor, lanza error 403.
    """
    if usuario.rol != models.RolEnum.profesor:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado. Se requiere rol de profesor."
        )
    return usuario

def get_current_director(
    usuario: models.Usuario = Depends(get_current_user)
) -> models.Usuario:
    """
    Dependencia que solo permite acceso a usuarios con rol 'director'.
    """
    if usuario.rol != models.RolEnum.director:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acceso denegado. Se requiere rol de director."
        )
    return usuario