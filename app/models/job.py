from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255))
    description = Column(Text)
    url = Column(String(500), nullable=False)
    visa_sponsor = Column(Boolean, default=False)
    is_remote = Column(Boolean, default=False)
    region_support = Column(String(255))  # EMEA, Worldwide, Africa/Nigeria, etc.
    scraped_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50), default="new")  # new, sent, archived
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Job(id={self.id}, title='{self.title}', company='{self.company}')>"
