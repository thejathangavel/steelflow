"""
FastAPI Main Application - MongoDB Version
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import auth, projects, notifications, admin, users
from .db.mongodb import connect_to_mongo, close_mongo_connection, get_database
from .db import crud_mongo
from .schemas import UserCreate
from .db.models_mongo import AdminCreate

app = FastAPI(title="Steel Drawing Workflow System - MongoDB Edition")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(projects.router, prefix="/projects", tags=["projects"])
app.include_router(notifications.router, prefix="/api", tags=["notifications"])
app.include_router(admin.router, prefix="/api", tags=["admin"])
app.include_router(users.router, prefix="/api", tags=["users"])

@app.on_event("startup")
async def startup_db_client():
    """Initialize MongoDB connection and create default users"""
    print("=" * 80)
    print("Starting SteelFlow Application (MongoDB)")
    print("=" * 80)
    
    # Connect to MongoDB
    await connect_to_mongo()
    mongo_db = await get_database()
    
    # Initialize default user for authentication
    try:
        existing_user = await crud_mongo.get_user_by_username(mongo_db, "admin")
        if not existing_user:
            await crud_mongo.create_user(
                mongo_db, 
                UserCreate(username="admin", password="password123", email="admin@steelflow.com")
            )
            print("[OK] Created default user: admin / password123")
        else:
            print("[OK] Default user 'admin' already exists")
    except Exception as e:
        print(f"[WARNING] Could not create default user: {e}")
    
    # Initialize default MongoDB admins for RBAC system
    default_admins = [
        {"username": "jack", "email": "jack@steelflow.com", "password": "jack123"},
        {"username": "tom", "email": "tom@steelflow.com", "password": "tom123"},
        {"username": "admin3", "email": "admin3@steelflow.com", "password": "admin123"}
    ]
    
    for admin_data in default_admins:
        try:
            existing_admin = await crud_mongo.get_admin_by_username(mongo_db, admin_data["username"])
            if not existing_admin:
                admin_create = AdminCreate(
                    username=admin_data["username"],
                    email=admin_data["email"],
                    password=admin_data["password"],
                    created_by="system"
                )
                await crud_mongo.create_admin(mongo_db, admin_create)
                print(f"[OK] Created default admin: {admin_data['username']} / {admin_data['password']}")
            else:
                print(f"[OK] Admin '{admin_data['username']}' already exists")
        except Exception as e:
            print(f"[WARNING] Could not create admin {admin_data['username']}: {e}")
    
    print("=" * 80)
    print("[OK] Application startup complete")
    print("=" * 80)

@app.on_event("shutdown")
async def shutdown_db_client():
    """Close MongoDB connection on shutdown"""
    print("Shutting down application...")
    await close_mongo_connection()
    print("[OK] Application shutdown complete")

@app.get("/")
def read_root():
    """Root endpoint"""
    return {
        "message": "Welcome to Steel Drawing Workflow System API",
        "version": "2.0.0",
        "database": "MongoDB",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        db = await get_database()
        # Ping database
        await db.command('ping')
        return {
            "status": "healthy",
            "database": "connected",
            "version": "2.0.0"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }
