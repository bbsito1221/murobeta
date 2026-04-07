from jose import jwt
from config import SECRET_KEY, ALGORITHM

token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjMsImVtYWlsIjoiZXN0dWRpYW50ZUBsaWNlby5jbCIsInJvbCI6ImVzdHVkaWFudGUiLCJleHAiOjE3NzUxMzA2MjV9.EcKaU-4krcEqzZVvVx_2cOZcdIZls5_RvdP_C-VhMY8"

try:
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    print("✅ Token válido")
    print("Payload:", payload)
except Exception as e:
    print("❌ Error:", e)