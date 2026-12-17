from datetime import timedelta
import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.api.dependencies import get_db
from app.core.security import create_access_token,decode_access_token,hash_password,verify_password
from app.database.base import Base
from app.main import app
from app.models.entities import User
def test_password_and_token():
    hashed=hash_password("ClaveSegura12345!")
    assert verify_password("ClaveSegura12345!",hashed)
    assert not verify_password("incorrecta",hashed)
    assert decode_access_token(create_access_token("7","admin"))["sub"]=="7"
def test_expired_token_rejected():
    with pytest.raises(jwt.ExpiredSignatureError):decode_access_token(create_access_token("7","admin",timedelta(seconds=-1)))
def test_login_and_protected_me():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    factory=sessionmaker(bind=engine,autoflush=False,expire_on_commit=False);Base.metadata.create_all(engine)
    def override():
        with factory() as db:yield db
    app.dependency_overrides[get_db]=override
    with factory() as db:db.add(User(id=1,email="admin@example.com",password_hash=hash_password("ClaveAdminSegura123!"),role="admin",active=True));db.commit()
    try:
        with TestClient(app) as client:
            login=client.post("/api/v1/auth/login",json={"email":"ADMIN@example.com","password":"ClaveAdminSegura123!"})
            assert login.status_code==200
            token=login.json()["access_token"]
            assert client.get("/api/v1/auth/me",headers={"Authorization":f"Bearer {token}"}).json()["role"]=="admin"
            assert client.get("/api/v1/providers").status_code==401
    finally:
        app.dependency_overrides.clear();Base.metadata.drop_all(engine);engine.dispose()
