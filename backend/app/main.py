from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.api import api_router
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

app = FastAPI(
    title="UPSC Revision Engine API", 
    version="1.0.0",
    debug=settings.APP_DEBUG
)

# Setup CORS with security best practices
allowed_origins = [settings.FRONTEND_URL]
if settings.APP_ENV == "development":
    # In development, allow localhost variations for testing
    allowed_origins.extend([
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
    ])

logger.info(f"CORS enabled for origins: {allowed_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,  # Specific origins only, not ["*"]
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # Explicit methods
    allow_headers=["Authorization", "Content-Type", "Accept"],  # Explicit headers
)

app.include_router(api_router, prefix="/api/v1")

@app.get("/")
def read_root():
    return {"message": "Welcome to UPSC Revision Engine API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}
