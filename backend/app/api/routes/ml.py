from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user,get_db,require_roles
from app.models.entities import AuditLog,User
from app.services.ml_service import model_status,model_metrics,predict
router=APIRouter(prefix="/ml",tags=["machine-learning"])
class PredictionRequest(BaseModel):
    text:str=Field(min_length=5,max_length=10000)
    model:str=Field(default="random_forest",pattern="^(decision_tree|random_forest|svm)$")
@router.get("/status")
def get_model_status(_user:User=Depends(get_current_user)): return model_status()
@router.get("/metrics")
def get_model_metrics(_user:User=Depends(get_current_user)): return model_metrics()
@router.post("/predict")
def predict_category(payload:PredictionRequest,user:User=Depends(require_roles("admin","analyst")),db:Session=Depends(get_db)):
    try: result=predict(payload.model,payload.text)
    except PermissionError as exc: raise HTTPException(status_code=409,detail=str(exc))
    except ValueError as exc: raise HTTPException(status_code=422,detail=str(exc))
    db.add(AuditLog(actor=user.email,action="ML_PREDICTION",detail=f"model={payload.model}; category={result['predicted_category']}")); db.commit(); return result
@router.post("/train")
def train_models(_user:User=Depends(require_roles("admin","analyst"))):
    raise HTTPException(status_code=409,detail="El entrenamiento se ejecuta fuera de la API mediante el pipeline auditado. Primero se requieren etiquetas humanas validadas, separación agrupada por RUC y revisión de métricas; no se entrena desde una petición HTTP.")
