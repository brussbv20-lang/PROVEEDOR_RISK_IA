"""Crea el primer administrador sin credenciales predeterminadas.
Ejecutar desde backend/ tras aplicar migraciones con ADMIN_EMAIL y ADMIN_PASSWORD.
"""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from sqlalchemy import select
from app.core.security import hash_password
from app.database.connection import SessionLocal
from app.models.entities import AuditLog,User
email=os.getenv("ADMIN_EMAIL","").strip().lower();password=os.getenv("ADMIN_PASSWORD","")
if not email or not password:raise SystemExit("Configura ADMIN_EMAIL y ADMIN_PASSWORD en el entorno. No se crean credenciales por defecto.")
try:password_hash=hash_password(password)
except ValueError as exc:raise SystemExit(str(exc))
with SessionLocal() as db:
    if db.scalar(select(User).where(User.email==email)):raise SystemExit("Ya existe un usuario con ese correo.")
    db.add(User(email=email,password_hash=password_hash,role="admin",active=True))
    db.add(AuditLog(actor=email,action="ADMIN_BOOTSTRAPPED",detail="Primer administrador creado mediante script seguro."))
    db.commit();print(f"Administrador creado: {email}")
