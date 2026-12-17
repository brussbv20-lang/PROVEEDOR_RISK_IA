from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy import func,or_,select
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user,get_db
from app.models.entities import Provider,Sanction,User
from app.schemas.provider import ProviderDetail,ProviderRead
router=APIRouter(prefix="/providers",tags=["providers"])
@router.get("",response_model=dict)
def search_providers(ruc:str|None=Query(None,min_length=11,max_length=11),q:str|None=Query(None,min_length=2,max_length=150),department:str|None=None,page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    stmt=select(Provider)
    if ruc: stmt=stmt.where(Provider.ruc==ruc)
    if q:
        p=f"%{q.strip()}%"; stmt=stmt.where(or_(Provider.ruc.ilike(p),Provider.name.ilike(p)))
    if department: stmt=stmt.where(Provider.department.ilike(f"%{department.strip()}%"))
    total=db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows=db.scalars(stmt.order_by(Provider.name,Provider.ruc).offset((page-1)*page_size).limit(page_size)).all()
    counts=dict(db.execute(select(Sanction.ruc,func.count(Sanction.id)).where(Sanction.ruc.in_([p.ruc for p in rows])).group_by(Sanction.ruc)).all()) if rows else {}
    items=[ProviderRead(ruc=p.ruc,name=p.name,department=p.department,province=p.province,district=p.district,ubigeo=p.ubigeo,sanctions_count=counts.get(p.ruc,0)) for p in rows]
    return {"items":items,"total":total,"page":page,"page_size":page_size,"pages":(total+page_size-1)//page_size}
@router.get("/{ruc}",response_model=ProviderDetail)
def provider_detail(ruc:str,_user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    if len(ruc)!=11 or not ruc.isdigit(): raise HTTPException(422,"El RUC debe contener exactamente 11 dígitos.")
    provider=db.scalar(select(Provider).where(Provider.ruc==ruc))
    if provider is None: raise HTTPException(404,"Proveedor no encontrado.")
    sanctions=db.scalars(select(Sanction).where(Sanction.ruc==ruc).order_by(Sanction.start_date.desc().nullslast(),Sanction.id)).all()
    return ProviderDetail(ruc=provider.ruc,name=provider.name,department=provider.department,province=provider.province,district=provider.district,ubigeo=provider.ubigeo,sanctions_count=len(sanctions),sanctions=sanctions)
