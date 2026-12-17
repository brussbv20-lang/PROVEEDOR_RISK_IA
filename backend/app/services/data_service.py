"""Lectura local opcional de datos GORELL; archivos no incluidos en el repositorio público."""
from pathlib import Path
import pandas as pd
from app.core.config import DATA_DIR
DETAIL=DATA_DIR/"processed"/"GORELL_infracciones_detalle.csv"
MAIN=DATA_DIR/"processed"/"GORELL_registros_principales_limpios.csv"
def read_csv_safe(path:Path):
    if not path.exists():return pd.DataFrame()
    try:return pd.read_csv(path,dtype={"RUC":str},encoding="utf-8-sig")
    except UnicodeDecodeError:return pd.read_csv(path,dtype={"RUC":str},encoding="cp1252")
def provider_search(ruc:str|None=None,q:str|None=None,limit:int=50):
    df=read_csv_safe(DETAIL)
    if df.empty:return []
    if ruc:df=df[df["RUC"].astype(str).str.strip()==ruc.strip()]
    if q:df=df[df.astype(str).apply(lambda c:c.str.contains(q,case=False,na=False)).any(axis=1)]
    if "INFRACCION" not in df:return []
    return [{"ruc":str(key),"name":None,"sanctions_count":int(len(g)),"infractions":g["INFRACCION"].dropna().astype(str).head(5).tolist()} for key,g in df.groupby("RUC",dropna=True)][:limit]
def dataset_summary():
    details=read_csv_safe(DETAIL);main=read_csv_safe(MAIN)
    return {"registros_principales":len(main),"detalles_infraccion":len(details),"proveedores_unicos":int(details["RUC"].nunique()) if "RUC" in details else 0,"etiquetas_humanas_validadas":False,"advertencia":"La fuente contiene proveedores sancionados; no permite estimar riesgo frente a proveedores no sancionados."}
