from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, Boolean
from sqlalchemy.sql import func
from app.database import Base
class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(150), nullable=False, index=True)
    description = Column(Text, nullable=False)
    customer_email = Column(String(150), nullable=True, index=True)

    status = Column(String(30), nullable=False, default="open", index=True)
    priority = Column(String(20), nullable=False, default="medium", index=True)
    category = Column(String(50), nullable=False, default="general", index=True)

    ai_summary = Column(Text, nullable=True)

    sla_risk = Column(Boolean, nullable=False, default=False)
    sla_message = Column(String(255), nullable=True)

    assigned_team = Column(String(80), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=True)

    action = Column(String(80), nullable=False, index=True)
    message = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )