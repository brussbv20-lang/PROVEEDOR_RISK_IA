"""Campos de proveedores/sanciones y clave idempotente de importación."""
from alembic import op
import sqlalchemy as sa
revision="0003_provider_sanction_management";down_revision="0002_auth_security";branch_labels=None;depends_on=None
def upgrade():
    for name,typ in [("department",sa.String(100)),("province",sa.String(100)),("district",sa.String(100)),("ubigeo",sa.String(6))]:
        op.add_column("providers",sa.Column(name,typ,nullable=True))
    columns=[("source_key",sa.String(64)),("source_item",sa.String(30)),("origin_type",sa.String(30)),("period",sa.String(80)),("start_date",sa.Date()),("end_date",sa.Date()),("duration",sa.Integer()),("fine_amount",sa.Numeric(14,2)),("manual_validation",sa.String(30),"PENDIENTE"),("is_ground_truth",sa.Boolean(),False)]
    for item in columns:
        name,typ=item[0],item[1];default=item[2] if len(item)==3 else None
        kwargs={"nullable":name not in ("manual_validation","is_ground_truth")}
        if default is not None:kwargs["server_default"]=sa.text("true" if default is True else "false") if isinstance(default,bool) else default
        op.add_column("sanctions",sa.Column(name,typ,**kwargs))
    op.create_index("uq_sanctions_source_key","sanctions",["source_key"],unique=True);op.create_index("ix_sanctions_source_item","sanctions",["source_item"])
def downgrade():
    op.drop_index("ix_sanctions_source_item",table_name="sanctions");op.drop_index("uq_sanctions_source_key",table_name="sanctions")
    for name in ["is_ground_truth","manual_validation","fine_amount","duration","end_date","start_date","period","origin_type","source_item","source_key"]:op.drop_column("sanctions",name)
    for name in ["ubigeo","district","province","department"]:op.drop_column("providers",name)
