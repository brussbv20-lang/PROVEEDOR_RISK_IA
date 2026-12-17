from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.api.dependencies import get_db
from app.core.security import create_access_token
from app.database.base import Base
from app.main import app
from app.models.entities import Provider,Sanction,User
def test_dashboard_summary_uses_database_counts():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    factory=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False);Base.metadata.create_all(engine)
    def override():
        with factory() as db:yield db
    app.dependency_overrides[get_db]=override
    with factory() as db:
        db.add(User(id=1,email="dash@example.com",password_hash="x",role="viewer",active=True))
        db.add(Provider(ruc="20123456789",name="EMPRESA A",department="La Libertad"))
        db.add(Sanction(ruc="20123456789",infraction="Texto",category="FALSA",start_date=date(2024,1,1),fine_amount=100,manual_validation="PENDIENTE",is_ground_truth=False))
        db.commit()
    try:
        with TestClient(app) as client:
            headers={"Authorization":f"Bearer {create_access_token('1','viewer')}"}
            result=client.get("/api/v1/dashboard/summary",headers=headers)
            assert result.status_code==200 and result.json()["providers_total"]==1
            assert result.json()["sanctions_total"]==1 and result.json()["fine_amount_sum"]==100.0
    finally:
        app.dependency_overrides.clear();Base.metadata.drop_all(engine);engine.dispose()
