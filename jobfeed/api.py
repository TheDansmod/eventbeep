"""HTTP endpoint for the job feed. Run from the repo root: uvicorn jobfeed.api:app --reload"""

from pathlib import Path
from fastapi import FastAPI
from jobfeed.feed import load, search

JOBS = load("data/jobs.json")
app = FastAPI(title="Job Feed")

@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
