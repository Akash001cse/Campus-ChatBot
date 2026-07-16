from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.db.connection import connect_to_mongo, close_mongo_connection
from app.db.init_db import initialize_database, seed_sample_data
from app.api import auth, admin, student


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    print("\n" + "="*60)
    print("🚀 Starting Adhi College Smart Chatbot System")
    print("="*60)
    
    connect_to_mongo()
    initialize_database()
    
    # Seed sample data if database is empty
    try:
        seed_sample_data()
    except Exception as e:
        print(f"⚠ Seeding skipped: {e}")
    
    print("✓ Application started successfully!")
    print("="*60 + "\n")
    
    yield
    
    # Shutdown
    print("\n🛑 Shutting down application...")
    close_mongo_connection()


# Create FastAPI app
app = FastAPI(
    title="Adhi College Smart Chatbot System",
    description="Production-grade college academic chatbot with role-based access",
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
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates
templates = Jinja2Templates(directory="templates")

# Include routers
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(student.router)


# Frontend routes
@app.get("/")
async def home(request: Request):
    """Home page"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/admin/login")
async def admin_login_page(request: Request):
    """Admin login page"""
    return templates.TemplateResponse("admin_login.html", {"request": request})


@app.get("/student/login")
async def student_login_page(request: Request):
    """Student login page"""
    return templates.TemplateResponse("student_login.html", {"request": request})


@app.get("/admin/dashboard")
async def admin_dashboard(request: Request):
    """Admin dashboard"""
    return templates.TemplateResponse("admin_dashboard.html", {"request": request})


@app.get("/student/dashboard")
async def student_dashboard(request: Request):
    """Student dashboard"""
    return templates.TemplateResponse("student_dashboard.html", {"request": request})


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Adhi College Smart Chatbot System"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
