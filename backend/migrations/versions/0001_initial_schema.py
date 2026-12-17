"""Esquema inicial PROVEEDOR RISK AI."""
from alembic import op
import sqlalchemy as sa
revision="0001_initial_schema";down_revision=None;branch_labels=None;depends_on=None
def upgrade():
    op.create_table("providers",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("ruc",sa.String(11),nullable=False),sa.Column("name",sa.String(300)),sa.UniqueConstraint("ruc",name="uq_providers_ruc"))
    op.create_index("ix_providers_ruc","providers",["ruc"],unique=True);op.create_index("ix_providers_ruc_name","providers",["ruc","name"])
    op.create_table("sanctions",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("ruc",sa.String(11),nullable=False),sa.Column("resolution",sa.String(150)),sa.Column("infraction",sa.Text(),nullable=False),sa.Column("category",sa.String(120)),sa.Column("label_status",sa.String(30),nullable=False,server_default="PROPUESTA_AUTOMATICA"))
    op.create_index("ix_sanctions_ruc","sanctions",["ruc"]);op.create_index("ix_sanctions_ruc_resolution","sanctions",["ruc","resolution"]);op.create_index("ix_sanctions_category_status","sanctions",["category","label_status"])
    op.create_table("users",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("email",sa.String(255),nullable=False),sa.Column("password_hash",sa.String(255),nullable=False),sa.Column("role",sa.String(30),nullable=False,server_default="analyst"),sa.Column("active",sa.Boolean(),nullable=False,server_default=sa.true()),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()),sa.UniqueConstraint("email",name="uq_users_email"))
    op.create_index("ix_users_email","users",["email"],unique=True)
    op.create_table("audit_logs",sa.Column("id",sa.Integer(),primary_key=True),sa.Column("actor",sa.String(255)),sa.Column("action",sa.String(100),nullable=False),sa.Column("detail",sa.Text()),sa.Column("created_at",sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()))
def downgrade():
    op.drop_table("audit_logs");op.drop_index("ix_users_email",table_name="users");op.drop_table("users")
    op.drop_index("ix_sanctions_category_status",table_name="sanctions");op.drop_index("ix_sanctions_ruc_resolution",table_name="sanctions");op.drop_index("ix_sanctions_ruc",table_name="sanctions");op.drop_table("sanctions")
    op.drop_index("ix_providers_ruc_name",table_name="providers");op.drop_index("ix_providers_ruc",table_name="providers");op.drop_table("providers")
