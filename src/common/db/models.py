from datetime import datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)

from src.common.enums import (
    MonitorObservationStatus,
    OutboxStatus,
    ProviderType,
)


def enum_column(enum_class: type[StrEnum]) -> SQLEnum:
    return SQLEnum(
        enum_class,
        native_enum=False,
        values_callable=lambda obj: [e.value for e in obj],
        create_constraint=True,
    )


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    max_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)

    monitors: Mapped[list["Monitor"]] = relationship(
        back_populates="user",
        cascade="save-update, merge, delete, delete-orphan",
        passive_deletes=True,
    )

    outbox_messages: Mapped[list["Outbox"]] = relationship(
        back_populates="user",
        cascade="save-update, merge, delete, delete-orphan",
        passive_deletes=True,
    )


class Monitor(Base):
    __tablename__ = "monitors"

    __table_args__ = (
        CheckConstraint(
            "interval_seconds > 0",
            name="ck_monitors_interval_positive",
        ),
        Index(
            "ix_monitors_next_check_at",
            "next_check_at",
            postgresql_where="enabled = TRUE",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)

    provider: Mapped[ProviderType] = mapped_column(
        enum_column(ProviderType),
        default=ProviderType.GENERIC_HTML,
        nullable=False,
    )

    source_url: Mapped[str] = mapped_column(Text, nullable=False)

    config: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        nullable=False,
    )

    interval_seconds: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    enabled: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
    )

    next_check_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    last_check_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    user: Mapped["User"] = relationship(
        back_populates="monitors",
    )

    observations: Mapped[list["MonitorObservation"]] = relationship(
        back_populates="monitor",
        cascade="save-update, merge, delete, delete-orphan",
        passive_deletes=True,
    )

    rules: Mapped[list["MonitorRule"]] = relationship(
        back_populates="monitor",
        cascade="save-update, merge, delete, delete-orphan",
        passive_deletes=True,
    )


class MonitorObservation(Base):
    __tablename__ = "monitor_observations"

    __table_args__ = (
        Index(
            "ix_observations_monitor_checked_at",
            "monitor_id",
            "checked_at",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    monitor_id: Mapped[int] = mapped_column(
        ForeignKey("monitors.id", ondelete="CASCADE"),
        nullable=False,
    )

    status: Mapped[MonitorObservationStatus] = mapped_column(
        enum_column(MonitorObservationStatus),
        nullable=False,
    )

    value: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    monitor: Mapped["Monitor"] = relationship(
        back_populates="observations",
    )

    outbox_messages: Mapped[list["Outbox"]] = relationship(
        back_populates="observation",
    )


class MonitorRule(Base):
    __tablename__ = "monitor_rules"

    id: Mapped[int] = mapped_column(primary_key=True)

    monitor_id: Mapped[int] = mapped_column(
        ForeignKey("monitors.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    baseline_observation_id: Mapped[int | None] = mapped_column(
        ForeignKey(
            "monitor_observations.id",
            ondelete="SET NULL",
        ),
        nullable=True,
    )

    enabled: Mapped[bool] = mapped_column(
        default=True,
        nullable=False,
    )

    condition: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
    )

    cooldown_seconds: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    last_triggered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    monitor: Mapped["Monitor"] = relationship(
        back_populates="rules",
    )


class Outbox(Base):
    __tablename__ = "outbox"

    __table_args__ = (
        Index(
            "ix_outbox_available",
            "available_at",
            postgresql_where="status = 'pending'",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )

    observation_id: Mapped[int | None] = mapped_column(
        ForeignKey("monitor_observations.id", ondelete="SET NULL"),
        nullable=True,
    )

    event_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    payload: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        nullable=False,
    )

    status: Mapped[OutboxStatus] = mapped_column(
        enum_column(OutboxStatus),
        default=OutboxStatus.PENDING,
        nullable=False,
    )

    attempts: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    available_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    last_error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    user: Mapped["User"] = relationship(
        back_populates="outbox_messages",
    )

    observation: Mapped["MonitorObservation | None"] = relationship(
        back_populates="outbox_messages",
    )
