from sqlalchemy import text
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from app.config.settings import get_settings

settings = get_settings()

app = FastAPI(
    title="WhatsApp CV AI System",
    description="AI-powered WhatsApp intake system for CV/resume automation and management",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
from app.routes import webhook, candidates

app.include_router(webhook.router, prefix="/api/v1/webhook", tags=["Webhook"])
app.include_router(candidates.router, prefix="/api/v1/candidates", tags=["Candidates"])

@app.on_event("startup")
async def startup_event():
    from app.core.database import init_db
    print("🚀 Starting WhatsApp CV AI System...")
    init_db()
    print("✅ Database initialized successfully!")
    print("📊 API Documentation available at: http://localhost:8000/docs")

@app.get("/")
async def root():
    return {
        "message": "WhatsApp CV AI System is running",
        "status": "healthy",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "webhook": "/api/v1/webhook",
            "candidates": "/api/v1/candidates"
        }
    }

@app.get("/health")
async def health_check():
    from app.core.database import engine
    from app.services.ai_parser import AIParser
    from app.services.twilio_service import TwilioService
    
    health_status = {
        "status": "healthy",
        "version": "1.0.0",
        "database": "unknown",
        "ai_service": "unknown",
        "twilio_service": "unknown"
    }
    
    # Check database connection
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        health_status["database"] = "connected"
    except Exception as e:
        health_status["database"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check AI service
    try:
        ai_parser = AIParser()
        if ai_parser.model:
            health_status["ai_service"] = "connected"
        else:
            health_status["ai_service"] = "no_api_key"
            health_status["status"] = "degraded"
    except Exception as e:
        health_status["ai_service"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check Twilio service
    try:
        twilio_service = TwilioService()
        health_status["twilio_service"] = "initialized"
    except Exception as e:
        health_status["twilio_service"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    return health_status

@app.get("/info")
async def system_info():
    """Get system information and configuration"""
    from app.config.settings import get_settings
    settings = get_settings()
    
    return {
        "app_name": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "debug": settings.DEBUG,
        "database_url": "***" if "password" in settings.DATABASE_URL else settings.DATABASE_URL,
        "features": {
            "whatsapp_integration": bool(settings.TWILIO_ACCOUNT_SID),
            "ai_parsing": bool(settings.GEMINI_API_KEY),
            "google_sheets": bool(settings.GOOGLE_SHEET_ID)
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )