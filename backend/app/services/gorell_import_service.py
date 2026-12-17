from __future__ import annotations
import hashlib,re
from datetime import datetime
from decimal import Decimal,InvalidOperation
from pathlib import Path
import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.entities import AuditLog,Provider,Sanction
from app.core.config import DATA_DIR
DETAIL=DATA_DIR/"processed"/"GORELL_infracciones_detalle.csv"
MAIN=DATA_DIR/"processed"/"GORELL_registros_principales_limpios.csv"
CLASSIFIED=DATA_DIR/"training"/"GORELL_infracciones_clasificadas_propuesta.csv"
def _read(path:Path)->pd.DataFrame:
    if not path.exists(): raise FileNotFoundError(f"No se encontró el archivo requerido: {path.name}")
    return pd.read_csv(path,dtype=str,encoding="utf-8-sig",keep_default_na=False)
def _clean(v):
    if v is None:return None
    s=str(v).strip()
    return s if s and s.lower() not in {"nan","none","null"} else None
def _date(v):
    s=_clean(v)
    if not s:return None
    for fmt in ("%Y-%m-%d","%Y%m%d","%d/%m/%Y"):
        try:return datetime.strptime(s[:10],fmt).date()
        except ValueError:pass
    return None
def _int(v):
    try:
        s=_clean(v);return int(float(s)) if s else None
    except (ValueError,TypeError):return None
def _money(v):
    try:
        s=_clean(v)
        if not s:return None
        return Decimal(s.replace(",","")).quantize(Decimal("0.01"))
    except (InvalidOperation,ValueError):return None
def _key(item,ruc,resolution,infraction):
    return hashlib.sha256("|".join([item or "",ruc or "",resolution or "",infraction or ""]).encode()).hexdigest()
def import_gorell(db:Session,actor:str)->dict:
    details,mains,labels=_read(DETAIL),_read(MAIN),_read(CLASSIFIED)
    main_map={}
    for row in mains.to_dict("records"):
        main_map.setdefault((_clean(row.get("ITEM")),_clean(row.get("RUC")),_clean(row.get("RESOLUCION"))),row)
    label_map={}
    for row in labels.to_dict("records"):
        label_map[(_clean(row.get("ITEM")),_clean(row.get("RUC")),_clean(row.get("RESOLUCION")),_clean(row.get("INFRACCION")))]=row
    pi=pu=si=su=skipped=0; seen=set()
    pc={p.ruc:p for p in db.scalars(select(Provider)).all()}
    sc={s.source_key:s for s in db.scalars(select(Sanction).where(Sanction.source_key.is_not(None))).all()}
    newp=set(); updatedp=set(); news=set(); updateds=set()
    for row in details.to_dict("records"):
        ruc=re.sub(r"\D","",_clean(row.get("RUC")) or ""); infraction=_clean(row.get("INFRACCION"))
        if len(ruc)!=11 or not infraction: skipped+=1;continue
        item,resolution=_clean(row.get("ITEM")),_clean(row.get("RESOLUCION"))
        main=main_map.get((item,ruc,resolution),{}); provider=pc.get(ruc)
        if provider is None:
            provider=Provider(ruc=ruc);db.add(provider);pc[ruc]=provider
            if ruc not in newp:pi+=1;newp.add(ruc)
        elif ruc not in updatedp and ruc not in newp:pu+=1;updatedp.add(ruc)
        provider.name=_clean(main.get("RAZON SOCIAL")) or provider.name
        provider.department=_clean(main.get("DEPARTAMENTO")) or provider.department
        provider.province=_clean(main.get("PROVINCIA")) or provider.province
        provider.district=_clean(main.get("DISTRITO")) or provider.district
        provider.ubigeo=_clean(main.get("UBIGEO")) or provider.ubigeo;seen.add(ruc)
        label=label_map.get((item,ruc,resolution,infraction),{});key=_key(item,ruc,resolution,infraction);sanction=sc.get(key)
        if sanction is None:
            sanction=Sanction(ruc=ruc,infraction=infraction,source_key=key);db.add(sanction);sc[key]=sanction
            if key not in news:si+=1;news.add(key)
        elif key not in updateds:su+=1;updateds.add(key)
        validation=(_clean(label.get("VALIDACION_MANUAL")) or "PENDIENTE").upper()
        validated_category=_clean(label.get("CATEGORIA_VALIDADA"))
        manually=validation in {"VALIDADA","APROBADA"} and bool(validated_category)
        sanction.ruc=ruc;sanction.resolution=resolution;sanction.infraction=infraction
        sanction.category=validated_category if manually else _clean(label.get("CATEGORIA_PROPUESTA"))
        sanction.label_status="VALIDADA_MANUAL" if manually else "PROPUESTA_AUTOMATICA"
        sanction.manual_validation=validation
        gt=(_clean(label.get("ES_VERDAD_TERRENO")) or "").lower()
        sanction.is_ground_truth=manually and gt in {"true","1","si","sí"}
        sanction.source_item=item;sanction.origin_type=_clean(row.get("TIPO_FILA_ORIGEN"))
        sanction.period=_clean(main.get("PERIODO"))
        sanction.start_date=_date(main.get("FEC_INI_FECHA") or main.get("FEC_INI"))
        sanction.end_date=_date(main.get("FEC_FIN_FECHA") or main.get("FEC_FIN"))
        sanction.duration=_int(main.get("DURACION_NUM") or main.get("DURACION"))
        sanction.fine_amount=_money(main.get("MONTO_MULTA_NUM") or main.get("MONTO_MULTA"))
    db.add(AuditLog(actor=actor,action="GORELL_IMPORT",detail=f"Registros detalle={len(details)}; proveedores nuevos={pi}; sanciones nuevas={si}; omitidos={skipped}"));db.commit()
    return {"source":"GORELL_infracciones_detalle.csv","providers_seen":len(seen),"sanctions_seen":len(details),"providers_inserted":pi,"providers_updated":pu,"sanctions_inserted":si,"sanctions_updated":su,"skipped_invalid":skipped,"message":"Importación completada. Las categorías siguen siendo propuestas automáticas, no etiquetas validadas."}
