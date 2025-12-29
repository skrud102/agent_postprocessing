"""SQLAlchemy 모델 정의"""
from datetime import datetime
from typing import Optional
from uuid import uuid4, UUID

from sqlalchemy import (
    Column, String, Text, Integer, Float, DateTime, 
    ForeignKey, JSON, Index, CheckConstraint
)
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    """Base class for all models"""
    pass


class SupportLog(Base):
    """상담 로그 테이블"""
    __tablename__ = "support_logs"
    
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    source: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20),
        default="NEW",
        nullable=False,
        index=True
    )
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    processing_started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    processed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
    
    # Relationship
    analysis: Mapped[Optional["SupportLogAnalysis"]] = relationship(
        "SupportLogAnalysis",
        back_populates="log",
        uselist=False
    )
    
    __table_args__ = (
        Index("idx_support_logs_status_created", "status", "created_at"),
        CheckConstraint(
            "status IN ('NEW', 'PROCESSING', 'DONE', 'FAILED')",
            name="check_support_logs_status"
        ),
    )
    
    def __repr__(self) -> str:
        return f"<SupportLog(id={self.id}, status={self.status})>"


class SupportLogAnalysis(Base):
    """상담 로그 분석 결과 테이블"""
    __tablename__ = "support_log_analysis"
    
    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    log_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("support_logs.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True
    )
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    severity: Mapped[str] = mapped_column(String(50), nullable=False)
    severity_reason: Mapped[str] = mapped_column(Text, nullable=False)
    product_matches: Mapped[dict] = mapped_column(JSONB, nullable=True)
    rag_snippets: Mapped[dict] = mapped_column(JSONB, nullable=True)
    draft_reply_customer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    next_actions: Mapped[dict] = mapped_column(JSONB, nullable=True)
    routing_recommendation: Mapped[dict] = mapped_column(JSONB, nullable=True)
    red_flags: Mapped[dict] = mapped_column(JSONB, nullable=True)
    clarifying_questions: Mapped[dict] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    # Relationship
    log: Mapped["SupportLog"] = relationship(
        "SupportLog",
        back_populates="analysis"
    )
    
    def __repr__(self) -> str:
        return f"<SupportLogAnalysis(id={self.id}, log_id={self.log_id})>"

