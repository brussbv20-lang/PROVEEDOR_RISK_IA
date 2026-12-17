from fastapi import APIRouter,Depends,HTTPException,Request,status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user,get_db,require_roles
from app.core.config import ACCESS_TOKEN_EXPIRE_MINUTES
from app.core.security import create_access_token,hash_password,verify_password
from app.core.rate_limit import check_login_limit,reset_login_limit
from app.models.entities import AuditLog,User
from app.schemas.auth import LoginRequest,TokenResponse,UserCreate,UserRead
router=APIRouter(prefix="/auth",tags=["authentication"])
@router.post("/login",response_model=TokenResponse)
def login(payload:LoginRequest,request:Request,db:Session=Depends(get_db)):
    email=str(payload.email).strip().lower(); client_key=request.client.host if request.client else "unknown"
    allowed,retry=check_login_limit(client_key)
    if not allowed: raise HTTPException(status_code=429,detail="Demasiados intentos de inicio de sesión. Inténtalo más tarde.",headers={"Retry-After":str(retry)})
    user=db.scalar(select(User).where(User.email==email))
    if user is None or not user.active or not verify_password(payload.password,user.password_hash):
        db.add(AuditLog(actor=email[:255],action="LOGIN_FAILED",detail=f"Intento fallido desde {client_key}")); db.commit()
        raise HTTPException(status_code=401,detail="Correo o contraseña incorrectos.",headers={"WWW-Authenticate":"Bearer"})
    reset_login_limit(client_key); db.add(AuditLog(actor=user.email,action="LOGIN",detail="Inicio de sesión correcto")); db.commit()
    return TokenResponse(access_token=create_access_token(str(user.id),user.role),expires_in=ACCESS_TOKEN_EXPIRE_MINUTES*60)
@router.get("/me",response_model=UserRead)
def me(user:User=Depends(get_current_user)): return user
@router.post("/logout")
def logout(user:User=Depends(get_current_user)):
    return {"message":"Sesión cerrada en el cliente. Elimina el token de acceso almacenado.","token_revoked":False}
@router.get("/users",response_model=list[UserRead])
def list_users(db:Session=Depends(get_db),_:User=Depends(require_roles("admin"))): return list(db.scalars(select(User).order_by(User.id)).all())
@router.post("/users",response_model=UserRead,status_code=201)
def create_user(payload:UserCreate,db:Session=Depends(get_db),admin:User=Depends(require_roles("admin"))):
    user=User(email=str(payload.email).lower(),password_hash=hash_password(payload.password),role=payload.role,active=True); db.add(user)
    db.add(AuditLog(actor=admin.email,action="USER_CREATED",detail=f"Usuario creado: {user.email}; rol: {user.role}"))
    try: db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(status_code=409,detail="Ya existe un usuario con ese correo.")
    db.refresh(user); return user
@router.patch("/users/{user_id}/deactivate",response_model=UserRead)
def deactivate_user(user_id:int,db:Session=Depends(get_db),admin:User=Depends(require_roles("admin"))):
    user=db.get(User,user_id)
    if user is None: raise HTTPException(status_code=404,detail="Usuario no encontrado.")
    if user.id==admin.id: raise HTTPException(status_code=400,detail="No puedes desactivar tu propia cuenta.")
    user.active=False; db.add(AuditLog(actor=admin.email,action="USER_DEACTIVATED",detail=f"Usuario desactivado: {user.email}")); db.commit(); db.refresh(user); return user
