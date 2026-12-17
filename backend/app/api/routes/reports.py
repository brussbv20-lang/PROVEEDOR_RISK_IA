"""Exportación controlada de reportes y datos históricos."""
from __future__ import annotations
import csv
from io import BytesIO,StringIO
from datetime import datetime,timezone
from decimal import Decimal
from typing import Iterable
from fastapi import APIRouter,Depends,HTTPException,Query
from fastapi.responses import StreamingResponse
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph,SimpleDocTemplate,Spacer,Table,TableStyle
from sqlalchemy import func,select
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user,get_db
from app.models.entities import AuditLog,Provider,Sanction,User
router=APIRouter(prefix="/reports",tags=["reports and exports"])
EXPORT_ROLES={"admin","analyst"}; EXPORT_LIMIT=50000; BATCH_SIZE=1000
PROVIDER_COLUMNS=["ruc","name","department","province","district","ubigeo","sanctions_count"]
SANCTION_COLUMNS=["id","ruc","resolution","infraction","category","label_status","manual_validation","is_ground_truth","source_item","origin_type","period","start_date","end_date","duration","fine_amount"]
def _authorize(user:User):
    if user.role not in EXPORT_ROLES: raise HTTPException(status_code=403,detail="Solo admin y analyst pueden exportar datos masivos.")
def _audit(db:Session,user:User,action:str,detail:str):
    db.add(AuditLog(actor=user.email,action=action,detail=detail[:2000])); db.commit()
def _provider_query(db,ruc,q,department):
    stmt=select(Provider.ruc,Provider.name,Provider.department,Provider.province,Provider.district,Provider.ubigeo,func.count(Sanction.id).label("sanctions_count")).outerjoin(Sanction,Sanction.ruc==Provider.ruc).group_by(Provider.id)
    if ruc: stmt=stmt.where(Provider.ruc==ruc)
    if q:
        p=f"%{q.strip()}%"; stmt=stmt.where(Provider.ruc.ilike(p)|Provider.name.ilike(p))
    if department: stmt=stmt.where(Provider.department.ilike(f"%{department.strip()}%"))
    return stmt.order_by(Provider.name,Provider.ruc)
def _sanction_query(ruc,category,label_status,resolution):
    stmt=select(Sanction)
    if ruc: stmt=stmt.where(Sanction.ruc==ruc)
    if category: stmt=stmt.where(Sanction.category==category)
    if label_status: stmt=stmt.where(Sanction.label_status==label_status)
    if resolution: stmt=stmt.where(Sanction.resolution.ilike(f"%{resolution.strip()}%"))
    return stmt.order_by(Sanction.id)
def _bounded_count(db,stmt):
    total=db.scalar(select(func.count()).select_from(stmt.order_by(None).subquery())) or 0
    if total>EXPORT_LIMIT: raise HTTPException(status_code=413,detail=f"La exportación supera el límite de {EXPORT_LIMIT:,} filas. Aplique filtros.")
    return total
def _cell(value):
    if isinstance(value,Decimal): return str(value)
    if hasattr(value,"isoformat"): return value.isoformat()
    if isinstance(value,str) and value[:1] in {"=","+","-","@","\t","\r"}: return "'"+value
    return value
def _csv_response(headers:list[str],rows:Iterable[tuple],filename:str):
    def generate():
        buf=StringIO(newline=""); writer=csv.writer(buf); writer.writerow(headers); yield "\ufeff"+buf.getvalue()
        buf.seek(0); buf.truncate(0)
        for row in rows:
            writer.writerow([_cell(v) for v in row]); yield buf.getvalue(); buf.seek(0); buf.truncate(0)
    return StreamingResponse(generate(),media_type="text/csv; charset=utf-8",headers={"Content-Disposition":f'attachment; filename="{filename}"'})
