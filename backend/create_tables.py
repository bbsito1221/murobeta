from database.connection import engine, Base
import models

print("Conectando a la base de datos...")
print("Creando tablas...")

Base.metadata.create_all(bind=engine)

print("✅ Tablas creadas exitosamente.")