from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class JobBase(BaseModel):
    title: str
    company: str
    location: Optional[str] = None
    description: Optional[str] = None
    url: str
    visa_sponsor: bool = False
    is_remote: bool = False
    region_support: Optional[str] = None

class JobCreate(JobBase):
    pass

class JobResponse(JobBase):
    id: int
    scraped_date: datetime
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class JobSearchRequest(BaseModel):
    keyword: Optional[str] = "data"
    location: Optional[str] = "remote"
    max_results: Optional[int] = 50

class EmailRequest(BaseModel):
    recipient_email: str
    jobs_limit: Optional[int] = 10
