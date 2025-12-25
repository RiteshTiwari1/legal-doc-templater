"""
FastAPI main application.
Created by UOIONHHC
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.routes import upload, templates, drafts, history

# Initialize FastAPI app
app = FastAPI(
    title="Legal Document Templater API",
    description="API for legal document templating and drafting",
    version="1.0.0"
)

# Configure CORS
# Clean up CORS origins (remove empty strings and strip whitespace)
cors_origins = [origin.strip() for origin in settings.CORS_ORIGINS if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    """Initialize database tables on startup."""
    init_db()

# Include routers
app.include_router(upload.router, prefix="/api")
app.include_router(templates.router, prefix="/api")
app.include_router(drafts.router, prefix="/api")
app.include_router(history.router, prefix="/api")

# Health check
@app.get("/")
def root():
    """Health check endpoint."""
    return {"message": "Legal Document Templater API", "status": "running"}

@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.APP_PORT)

