from sqlalchemy import desc,extract,func,select
from sqlalchemy.orm import Session
from app.models.entities import Provider,Sanction
WARNING=("Estos indicadores describen antecedentes sancionatorios históricos de la fuente GORELL. No representan probabilidades ni predicciones de incumplimiento futuro. La fuente no contiene proveedores sin sanciones.")
def dashboard_summary(db:Session)->dict:
    providers=db.scalar(select(func.count(Provider.id))) or 0
    sanctions=db.scalar(select(func.count(Sanction.id))) or 0
    validated=db.scalar(select(func.count(Sanction.id)).where(Sanction.is_ground_truth.is_(True))) or 0
    pending=db.scalar(select(func.count(Sanction.id)).where(Sanction.manual_validation=="PENDIENTE")) or 0
    amount=db.scalar(select(func.sum(Sanction.fine_amount)))
    dated=db.scalar(select(func.count(Sanction.id)).where(Sanction.start_date.is_not(None))) or 0
    return {"providers_total":providers,"sanctions_total":sanctions,"validated_ground_truth_total":validated,"pending_manual_validation_total":pending,"sanctions_with_start_date_total":dated,"fine_amount_sum":float(amount) if amount is not None else None,"warning":WARNING}
def category_breakdown(db:Session)->dict:
    rows=db.execute(select(Sanction.category,func.count(Sanction.id)).group_by(Sanction.category).order_by(desc(func.count(Sanction.id)))).all()
    total=sum(int(c) for _,c in rows)
    return {"items":[{"category":c or "SIN_CATEGORIA","count":int(n),"percentage":round(int(n)/total*100,2) if total else 0.0} for c,n in rows],"total":total,"warning":WARNING}
def yearly_breakdown(db:Session)->dict:
    y=extract("year",Sanction.start_date).label("year")
    rows=db.execute(select(y,func.count(Sanction.id)).where(Sanction.start_date.is_not(None)).group_by(y).order_by(y)).all()
    return {"items":[{"year":int(a),"count":int(b)} for a,b in rows if a is not None],"warning":"Conteo por año de inicio registrado; no implica tendencia causal ni riesgo futuro."}
def top_providers(db:Session,limit:int=10)->dict:
    rows=db.execute(select(Provider.ruc,Provider.name,func.count(Sanction.id).label("count")).join(Sanction,Sanction.ruc==Provider.ruc).group_by(Provider.id,Provider.ruc,Provider.name).order_by(desc("count"),Provider.ruc).limit(limit)).all()
    return {"items":[{"ruc":r,"name":n,"sanctions_count":int(c)} for r,n,c in rows],"warning":WARNING}
def geography_breakdown(db:Session)->dict:
    rows=db.execute(select(Provider.department,func.count(Sanction.id)).join(Sanction,Sanction.ruc==Provider.ruc).group_by(Provider.department).order_by(desc(func.count(Sanction.id)))).all()
    return {"items":[{"department":d or "SIN_DEPARTAMENTO","count":int(c)} for d,c in rows],"warning":WARNING}
