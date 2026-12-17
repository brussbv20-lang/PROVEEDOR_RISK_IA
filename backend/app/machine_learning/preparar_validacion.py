"""Genera una plantilla de revisión humana desde un CSV de propuestas.
No convierte las etiquetas automáticas en verdad terreno.
"""
from pathlib import Path
import argparse,re,unicodedata
import pandas as pd
def normalizar(value):
    s="" if pd.isna(value) else str(value)
    s=unicodedata.normalize("NFKD",s)
    s="".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"\s+"," ",s).strip().lower()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True,help="CSV de infracciones con propuestas automáticas")
    p.add_argument("--output-dir",default="data/training")
    a=p.parse_args();out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
    df=pd.read_csv(a.input,dtype={"RUC":str},encoding="utf-8-sig")
    required={"RUC","INFRACCION","CATEGORIA_PROPUESTA","CONFIANZA_REGLA","REGLA_APLICADA"}
    missing=required-set(df.columns)
    if missing:raise SystemExit(f"Faltan columnas: {sorted(missing)}")
    df["TEXTO_NORMALIZADO"]=df["INFRACCION"].map(normalizar)
    g=(df.groupby("TEXTO_NORMALIZADO",dropna=False).agg(INFRACCION_EJEMPLO=("INFRACCION","first"),FRECUENCIA=("RUC","size"),CATEGORIA_PROPUESTA=("CATEGORIA_PROPUESTA","first"),CONFIANZA_REGLA=("CONFIANZA_REGLA","first"),REGLA_APLICADA=("REGLA_APLICADA","first")).reset_index())
    g["CATEGORIA_VALIDADA"]="";g["ESTADO_REVISION"]="PENDIENTE";g["OBSERVACION_REVISION"]="";g["REVISOR"]=""
    g["PRIORIDAD"]="NORMAL"
    g.loc[(g["CONFIANZA_REGLA"].isin(["BAJA","MEDIA"]))|g["CATEGORIA_PROPUESTA"].isin(["DOCUMENTACION_FALSA_O_INEXACTA_MIXTA","INCUMPLIMIENTO_OBLIGACIONES_CONTRACTUALES","OTRAS_O_REQUIERE_REVISION"]),"PRIORIDAD"]="ALTA"
    g.sort_values(["PRIORIDAD","FRECUENCIA"],ascending=[True,False]).to_csv(out/"PLANTILLA_VALIDACION.csv",index=False,encoding="utf-8-sig")
    df.to_csv(out/"BASE_PROPUESTAS_SIN_VALIDAR.csv",index=False,encoding="utf-8-sig")
    print(f"Descripciones únicas: {len(g)}; filas: {len(df)}")
if __name__=="__main__":main()
