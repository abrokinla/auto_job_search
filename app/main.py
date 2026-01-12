from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import jobs

app = FastAPI(
    title="Job Search API",
    description="API for automated job search and email notifications",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(jobs.router, prefix="/api/v1", tags=["jobs"])

@app.get("/")
async def root():
    return {"message": "Job Search API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
