from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from database.connection import get_db
import models
from passlib.hash import pbkdf2_sha256
from fastapi import HTTPException, status
from schemas import UsuarioCreate, UsuarioLogin, EvaluacionCreate, NotaCreate, PublicacionCreate
from auth import crear_token, verificar_token, get_current_user
from passlib.hash import pbkdf2_sha256
from fastapi import FastAPI, Depends, HTTPException, status
from auth import get_current_estudiante, get_current_user, get_current_profesor, get_current_director
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Sistema Escolar API", version="1.0.0")
# Configuración CORS (permite que el frontend se comunique con el backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite cualquier origen (para desarrollo)
    allow_credentials=True,
    allow_methods=["*"],  # Permite todos los métodos (GET, POST, etc.)
    allow_headers=["*"],  # Permite todos los headers
)
# Configuración para extraer token del header Authorization
security = HTTPBearer()

@app.get("/")
def root():
    return {"mensaje": "Sistema Escolar API funcionando"}


@app.get("/usuarios")
def listar_usuarios(
    usuario: models.Usuario = Depends(get_current_director),
    db: Session = Depends(get_db)
):
    """
    Lista todos los usuarios. Solo accesible para directores.
    """
    usuarios = db.query(models.Usuario).all()
    
    resultado = []
    for u in usuarios:
        resultado.append({
            "id": u.id,
            "nombre_completo": f"{u.primer_nombre} {u.apellido_paterno}",
            "email": u.email,
            "rol": u.rol.value
        })
    
    return resultado


@app.post("/registro", status_code=status.HTTP_201_CREATED)
def registrar_usuario(usuario_data: UsuarioCreate, db: Session = Depends(get_db)):
    # Verificar si el email ya existe
    email_existe = db.query(models.Usuario).filter(models.Usuario.email == usuario_data.email).first()
    if email_existe:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    
    # Verificar si el rut ya existe
    rut_existe = db.query(models.Usuario).filter(models.Usuario.rut == usuario_data.rut).first()
    if rut_existe:
        raise HTTPException(status_code=400, detail="El RUT ya está registrado")
    
    # Encriptar contraseña
    hashed_password = pbkdf2_sha256.hash(usuario_data.password)
    
    # Crear nuevo usuario
    nuevo_usuario = models.Usuario( 
        email=usuario_data.email,
        password_hash=hashed_password,
        primer_nombre=usuario_data.primer_nombre,
        segundo_nombre=usuario_data.segundo_nombre,
        apellido_paterno=usuario_data.apellido_paterno,
        apellido_materno=usuario_data.apellido_materno,
        rut=usuario_data.rut,
        rol=models.RolEnum.estudiante
    )
    
    db.add(nuevo_usuario)
    db.commit()
    db.refresh(nuevo_usuario)
    
    return {
        "mensaje": "Usuario creado exitosamente",
        "usuario_id": nuevo_usuario.id,
        "email": nuevo_usuario.email
    }

@app.post("/login")
def login(usuario_data: UsuarioLogin, db: Session = Depends(get_db)):
    """
    Autentica un usuario y devuelve un token JWT
    """
    # Buscar usuario por email
    usuario = db.query(models.Usuario).filter(models.Usuario.email == usuario_data.email).first()
    
    # Verificar si el usuario existe
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )
    
    # Verificar la contraseña
    if not pbkdf2_sha256.verify(usuario_data.password, usuario.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos"
        )
    
    # Crear token con los datos del usuario
    token_data = {
        "sub": str(usuario.id),
        "email": usuario.email,
        "rol": usuario.rol.value
    }
    token = crear_token(token_data)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "usuario_id": usuario.id,
        "email": usuario.email,
        "rol": usuario.rol.value
    }

@app.get("/perfil")
def obtener_perfil(usuario: models.Usuario = Depends(get_current_user)):
    """
    Obtiene el perfil del usuario autenticado.
    La dependencia get_current_user valida el token automáticamente.
    """
    return {
        "id": usuario.id,
        "nombre_completo": f"{usuario.primer_nombre} {usuario.apellido_paterno}",
        "email": usuario.email,
        "rol": usuario.rol.value
    }

