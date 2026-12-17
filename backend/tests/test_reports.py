from datetime import date
from io import BytesIO
from fastapi.testclient import TestClient
from openpyxl import load_workbook
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.api.dependencies import get_db
from app.core.security import create_access_token
from app.database.base import Base
from app.main import app
from app.models.entities import Provider,Sanction,User
def test_reports_exports_and_viewer_restriction():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    factory=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False);Base.metadata.create_all(engine)
    def override():
        with factory() as db:yield db
    app.dependency_overrides[get_db]=override
    with factory() as db:
        db.add_all([User(id=1,email="analyst@example.com",password_hash="x",role="analyst",active=True),User(id=2,email="viewer@example.com",password_hash="x",role="viewer",active=True)])
        db.add(Provider(ruc="20123456789",name="EMPRESA DEMO",department="La Libertad"))
        db.add(Sanction(ruc="20123456789",resolution="R-2024",infraction="Texto de prueba",category="OTRAS_O_REQUIERE_REVISION",manual_validation="PENDIENTE",is_ground_truth=False,start_date=date(2024,1,2)))
        db.commit()
    try:
        with TestClient(app) as client:
            analyst={"Authorization":f"Bearer {create_access_token('1','analyst')}"}
            viewer={"Authorization":f"Bearer {create_access_token('2','viewer')}"}
            csv=client.get("/api/v1/reports/providers.csv",headers=analyst)
            assert csv.status_code==200 and "EMPRESA DEMO" in csv.text
            book=client.get("/api/v1/reports/workbook.xlsx",headers=analyst)
            assert book.status_code==200
            wb=load_workbook(BytesIO(book.content),read_only=True)
            assert wb.sheetnames==["Proveedores","Sanciones"]
            pdf=client.get("/api/v1/reports/summary.pdf",headers=analyst)
            assert pdf.status_code==200 and pdf.content.startswith(b"%PDF")
            assert client.get("/api/v1/reports/sanctions.csv",headers=viewer).status_code==403
    finally:
        app.dependency_overrides.clear();Base.metadata.drop_all(engine);engine.dispose()
