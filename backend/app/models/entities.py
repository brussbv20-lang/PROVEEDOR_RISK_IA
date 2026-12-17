from datetime import date, datetime, timezone
from sqlalchemy import Boolean, Date, DateTime, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database.base import Base

class Provider(Base):
    __tablename__ = "providers"
    __table_args__ = (Index("ix_providers_ruc_name", "ruc", "name"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ruc: Mapped[str] = mapped_column(String(11), unique=True, index=True, nullable=False)
    name: Mapped[str | None] = mapped_column(String(300), nullable=True)
    department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    province: Mapped[str | None] = mapped_column(String(100), nullable=True)
    district: Mapped[str | None] = mapped_column(String(100), nullable=True)
    ubigeo: Mapped[str | None] = mapped_column(String(6), nullable=True)

class Sanction(Base):
    __tablename__ = "sanctions"
    __table_args__ = (Index("ix_sanctions_ruc_resolution", "ruc", "resolution"), Index("ix_sanctions_category_status", "category", "label_status"))
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ruc: Mapped[str] = mapped_column(String(11), index=True, nullable=False)
    resolution: Mapped[str | None] = mapped_column(String(150), nullable=True)
    infraction: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str | None] = mapped_column(String(120), nullable=True)
    label_status: Mapped[str] = mapped_column(String(30), nullable=False, default="PROPUESTA_AUTOMATICA")
    source_key: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    source_item: Mapped[str | None] = mapped_column(String(30), nullable=True)
    origin_type: Mapped[str | None] = mapped_column(String(30), nullable=True)
    period: Mapped[str | None] = mapped_column(String(80), nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    duration: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fine_amount: Mapped[float | None] = mapped_column(Numeric(14, 2), nullable=True)
    manual_validation: Mapped[str] = mapped_column(String(30), nullable=False, default="PENDIENTE")
    is_ground_truth: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(30), nullable=False, default="analyst")
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor: Mapped[str | None] = mapped_column(String(255), nullable=True)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
