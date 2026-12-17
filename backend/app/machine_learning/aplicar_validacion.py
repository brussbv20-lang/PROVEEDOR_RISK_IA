"""Aplica decisiones humanas explícitas a las filas del conjunto de infracciones."""
from pathlib import Path
import argparse,re,unicodedata
import pandas as pd
def norm(value):
    s="" if pd.isna(value) else str(value);s=unicodedata.normalize("NFKD",s)
    s="".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+"," ",s).strip().lower()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--plantilla",required=True);p.add_argument("--base",required=True);p.add_argument("--salida",required=True)
    a=p.parse_args();base=pd.read_csv(a.base,dtype={"RUC":str},encoding="utf-8-sig");rev=pd.read_csv(a.plantilla,encoding="utf-8-sig")
    rev["ESTADO_REVISION"]=rev["ESTADO_REVISION"].fillna("").str.upper().str.strip()
    rev["CATEGORIA_VALIDADA"]=rev["CATEGORIA_VALIDADA"].fillna("").str.strip();rev["KEY"]=rev["TEXTO_NORMALIZADO"].map(norm)
    valid=rev[(rev["ESTADO_REVISION"]=="VALIDADA")&rev["CATEGORIA_VALIDADA"].ne("")]
    if valid["KEY"].duplicated().any():raise SystemExit("Hay descripciones duplicadas en la plantilla; corregir antes de aplicar.")
    lookup=dict(zip(valid["KEY"],valid["CATEGORIA_VALIDADA"]));base["KEY"]=base["INFRACCION"].map(norm)
    base["CATEGORIA_VALIDADA"]=base["KEY"].map(lookup)
    base["VALIDACION_MANUAL"]=base["CATEGORIA_VALIDADA"].notna().map({True:"VALIDADA",False:"PENDIENTE"})
    base=base.drop(columns=["KEY"]);Path(a.salida).parent.mkdir(parents=True,exist_ok=True)
    base.to_csv(a.salida,index=False,encoding="utf-8-sig")
    print(f"Filas validadas: {base.VALIDACION_MANUAL.eq('VALIDADA').sum()} / {len(base)}")
    print(f"Descripciones validadas: {len(valid)} / {len(rev)}")
if __name__=="__main__":main()
