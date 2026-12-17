from fastapi.testclient import TestClient
from app.main import app
from app.core.rate_limit import check_login_limit,clear_login_limits
def test_security_headers_are_present():
    with TestClient(app) as client:r=client.get("/api/v1/health/live")
    assert r.status_code==200
    assert r.headers["x-content-type-options"]=="nosniff"
    assert r.headers["x-frame-options"]=="DENY"
    assert r.headers["referrer-policy"]=="strict-origin-when-cross-origin"
def test_liveness_endpoint():
    with TestClient(app) as client:assert client.get("/api/v1/health/live").json()["status"]=="alive"
def test_login_rate_limiter():
    clear_login_limits()
    results=[check_login_limit("unit-test-client")[0] for _ in range(6)]
    assert results==[True,True,True,True,True,False]
    clear_login_limits()
