"""HTTP endpoint for the job feed. Run from the repo root: uvicorn jobfeed.api:app --reload"""

from pathlib import Path
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from jobfeed.feed import load, search

JOBS = load("data/jobs.json")
app = FastAPI(title="Job Feed")

class Job(BaseModel):
    id: str
    title: str
    company: str
    city: str
    experience: str
    posted_on: str
    url: str

@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)

@app.post("/jobs", status_code=201)
def add_job(job: Job):
    if any(j["id"] == job.id for j in JOBS):
        raise HTTPException(409, f"Job {job.id} already exists")
    JOBS.append(job.model_dump())
    return job

@app.put("/jobs/{job_id}")
def update_job(job_id: str, job: Job):
    for i, j in enumerate(JOBS):
        if j["id"] == job_id:
            JOBS[i] = job.model_dump() | {"id": job_id}
            return JOBS[i]
    raise HTTPException(404, f"Job {job_id} not found")