@router.get("/providers.csv")
def export_providers_csv(ruc:str|None=Query(None,min_length=11,max_length=11),q:str|None=Query(None,min_length=2,max_length=150),department:str|None=None,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    _authorize(user); stmt=_provider_query(db,ruc,q,department); total=_bounded_count(db,stmt)
    _audit(db,user,"EXPORT_PROVIDERS_CSV",f"rows={total}; ruc={ruc}; department={department}")
    rows=db.execute(stmt.execution_options(stream_results=True,yield_per=BATCH_SIZE))
    return _csv_response(PROVIDER_COLUMNS,rows,"proveedores_gorell.csv")
@router.get("/sanctions.csv")
def export_sanctions_csv(ruc:str|None=Query(None,min_length=11,max_length=11),category:str|None=None,label_status:str|None=None,resolution:str|None=None,user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    _authorize(user); stmt=_sanction_query(ruc,category,label_status,resolution); total=_bounded_count(db,stmt)
    _audit(db,user,"EXPORT_SANCTIONS_CSV",f"rows={total}; ruc={ruc}; category={category}; label_status={label_status}")
    rows=db.scalars(stmt.execution_options(stream_results=True,yield_per=BATCH_SIZE))
    return _csv_response(SANCTION_COLUMNS,((getattr(x,c) for c in SANCTION_COLUMNS) for x in rows),"sanciones_gorell.csv")
@router.get("/workbook.xlsx")
def export_workbook(user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    _authorize(user); ss=select(Sanction).order_by(Sanction.id); ps=_provider_query(db,None,None,None)
    st=_bounded_count(db,ss); pt=_bounded_count(db,ps); _audit(db,user,"EXPORT_WORKBOOK_XLSX",f"providers={pt}; sanctions={st}")
    wb=Workbook(write_only=True); wp=wb.create_sheet("Proveedores"); wp.append(PROVIDER_COLUMNS)
    for row in db.execute(ps.execution_options(stream_results=True,yield_per=BATCH_SIZE)): wp.append([_cell(v) for v in row])
    ws=wb.create_sheet("Sanciones"); ws.append(SANCTION_COLUMNS)
    for x in db.scalars(ss.execution_options(stream_results=True,yield_per=BATCH_SIZE)): ws.append([_cell(getattr(x,c)) for c in SANCTION_COLUMNS])
    out=BytesIO(); wb.save(out); out.seek(0)
    return StreamingResponse(out,media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",headers={"Content-Disposition":'attachment; filename="proveedor_risk_ai_datos.xlsx"'})
@router.get("/summary.pdf")
def export_summary_pdf(user:User=Depends(get_current_user),db:Session=Depends(get_db)):
    _authorize(user)
    providers=db.scalar(select(func.count(Provider.id))) or 0; sanctions=db.scalar(select(func.count(Sanction.id))) or 0
    validated=db.scalar(select(func.count(Sanction.id)).where(Sanction.is_ground_truth.is_(True))) or 0
    pending=db.scalar(select(func.count(Sanction.id)).where(Sanction.manual_validation=="PENDIENTE")) or 0
    cats=db.execute(select(Sanction.category,func.count(Sanction.id)).group_by(Sanction.category).order_by(func.count(Sanction.id).desc())).all()
    _audit(db,user,"EXPORT_SUMMARY_PDF",f"providers={providers}; sanctions={sanctions}")
    buf=BytesIO(); doc=SimpleDocTemplate(buf,pagesize=A4,rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42); styles=getSampleStyleSheet()
    story=[Paragraph("PROVEEDOR RISK AI — Reporte histórico",styles["Title"]),Spacer(1,12),Paragraph(f"Generado: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",styles["Normal"])]
    data=[["Indicador","Total"],["Proveedores",providers],["Registros de sanción",sanctions],["Etiquetas validadas como verdad terreno",validated],["Pendientes de validación manual",pending]]
    t=Table(data,colWidths=[340,120]); t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#243B53")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),("PADDING",(0,0),(-1,-1),7)])); story.extend([Spacer(1,12),t,Spacer(1,18),Paragraph("Distribución por categoría",styles["Heading2"])])
    ct=Table([["Categoría","Registros"]]+[[c or "SIN_CATEGORIA",n] for c,n in cats],colWidths=[390,70],repeatRows=1); ct.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#243B53")),("TEXTCOLOR",(0,0),(-1,0),colors.white),("GRID",(0,0),(-1,-1),.4,colors.grey),("PADDING",(0,0),(-1,-1),6)])); story.append(ct)
    story.extend([Spacer(1,18),Paragraph("Advertencia metodológica",styles["Heading2"]),Paragraph("La fuente disponible contiene proveedores sancionados; no incluye un grupo de proveedores no sancionados. Este reporte describe antecedentes históricos y etiquetas del conjunto de datos. No representa una probabilidad de incumplimiento futuro ni una predicción validada. Las propuestas automáticas no equivalen a verdad terreno; solo las validaciones humanas explícitas deben tratarse como tales.",styles["BodyText"])])
    doc.build(story); buf.seek(0)
    return StreamingResponse(buf,media_type="application/pdf",headers={"Content-Disposition":'attachment; filename="resumen_proveedor_risk_ai.pdf"'})
