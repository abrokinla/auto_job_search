from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models.job import Job
from app.schemas import JobCreate, JobResponse, EmailRequest
from app.services.email import EmailService

router = APIRouter()
email_service = EmailService()

@router.post("/jobs", response_model=JobResponse)
async def create_job(job: JobCreate, db: Session = Depends(get_db)):
    """Create a new job posting"""
    # Check if job already exists (by URL)
    existing_job = db.query(Job).filter(Job.url == job.url).first()
    if existing_job:
        raise HTTPException(status_code=400, detail="Job already exists")

    db_job = Job(**job.dict())
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

@router.post("/jobs/bulk")
async def create_jobs_bulk(jobs: List[JobCreate], db: Session = Depends(get_db)):
    """Create multiple jobs at once"""
    created_count = 0
    for job_data in jobs:
        # Check if job already exists
        existing = db.query(Job).filter(Job.url == job_data.url).first()
        if not existing:
            db_job = Job(**job_data.dict())
            db.add(db_job)
            created_count += 1

    db.commit()
    return {"message": f"Created {created_count} new jobs"}

@router.get("/jobs", response_model=List[JobResponse])
async def get_jobs(
    skip: int = 0,
    limit: int = 10,
    status: str = "new",
    db: Session = Depends(get_db)
):
    """Get jobs with filtering"""
    jobs = db.query(Job).filter(Job.status == status).offset(skip).limit(limit).all()
    return jobs

@router.post("/jobs/send-email")
async def send_jobs_email(request: EmailRequest, db: Session = Depends(get_db)):
    """Send email with new jobs"""
    # Get new jobs
    jobs = db.query(Job).filter(Job.status == "new").limit(request.jobs_limit).all()

    if not jobs:
        raise HTTPException(status_code=404, detail="No new jobs found")

    # Send email
    success = email_service.send_jobs_email(request.recipient_email, jobs)

    if success:
        # Mark jobs as sent
        for job in jobs:
            job.status = "sent"
        db.commit()
        return {"message": f"Email sent with {len(jobs)} jobs"}
    else:
        raise HTTPException(status_code=500, detail="Failed to send email")

@router.put("/jobs/{job_id}/status")
async def update_job_status(job_id: int, status: str, db: Session = Depends(get_db)):
    """Update job status"""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    job.status = status
    db.commit()
    return {"message": "Job status updated"}

@router.delete("/jobs/{job_id}")
async def delete_job(job_id: int, db: Session = Depends(get_db)):
    """Delete a job"""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    db.delete(job)
    db.commit()
    return {"message": "Job deleted"}
