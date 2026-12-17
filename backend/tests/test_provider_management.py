from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.api.dependencies import get_db
from app.core.security import create_access_token
from app.database.base import Base
from app.main import app
from app.models.entities import Provider,Sanction,User
def test_provider_search_detail_and_sanctions_filter():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    factory=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False);Base.metadata.create_all(engine)
    def override():
        with factory() as db:yield db
    app.dependency_overrides[get_db]=override
    with factory() as db:
        db.add(User(id=1,email="reader@example.com",password_hash="x",role="viewer",active=True))
        db.add(Provider(ruc="20123456789",name="PROVEEDOR DE PRUEBA",department="La Libertad"))
        db.add(Sanction(ruc="20123456789",resolution="R-2024",infraction="Texto de prueba",category="OTRAS_O_REQUIERE_REVISION",manual_validation="PENDIENTE",is_ground_truth=False))
        db.commit()
    try:
        headers={"Authorization":f"Bearer {create_access_token('1','viewer')}"}
        with TestClient(app) as client:
            rows=client.get("/api/v1/providers?q=PROVEEDOR",headers=headers)
            assert rows.status_code==200 and rows.json()["total"]==1
            detail=client.get("/api/v1/providers/20123456789",headers=headers)
            assert detail.status_code==200 and detail.json()["sanctions_count"]==1
            assert client.get("/api/v1/providers/123",headers=headers).status_code==422
            sanctions=client.get("/api/v1/sanctions?manual_validation=PENDIENTE",headers=headers)
            assert sanctions.status_code==200 and sanctions.json()["total"]==1
    finally:
        app.dependency_overrides.clear();Base.metadata.drop_all(engine);engine.dispose()
