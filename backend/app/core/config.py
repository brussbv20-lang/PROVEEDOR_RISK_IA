import os
from pathlib import Path
PROJECT_ROOT=Path(__file__).resolve().parents[3]
DATA_DIR=PROJECT_ROOT/"data"
DATABASE_URL=os.getenv("DATABASE_URL",f"sqlite:///{(DATA_DIR/'proveedor_risk_ai.db').as_posix()}")
# Render/Supabase URLs often arrive as postgresql://; this project uses psycopg v3.
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL=DATABASE_URL.replace("postgresql://","postgresql+psycopg://",1)
API_PREFIX=os.getenv("API_PREFIX","/api/v1")
APP_NAME=os.getenv("APP_NAME","PROVEEDOR RISK AI")
DB_POOL_SIZE=int(os.getenv("DB_POOL_SIZE","5"))
DB_MAX_OVERFLOW=int(os.getenv("DB_MAX_OVERFLOW","10"))
ENVIRONMENT=os.getenv("ENVIRONMENT","development").lower()
JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY","dev-only-change-this-secret-before-deploying-123456")
JWT_ALGORITHM=os.getenv("JWT_ALGORITHM","HS256")
ACCESS_TOKEN_EXPIRE_MINUTES=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES","30"))
CORS_ORIGINS=[x.strip() for x in os.getenv("CORS_ORIGINS","http://localhost:5173,http://127.0.0.1:5173").split(",") if x.strip()]
TRUSTED_HOSTS=[x.strip() for x in os.getenv("TRUSTED_HOSTS","").split(",") if x.strip()]
LOGIN_RATE_LIMIT_ATTEMPTS=int(os.getenv("LOGIN_RATE_LIMIT_ATTEMPTS","5"))
LOGIN_RATE_LIMIT_WINDOW_SECONDS=int(os.getenv("LOGIN_RATE_LIMIT_WINDOW_SECONDS","60"))
if ENVIRONMENT=="production":
    if len(JWT_SECRET_KEY)<32 or JWT_SECRET_KEY.startswith("dev-only-"):
        raise RuntimeError("En producción debes configurar JWT_SECRET_KEY con al menos 32 caracteres aleatorios.")
    if not CORS_ORIGINS or "*" in CORS_ORIGINS:
        raise RuntimeError("En producción CORS_ORIGINS debe contener dominios explícitos; no se permite '*'.")
if ACCESS_TOKEN_EXPIRE_MINUTES<5 or ACCESS_TOKEN_EXPIRE_MINUTES>1440:
    raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES debe estar entre 5 y 1440.")
if LOGIN_RATE_LIMIT_ATTEMPTS<1 or LOGIN_RATE_LIMIT_WINDOW_SECONDS<1:
    raise RuntimeError("Los límites de login deben ser enteros positivos.")
