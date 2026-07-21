"""
GitHub Intel AI — FastAPI application entrypoint.
Run locally: uvicorn app.main:app --reload
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from routers import auth, analyze, billing

# Create DB tables if they don't exist yet
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="GitHub Intel AI",
    description="Analyze and score GitHub profiles and repositories.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your frontend domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(analyze.router)
app.include_router(billing.router)


@app.get("/")
def root():
    return {"status": "ok", "service": "GitHub Intel AI"}


@app.get("/health")
def health():
    return {"status": "healthy"}
