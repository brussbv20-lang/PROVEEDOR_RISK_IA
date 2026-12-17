from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.api.dependencies import get_db,require_roles
from app.models.entities import User
from app.schemas.provider import ImportResult
from app.services.gorell_import_service import import_gorell
router=APIRouter(prefix="/admin",tags=["administration"])
@router.post("/import/gorell",response_model=ImportResult)
def import_gorell_dataset(db:Session=Depends(get_db),admin:User=Depends(require_roles("admin"))):
    try: return import_gorell(db,admin.email)
    except FileNotFoundError as exc: raise HTTPException(409,str(exc))
    except Exception:
        db.rollback(); raise
