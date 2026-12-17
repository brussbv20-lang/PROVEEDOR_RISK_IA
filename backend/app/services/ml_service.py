"""Servicios seguros de consulta e inferencia de modelos ML aprobados."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
from typing import Any
import joblib
from app.core.config import PROJECT_ROOT
ARTIFACT_ROOT=(PROJECT_ROOT/"ml_artifacts").resolve()
REGISTRY_PATH=ARTIFACT_ROOT/"registry.json"
METRICS_PATH=ARTIFACT_ROOT/"metrics.json"
ALGORITHMS={"decision_tree":"Decision Tree","random_forest":"Random Forest","svm":"SVM"}
def _read_json(path:Path)->dict[str,Any]|None:
    try:
        value=json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value,dict) else None
    except (OSError,json.JSONDecodeError): return None
def registry(): return _read_json(REGISTRY_PATH)
def model_status()->dict[str,Any]:
    reg=registry(); entries=[]
    if reg and isinstance(reg.get("models"),dict):
        for key,label in ALGORITHMS.items():
            item=reg["models"].get(key,{})
            entries.append({"id":key,"name":label,"available":bool(item.get("artifact")),"approved_for_inference":bool(item.get("approved_for_inference"))})
    else: entries=[{"id":k,"name":v,"available":False,"approved_for_inference":False} for k,v in ALGORITHMS.items()]
    approved=any(x["approved_for_inference"] for x in entries)
    return {"training_ready":False,"inference_ready":approved,"registry_present":reg is not None,"algorithms":entries,"methodological_notice":"El dataset contiene proveedores sancionados; no permite estimar la probabilidad de que un proveedor no sancionado incumpla en el futuro.","reason":None if approved else "No hay modelos con manifiesto de validación y aprobación de inferencia. Las etiquetas automáticas no son verdad terreno."}
def _approved_entry(model_id:str):
    if model_id not in ALGORITHMS: raise ValueError("Modelo no reconocido. Use decision_tree, random_forest o svm.")
    reg=registry()
    if not reg or reg.get("status")!="VALIDATED" or not isinstance(reg.get("models"),dict): raise PermissionError("Inferencia bloqueada: falta un registro de modelos con estado VALIDATED.")
    item=reg["models"].get(model_id)
    if not isinstance(item,dict) or item.get("approved_for_inference") is not True: raise PermissionError("Inferencia bloqueada: el modelo no está aprobado para uso.")
    rel=item.get("artifact"); digest=item.get("sha256")
    if not isinstance(rel,str) or not isinstance(digest,str) or len(digest)!=64: raise PermissionError("Manifiesto incompleto: falta la ruta o huella SHA-256 del artefacto.")
    path=(ARTIFACT_ROOT/rel).resolve()
    if ARTIFACT_ROOT not in path.parents or not path.is_file(): raise PermissionError("Artefacto ausente o fuera del directorio permitido.")
    if hashlib.sha256(path.read_bytes()).hexdigest().lower()!=digest.lower(): raise PermissionError("La huella SHA-256 del artefacto no coincide; inferencia bloqueada.")
    return item,path
def model_metrics()->dict[str,Any]:
    reg=registry(); metrics=_read_json(METRICS_PATH)
    if not reg or reg.get("status")!="VALIDATED" or not metrics: return {"available":False,"reason":"No hay evaluación validada publicada.","models":{}}
    return {"available":True,"evaluation":metrics.get("evaluation",{}),"models":metrics.get("models",{}),"warning":"Métricas de evaluación retrospectiva; no equivalen a probabilidad individual de incumplimiento futuro."}
def predict(model_id:str,text:str)->dict[str,Any]:
    item,path=_approved_entry(model_id); model=joblib.load(path)
    if not hasattr(model,"predict"): raise PermissionError("El artefacto no implementa una interfaz predict compatible.")
    prediction=str(model.predict([text])[0]); confidence=None
    if hasattr(model,"predict_proba"):
        try: confidence=float(max(model.predict_proba([text])[0]))
        except Exception: confidence=None
    return {"model":model_id,"model_version":item.get("version","sin-version"),"predicted_category":prediction,"confidence":confidence,"confidence_note":"La confianza del clasificador no es una probabilidad de incumplimiento futuro." if confidence is not None else None,"disclaimer":"Clasificación de texto basada en antecedentes sancionatorios y etiquetas humanas validadas; requiere revisión profesional."}
