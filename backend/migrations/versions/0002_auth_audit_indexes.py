"""Índices y restricciones para autenticación y administración."""
from alembic import op
revision="0002_auth_security";down_revision="0001_initial_schema";branch_labels=None;depends_on=None
def upgrade():
    op.create_index("ix_audit_logs_actor_created","audit_logs",["actor","created_at"]);op.create_index("ix_users_active_role","users",["active","role"])
def downgrade():
    op.drop_index("ix_users_active_role",table_name="users");op.drop_index("ix_audit_logs_actor_created",table_name="audit_logs")
