from sqlalchemy import Column, String, Text, DateTime, Index
from sqlalchemy.sql import func

from database import Base


class IncidentDB(Base):
    __tablename__ = "incidents"

    id = Column(String(36), primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    service = Column(String(100), nullable=False, index=True)

    severity = Column(String(20), nullable=False)
    status = Column(String(20), nullable=False)

    detection_type = Column(String(30), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


class LogDB(Base):
    __tablename__ = "logs"

    id = Column(String(36), primary_key=True, index=True)
    service = Column(String(100), nullable=False, index=True)

    level = Column(String(20), nullable=False)
    message = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )


Index("idx_logs_service_created", LogDB.service, LogDB.created_at)