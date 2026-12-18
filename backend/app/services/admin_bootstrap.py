"""Bootstrap seguro y opcional del primer administrador."""
import os
from sqlalchemy import select
from app.core.security import hash_password
from app.database.connection import SessionLocal
from app.models.entities import AuditLog, User

def bootstrap_admin() -> str:
    email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("ADMIN_PASSWORD", "")
    if not email and not password:
        return "skipped"
    if not email or not password:
        raise RuntimeError("ADMIN_EMAIL y ADMIN_PASSWORD deben configurarse juntos.")
    if len(password) < 12:
        raise RuntimeError("ADMIN_PASSWORD debe tener al menos 12 caracteres.")
    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == email))
        if existing:
            return "exists"
        user = User(email=email, password_hash=hash_password(password), role="admin", active=True)
        db.add(user)
        db.add(AuditLog(actor=email, action="ADMIN_BOOTSTRAPPED", detail="Administrador inicial creado automáticamente al iniciar la API."))
        db.commit()
        return "created"
