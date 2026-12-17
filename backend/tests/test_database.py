from sqlalchemy import create_engine,inspect
from sqlalchemy.orm import Session
from app.database.base import Base
from app.models.entities import Provider,Sanction
def test_orm_models_create_expected_tables():
    engine=create_engine("sqlite://");Base.metadata.create_all(engine)
    assert {"providers","sanctions","users","audit_logs"}<=set(inspect(engine).get_table_names())
    with Session(engine) as db:
        db.add(Provider(ruc="20123456789",name="Proveedor de prueba"));db.add(Sanction(ruc="20123456789",infraction="Texto de prueba"));db.commit()
        assert db.query(Provider).count()==1
        assert db.query(Sanction).one().label_status=="PROPUESTA_AUTOMATICA"
    engine.dispose()
def test_database_indexes_are_declared():
    assert "ix_providers_ruc_name" in {i.name for i in Provider.__table__.indexes}
    assert "ix_sanctions_category_status" in {i.name for i in Sanction.__table__.indexes}
