"""Entrenamiento offline: solo etiquetas humanas validadas, split agrupado por RUC."""
from pathlib import Path
import argparse,hashlib,json
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score,f1_score,classification_report,confusion_matrix
from joblib import dump
ROOT=Path(__file__).resolve().parents[3]
DEFAULT_INPUT=ROOT/"data"/"training"/"GORELL_infracciones_clasificadas_propuesta.csv"
ARTIFACTS=ROOT/"ml_artifacts"
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",default=str(DEFAULT_INPUT));ap.add_argument("--test-size",type=float,default=.20);ap.add_argument("--seed",type=int,default=42)
    args=ap.parse_args()
    if not .1<=args.test_size<=.4:raise SystemExit("test-size debe estar entre 0.10 y 0.40")
    df=pd.read_csv(args.input,dtype={"RUC":str},encoding="utf-8-sig")
    required={"INFRACCION","RUC","VALIDACION_MANUAL","CATEGORIA_VALIDADA"}
    missing=required-set(df.columns)
    if missing:raise SystemExit(f"ENTRENAMIENTO BLOQUEADO: faltan columnas para validación humana: {sorted(missing)}")
    valid=df["VALIDACION_MANUAL"].astype(str).str.strip().str.upper().isin(["VALIDADA","APROBADA"])
    valid &= df["CATEGORIA_VALIDADA"].notna() & df["CATEGORIA_VALIDADA"].astype(str).str.strip().ne("")
    data=df.loc[valid].copy()
    data=data[data["RUC"].notna() & data["INFRACCION"].notna() & data["INFRACCION"].astype(str).str.strip().ne("")]
    if len(data)<20 or data["CATEGORIA_VALIDADA"].nunique()<2:
        raise SystemExit(f"ENTRENAMIENTO BLOQUEADO: {len(data)} filas humanas válidas y {data['CATEGORIA_VALIDADA'].nunique()} clases; mínimo inicial 20 filas y 2 clases.")
    groups=data["RUC"].astype(str);split=GroupShuffleSplit(n_splits=1,test_size=args.test_size,random_state=args.seed)
    train_idx,test_idx=next(split.split(data["INFRACCION"],data["CATEGORIA_VALIDADA"],groups))
    train,test=data.iloc[train_idx],data.iloc[test_idx]
    if train["CATEGORIA_VALIDADA"].nunique()<2 or test.empty:raise SystemExit("Split agrupado inválido: el entrenamiento debe tener al menos 2 clases y test no puede estar vacío.")
    classifiers={"decision_tree":DecisionTreeClassifier(random_state=args.seed,class_weight="balanced",min_samples_leaf=2),"random_forest":RandomForestClassifier(n_estimators=400,random_state=args.seed,class_weight="balanced_subsample",n_jobs=-1,min_samples_leaf=2),"svm":LinearSVC(class_weight="balanced",random_state=args.seed)}
    metrics={"evaluation":{"method":"GroupShuffleSplit agrupado por RUC","test_size":args.test_size,"random_state":args.seed,"validated_labels_only":True,"train_rows":len(train),"test_rows":len(test),"providers":int(groups.nunique()),"ruc_overlap":len(set(train.RUC.astype(str))&set(test.RUC.astype(str)))},"models":{}}
    registry={"status":"PENDING_REVIEW","dataset":"GORELL","label_source":"CATEGORIA_VALIDADA con VALIDACION_MANUAL=VALIDADA/APROBADA","split":metrics["evaluation"],"models":{},"approval_note":"Requiere revisión humana documentada antes de habilitar inferencia."}
    for name,clf in classifiers.items():
        pipe=Pipeline([("tfidf",TfidfVectorizer(ngram_range=(1,2),min_df=1,max_features=50000,sublinear_tf=True)),("clf",clf)])
        pipe.fit(train["INFRACCION"].astype(str),train["CATEGORIA_VALIDADA"].astype(str));pred=pipe.predict(test["INFRACCION"].astype(str))
        labels=sorted(set(test["CATEGORIA_VALIDADA"].astype(str))|set(pred))
        metrics["models"][name]={"accuracy":float(accuracy_score(test["CATEGORIA_VALIDADA"],pred)),"f1_macro":float(f1_score(test["CATEGORIA_VALIDADA"],pred,average="macro",zero_division=0)),"classification_report":classification_report(test["CATEGORIA_VALIDADA"],pred,output_dict=True,zero_division=0),"confusion_matrix":confusion_matrix(test["CATEGORIA_VALIDADA"],pred,labels=labels).tolist(),"matrix_labels":labels}
        folder=ARTIFACTS/name;folder.mkdir(parents=True,exist_ok=True);artifact=folder/"model.joblib";dump(pipe,artifact)
        registry["models"][name]={"artifact":f"{name}/model.joblib","sha256":hashlib.sha256(artifact.read_bytes()).hexdigest(),"version":"1.0.0","approved_for_inference":False}
    ARTIFACTS.mkdir(parents=True,exist_ok=True)
    (ARTIFACTS/"metrics.json").write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding="utf-8")
    (ARTIFACTS/"registry.json").write_text(json.dumps(registry,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":"PENDING_REVIEW","train_rows":len(train),"test_rows":len(test),"ruc_overlap":registry["split"]["ruc_overlap"],"models":list(metrics["models"])},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