@app.get("/mis-estudiantes")
def mis_estudiantes(
    usuario: models.Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Devuelve los estudiantes del curso del profesor autenticado.
    Solo accesible para usuarios con rol 'profesor'.
    """
    # 1. Verificar que el usuario sea profesor
    if usuario.rol != models.RolEnum.profesor:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo los profesores pueden acceder a esta información"
        )
    
    # 2. Verificar que el profesor tenga un curso asignado
    if usuario.curso_id is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No tienes un curso asignado"
        )
    
    # 3. Buscar los estudiantes de ese curso
    estudiantes = db.query(models.Usuario).filter(
        models.Usuario.curso_id == usuario.curso_id,
        models.Usuario.rol == models.RolEnum.estudiante
    ).all()
    
    # 4. Formatear la respuesta
    resultado = []
    for estudiante in estudiantes:
        resultado.append({
            "id": estudiante.id,
            "nombre_completo": f"{estudiante.primer_nombre} {estudiante.apellido_paterno}",
            "email": estudiante.email,
            "rut": estudiante.rut
        })
    
    return {
        "curso_id": usuario.curso_id,
        "total_estudiantes": len(resultado),
        "estudiantes": resultado
    }


@app.post("/evaluaciones", status_code=status.HTTP_201_CREATED)
def crear_evaluacion(
    evaluacion_data: EvaluacionCreate,
    usuario: models.Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Crea una nueva evaluación. Solo accesible para profesores.
    """
    # 1. Verificar que el usuario sea profesor
    if usuario.rol != models.RolEnum.profesor:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo los profesores pueden crear evaluaciones"
        )
    
    # 2. Verificar que el curso existe
    curso = db.query(models.Curso).filter(models.Curso.id == evaluacion_data.curso_id).first()
    if curso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El curso no existe"
        )
    
    # 3. Verificar que la asignatura existe
    asignatura = db.query(models.Asignatura).filter(models.Asignatura.id == evaluacion_data.asignatura_id).first()
    if asignatura is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La asignatura no existe"
        )
    
    # 4. Crear la evaluación
    nueva_evaluacion = models.Evaluacion(
        titulo=evaluacion_data.titulo,
        descripcion=evaluacion_data.descripcion,
        tipo=evaluacion_data.tipo,
        fecha=evaluacion_data.fecha,
        hora=evaluacion_data.hora,
        curso_id=evaluacion_data.curso_id,
        asignatura_id=evaluacion_data.asignatura_id,
        profesor_id=usuario.id,
        porcentaje=evaluacion_data.porcentaje,
        activo=True
    )
    
    db.add(nueva_evaluacion)
    db.commit()
    db.refresh(nueva_evaluacion)
    
    return {
        "mensaje": "Evaluación creada exitosamente",
        "evaluacion_id": nueva_evaluacion.id,
        "titulo": nueva_evaluacion.titulo,
        "fecha": nueva_evaluacion.fecha,
        "curso_id": nueva_evaluacion.curso_id,
        "asignatura_id": nueva_evaluacion.asignatura_id
    }


