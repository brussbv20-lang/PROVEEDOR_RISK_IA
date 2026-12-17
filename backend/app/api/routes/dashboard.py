from fastapi import APIRouter,Depends,Query
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user,get_db
from app.models.entities import User
from app.services.dashboard_service import dashboard_summary,category_breakdown,yearly_breakdown,top_providers,geography_breakdown
router=APIRouter(prefix="/dashboard",tags=["dashboard"])
@router.get("/summary")
def summary(_user:User=Depends(get_current_user),db:Session=Depends(get_db)): return dashboard_summary(db)
@router.get("/categories")
def categories(_user:User=Depends(get_current_user),db:Session=Depends(get_db)): return category_breakdown(db)
@router.get("/years")
def years(_user:User=Depends(get_current_user),db:Session=Depends(get_db)): return yearly_breakdown(db)
@router.get("/top-providers")
def providers(limit:int=Query(10,ge=1,le=50),_user:User=Depends(get_current_user),db:Session=Depends(get_db)): return top_providers(db,limit)
@router.get("/geography")
def geography(_user:User=Depends(get_current_user),db:Session=Depends(get_db)): return geography_breakdown(db)
