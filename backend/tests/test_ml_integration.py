from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.api.dependencies import get_db
from app.core.security import create_access_token
from app.database.base import Base
from app.main import app
from app.models.entities import User
def test_ml_endpoints_require_auth_and_keep_inference_blocked():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    factory=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False);Base.metadata.create_all(engine)
    def override():
        with factory() as db:yield db
    app.dependency_overrides[get_db]=override
    with factory() as db:db.add(User(id=1,email="analyst@example.com",password_hash="x",role="analyst",active=True));db.commit()
    try:
        with TestClient(app) as client:
            assert client.get("/api/v1/ml/status").status_code==401
            headers={"Authorization":f"Bearer {create_access_token('1','analyst')}"}
            status=client.get("/api/v1/ml/status",headers=headers)
            assert status.status_code==200 and status.json()["inference_ready"] is False
            response=client.post("/api/v1/ml/predict",headers=headers,json={"text":"Descripción suficientemente larga","model":"random_forest"})
            assert response.status_code==409
            assert client.post("/api/v1/ml/train",headers=headers).status_code==409
    finally:
        app.dependency_overrides.clear();Base.metadata.drop_all(engine);engine.dispose()
