from fastapi import APIRouter,Depends,Query
from sqlalchemy import func,select
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user,get_db
from app.models.entities import Sanction,User
from app.schemas.provider import SanctionRead
router=APIRouter(prefix="/sanctions",tags=["sanctions"])
@router.get("")
def search_sanctions(ruc:str|None=Query(None,min_length=11,max_length=11),category:str|None=None,label_status:str|None=None,resolution:str|None=None,manual_validation:str|None=None,page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    stmt=select(Sanction)
    if ruc: stmt=stmt.where(Sanction.ruc==ruc)
    if category: stmt=stmt.where(Sanction.category==category)
    if label_status: stmt=stmt.where(Sanction.label_status==label_status)
    if resolution: stmt=stmt.where(Sanction.resolution.ilike(f"%{resolution.strip()}%"))
    if manual_validation: stmt=stmt.where(Sanction.manual_validation==manual_validation)
    total=db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows=db.scalars(stmt.order_by(Sanction.id).offset((page-1)*page_size).limit(page_size)).all()
    return {"items":[SanctionRead.model_validate(x) for x in rows],"total":total,"page":page,"page_size":page_size,"pages":(total+page_size-1)//page_size}
