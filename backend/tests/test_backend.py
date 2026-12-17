from app.core.security import hash_password,verify_password
def test_password_hash_roundtrip():
    encoded=hash_password("UnaClaveSegura123!")
    assert encoded!="UnaClaveSegura123!"
    assert verify_password("UnaClaveSegura123!",encoded)
    assert not verify_password("otra",encoded)
