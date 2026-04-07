import os
from datetime import timedelta

# Clave secreta para firmar los tokens (en producción, usar variable de entorno)
SECRET_KEY = "mi_clave_secreta_para_desarrollo_123456"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30