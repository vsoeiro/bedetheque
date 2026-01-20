from enum import Enum
from datetime import datetime, timezone
from sqlalchemy import String, Integer, DateTime, Enum as SQLEnum, Text
from sqlalchemy.orm import Mapped, mapped_column
from bedetheque.db.database import Base


class JobStatus(str, Enum):
    """Enumeration of possible scraping job statuses."""

    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class EntityType(str, Enum):
    """Enumeration of entity types that can be scraped."""

    AUTEUR = "auteur"
    SERIE = "serie"
    REVUE = "revue"


class ScrapingJob(Base):
    """
    SQLAlchemy model for tracking scraping tasks.

    Attributes
    ----------
    url : str
        Primary key, URL of the entity to scrape.
    entity_type : EntityType
        Type of entity being scraped.
    status : JobStatus
        Current status of the job.
    priority : int
        Job priority (higher = more important).
    retries : int
        Number of retry attempts.
    last_error : str, optional
        Error message from the last failed attempt.
    created_at : datetime
        When the job was created.
    updated_at : datetime
        When the job was last updated.
    processed_at : datetime, optional
        When the job was completed.
    """
    __tablename__ = "scraping_jobs"

    url: Mapped[str] = mapped_column(String, primary_key=True)
    entity_type: Mapped[EntityType] = mapped_column(SQLEnum(EntityType), nullable=False)
    status: Mapped[JobStatus] = mapped_column(SQLEnum(JobStatus), default=JobStatus.PENDING)
    priority: Mapped[int] = mapped_column(Integer, default=0)
    
    retries: Mapped[int] = mapped_column(Integer, default=0)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:
        return f"<ScrapingJob(url={self.url}, status={self.status})>"
