from sqlalchemy import Column, String, DateTime, Text, JSON, Index, func
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()


class Meeting(Base):
    """Reconciled meeting model."""

    __tablename__ = "meetings"

    id = Column(String(50), primary_key=True)
    title = Column(String(255), nullable=False)
    scheduled_at = Column(DateTime, nullable=False)
    duration_minutes = Column(String(50), nullable=True)
    location = Column(String(255), nullable=True)
    organizer = Column(String(255), nullable=True)
    attendees = Column(JSON, nullable=True, default=[])
    description = Column(Text, nullable=True)
    internal_meeting = Column(String(50), nullable=True)
    crm_data = Column(JSON, nullable=True)
    calendar_data = Column(JSON, nullable=True)
    sources = Column(JSON, nullable=False)
    conflicts = Column(JSON, nullable=True, default=[])
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index("ix_meetings_scheduled_at", "scheduled_at"),
        Index("ix_meetings_created_at", "created_at"),
    )

    def __repr__(self):
        return f"<Meeting {self.id}: {self.title}>"