@app.post("/notas", status_code=status.HTTP_201_CREATED)
def ingresar_nota(
    nota_data: NotaCreate,
    usuario: models.Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Ingresa una nota para un estudiante en una evaluación específica.
    Solo accesible para profesores.
    """
    # 1. Verificar que el usuario sea profesor
    if usuario.rol != models.RolEnum.profesor:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo los profesores pueden ingresar notas"
        )
    
    # 2. Verificar que la evaluación existe
    evaluacion = db.query(models.Evaluacion).filter(
        models.Evaluacion.id == nota_data.evaluacion_id
    ).first()
    
    if evaluacion is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La evaluación no existe"
        )
    
    # 3. Verificar que el profesor sea el creador de la evaluación
    if evaluacion.profesor_id != usuario.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No puedes ingresar notas de una evaluación que no creaste"
        )
    
    # 4. Verificar que el estudiante existe
    estudiante = db.query(models.Usuario).filter(
        models.Usuario.id == nota_data.estudiante_id,
        models.Usuario.rol == models.RolEnum.estudiante
    ).first()
    
    if estudiante is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El estudiante no existe"
        )
    
    # 5. Verificar que el estudiante pertenece al curso de la evaluación
    if estudiante.curso_id != evaluacion.curso_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El estudiante no pertenece al curso de esta evaluación"
        )
    
    # 6. Crear la nota
    nueva_nota = models.Nota(
        evaluacion_id=nota_data.evaluacion_id,
        estudiante_id=nota_data.estudiante_id,
        nota=nota_data.nota,
        observacion=nota_data.observacion
    )
    
    db.add(nueva_nota)
    db.commit()
    db.refresh(nueva_nota)
    
    return {
        "mensaje": "Nota ingresada exitosamente",
        "nota_id": nueva_nota.id,
        "estudiante": f"{estudiante.primer_nombre} {estudiante.apellido_paterno}",
        "evaluacion": evaluacion.titulo,
        "nota": nueva_nota.nota
    }

@app.get("/mis-notas")
def mis_notas(
    usuario: models.Usuario = Depends(get_current_estudiante),
    db: Session = Depends(get_db)
):
    # Buscar notas del estudiante
    notas = db.query(models.Nota).filter(
        models.Nota.estudiante_id == usuario.id
    ).all()
    
    # Armar resultado
    resultado = []
    for nota in notas:
        evaluacion = nota.evaluacion
        asignatura = evaluacion.asignatura
        resultado.append({
            "evaluacion_id": evaluacion.id,
            "evaluacion_titulo": evaluacion.titulo,
            "evaluacion_fecha": evaluacion.fecha,
            "asignatura_nombre": asignatura.nombre,
            "nota": nota.nota,
            "observacion": nota.observacion,
            "porcentaje": evaluacion.porcentaje
        })
    
    return {
        "total_notas": len(resultado),
        "notas": resultado
    }


@app.get("/mis-estudiantes-notas")
def mis_estudiantes_notas(
    profesor: models.Usuario = Depends(get_current_profesor),
    db: Session = Depends(get_db)
):
    # 1. Verificar que el profesor tenga curso
    if profesor.curso_id is None:
        raise HTTPException(
            status_code=404,
            detail="No tienes un curso asignado"
        )
    
    # 2. Obtener el curso
    curso = db.query(models.Curso).filter(models.Curso.id == profesor.curso_id).first()
    
    # 3. Obtener estudiantes del curso
    estudiantes = db.query(models.Usuario).filter(
        models.Usuario.curso_id == profesor.curso_id,
        models.Usuario.rol == models.RolEnum.estudiante
    ).all()
    
    # 4. Obtener TODAS las notas de TODOS los estudiantes de una vez (una sola consulta)
    ids_estudiantes = [e.id for e in estudiantes]
    
    todas_las_notas = db.query(models.Nota).filter(
        models.Nota.estudiante_id.in_(ids_estudiantes)
    ).all()
    
    # 5. Organizar notas por estudiante usando un diccionario
    notas_por_estudiante = {}
    for nota in todas_las_notas:
        if nota.estudiante_id not in notas_por_estudiante:
            notas_por_estudiante[nota.estudiante_id] = []
        
        evaluacion = nota.evaluacion
        notas_por_estudiante[nota.estudiante_id].append({
            "evaluacion_id": evaluacion.id,
            "evaluacion_titulo": evaluacion.titulo,
            "fecha": evaluacion.fecha,
            "nota": nota.nota,
            "porcentaje": evaluacion.porcentaje
        })
    
    # 6. Armar resultado
    resultado = []
    for estudiante in estudiantes:
        notas_estudiante = notas_por_estudiante.get(estudiante.id, [])
        resultado.append({
            "estudiante_id": estudiante.id,
            "estudiante_nombre": f"{estudiante.primer_nombre} {estudiante.apellido_paterno}",
            "total_notas": len(notas_estudiante),
            "notas": notas_estudiante
        })
    
    return {
        "curso": curso.nombre,
        "total_estudiantes": len(resultado),
        "estudiantes": resultado
    }


@app.get("/publicaciones")
def listar_publicaciones(
    usuario: models.Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # 1. Obtener cursos a los que tiene acceso según su rol
    if usuario.rol == models.RolEnum.estudiante:
        cursos_acceso = [usuario.curso_id] if usuario.curso_id else []
        tipos_permitidos = ["estudiantil"]
        
    elif usuario.rol == models.RolEnum.profesor:
        cursos_acceso = [usuario.curso_id] if usuario.curso_id else []
        tipos_permitidos = ["estudiantil", "apoderados"]
        
    elif usuario.rol == models.RolEnum.director:
        # Director ve todos los cursos (None significa sin filtro)
        cursos_acceso = None
        tipos_permitidos = ["estudiantil", "apoderados"]
        
    elif usuario.rol == models.RolEnum.apoderado:
        # Obtener cursos de sus hijos
        hijos = db.query(models.Usuario).filter(
            models.Usuario.id.in_(
                db.query(models.ApoderadoEstudiante.estudiante_id).filter(
                    models.ApoderadoEstudiante.apoderado_id == usuario.id
                )
            )
        ).all()
        cursos_acceso = list(set([h.curso_id for h in hijos if h.curso_id]))
        tipos_permitidos = ["apoderados"]
    
    elif usuario.rol == models.RolEnum.visitante:
        # Solo ve publicaciones globales
        query = db.query(models.Publicacion).filter(
            models.Publicacion.activo == True,
            models.Publicacion.alcance == "global"
        )
        publicaciones = query.order_by(models.Publicacion.fecha_creacion.desc()).all()
        
        # Formatear respuesta directamente
        resultado = []
        for pub in publicaciones:
            autor = pub.usuario
            resultado.append({
                "id": pub.id,
                "autor": f"{autor.primer_nombre} {autor.apellido_paterno}",
                "autor_rol": autor.rol.value,
                "contenido": pub.contenido,
                "imagen_url": pub.imagen_url,
                "fecha": pub.fecha_creacion,
                "tipo": pub.tipo,
                "alcance": pub.alcance,
                "curso_id": pub.curso_id
            })
        
        return {
            "total": len(resultado),
            "publicaciones": resultado
        }
    
    else:
        cursos_acceso = []
        tipos_permitidos = []
    
    # 2. Construir consulta base (para roles que no son visitante)
        # Si es director, ve todas (activas e inactivas). Si no, solo activas.
    if usuario.rol == models.RolEnum.director:
        query = db.query(models.Publicacion)
    else:
        query = db.query(models.Publicacion).filter(models.Publicacion.activo == True)
    
    # 3. Agregar filtros según acceso
    if tipos_permitidos:
        query = query.filter(models.Publicacion.tipo.in_(tipos_permitidos))
    
    # Publicaciones por curso
    if cursos_acceso is not None:
        query = query.filter(
            (models.Publicacion.alcance == "global") |
            ((models.Publicacion.alcance == "por_curso") & (models.Publicacion.curso_id.in_(cursos_acceso)))
        )
    else:
        # Director: ve todas las publicaciones por curso + globales
        query = query.filter(
            (models.Publicacion.alcance == "global") |
            (models.Publicacion.alcance == "por_curso")
        )
    
    # 4. Ordenar y ejecutar
    publicaciones = query.order_by(models.Publicacion.fecha_creacion.desc()).all()
    
    # 5. Formatear respuesta
    resultado = []
    for pub in publicaciones:
        autor = pub.usuario
        resultado.append({
            "id": pub.id,
            "autor": f"{autor.primer_nombre} {autor.apellido_paterno}",
            "autor_rol": autor.rol.value,
            "contenido": pub.contenido,
            "imagen_url": pub.imagen_url,
            "fecha": pub.fecha_creacion,
            "tipo": pub.tipo,
            "alcance": pub.alcance,
            "curso_id": pub.curso_id
        })
    
    return {
        "total": len(resultado),
        "publicaciones": resultado
    }


@app.delete("/usuarios/{usuario_id}")
def eliminar_usuario(
    usuario_id: int,
    director: models.Usuario = Depends(get_current_director),
    db: Session = Depends(get_db)
):
    # Buscar el usuario
    usuario_eliminar = db.query(models.Usuario).filter(models.Usuario.id == usuario_id).first()
    
    if not usuario_eliminar:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # No permitir eliminarse a sí mismo
    if usuario_eliminar.id == director.id:
        raise HTTPException(status_code=400, detail="No puedes desactivarte a ti mismo")
    
    # Soft delete: marcar como inactivo
    usuario_eliminar.activo = False
    
    # Opcional: también ocultar sus publicaciones y comentarios
    db.query(models.Publicacion).filter(models.Publicacion.usuario_id == usuario_id).update({"activo": False})
    db.query(models.Comentario).filter(models.Comentario.usuario_id == usuario_id).update({"activo": False})
    
    db.commit()
    
    return {
        "mensaje": f"Usuario {usuario_eliminar.email} desactivado. Contenido oculto.",
        "usuario_id": usuario_id
    }