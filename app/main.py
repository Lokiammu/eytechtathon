from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from pathlib import Path
from .config import settings
from .services.database import database
from .api.routes import chat, inventory, orders


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events
    """
    # Startup
    print(f"Starting {settings.APP_NAME}...")
    await database.connect_db()
    print("Application ready!")

    yield

    # Shutdown
    print("Shutting down...")
    await database.close_db()


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered E-commerce Chatbot with Location-based Inventory",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Mount static files
static_path = Path(__file__).parent.parent / "static"
app.mount("/static", StaticFiles(directory=str(static_path)), name="static")


# Include routers
app.include_router(chat.router)
app.include_router(inventory.router)
app.include_router(orders.router)


# Root endpoint - Serve chatbot UI
@app.get("/")
async def root():
    """Serve the chatbot UI"""
    return FileResponse(str(static_path / "index.html"))


# API info endpoint
@app.get("/api")
async def api_info():
    return {
        "app": settings.APP_NAME,
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "chat_ui": "/",
            "chat_api": "/chat/message",
            "inventory": "/inventory",
            "orders": "/orders",
            "docs": "/docs"
        }
    }


# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "database": "connected" if database.client else "disconnected",
        "llm_provider": settings.LLM_PROVIDER
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
