from database.connection import SessionLocal
from models import (
    Usuario, Colegio, Curso, Asignatura, CursoAsignatura,
    RolEnum, HorarioDisponible
)
from passlib.hash import pbkdf2_sha256
from datetime import datetime

def crear_usuario(db, email, password, primer_nombre, segundo_nombre, apellido_paterno, apellido_materno, rut, rol):
    hashed = pbkdf2_sha256.hash(password)
    usuario = Usuario(
        email=email,
        password_hash=hashed,
        primer_nombre=primer_nombre,
        segundo_nombre=segundo_nombre,
        apellido_paterno=apellido_paterno,
        apellido_materno=apellido_materno,
        rut=rut,
        rol=rol
    )
    db.add(usuario)
    db.flush()
    return usuario

def main():
    db = SessionLocal()
    
    try:
        print("Insertando datos de prueba...")
        
        # 1. Crear colegio
        colegio = Colegio(
            nombre="Liceo A-1",
            codigo_acceso="LICE001",
            direccion="Av. Principal 123",
            telefono="+56912345678"
        )
        db.add(colegio)
        db.flush()
        print(f"✓ Colegio creado: {colegio.nombre}")
        
        # 2. Crear curso
        curso = Curso(
            nombre="3° Medio A",
            colegio_id=colegio.id
        )
        db.add(curso)
        db.flush()
        print(f"✓ Curso creado: {curso.nombre}")
        
        # 3. Crear director
        director = crear_usuario(
            db=db,
            email="director@liceo.cl",
            password="123456",
            primer_nombre="Carlos",
            segundo_nombre=None,
            apellido_paterno="Rodriguez",
            apellido_materno="Lopez",
            rut="11111111-1",
            rol=RolEnum.director
        )
        print(f"✓ Director creado: {director.primer_nombre}")
        
        # 4. Crear profesor
        profesor = crear_usuario(
            db=db,
            email="profesor@liceo.cl",
            password="123456",
            primer_nombre="Ana",
            segundo_nombre=None,
            apellido_paterno="Martinez",
            apellido_materno="Silva",
            rut="22222222-2",
            rol=RolEnum.profesor
        )
        print(f"✓ Profesor creado: {profesor.primer_nombre}")
        
        # 5. Crear estudiante
        estudiante = crear_usuario(
            db=db,
            email="estudiante@liceo.cl",
            password="123456",
            primer_nombre="Luis",
            segundo_nombre="Alberto",
            apellido_paterno="Gonzalez",
            apellido_materno="Perez",
            rut="33333333-3",
            rol=RolEnum.estudiante
        )
        print(f"✓ Estudiante creado: {estudiante.primer_nombre}")
        
        # 6. Asignar curso al estudiante
        estudiante.curso_id = curso.id
        estudiante.colegio_id = colegio.id
        
        # 7. Crear asignatura
        asignatura = Asignatura(
            nombre="Matemáticas",
            descripcion="Álgebra, geometría y cálculo básico"
        )
        db.add(asignatura)
        db.flush()
        print(f"✓ Asignatura creada: {asignatura.nombre}")
        
        # 8. Asignar asignatura al curso
        curso_asignatura = CursoAsignatura(
            curso_id=curso.id,
            asignatura_id=asignatura.id
        )
        db.add(curso_asignatura)
        print(f"✓ Asignatura {asignatura.nombre} asignada al curso {curso.nombre}")
        
        # Guardar todos los cambios
        db.commit()
        print("\n✅ ¡Datos insertados exitosamente!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    main()