"""
MongoDB Connection Configuration
Replaces SQLAlchemy database.py
"""
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import os
from typing import Optional

# MongoDB Configuration
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "steelflow_db")

class MongoDB:
    client: Optional[AsyncIOMotorClient] = None
    sync_client: Optional[MongoClient] = None
    db_name: str = DATABASE_NAME

db = MongoDB()

async def get_database():
    """Get async MongoDB database instance"""
    if db.client is None:
        raise Exception("Database not connected. Call connect_to_mongo() first.")
    return db.client[db.db_name]

def get_sync_database():
    """Get synchronous MongoDB database instance for non-async contexts"""
    if db.sync_client is None:
        db.sync_client = MongoClient(MONGODB_URL)
    return db.sync_client[db.db_name]

async def connect_to_mongo():
    """Connect to MongoDB on application startup"""
    try:
        db.client = AsyncIOMotorClient(MONGODB_URL)
        db.sync_client = MongoClient(MONGODB_URL)
        
        # Validate connection
        await db.client.admin.command('ping')
        print(f"[OK] Connected to MongoDB at {MONGODB_URL}")
        print(f"[OK] Using database: {DATABASE_NAME}")
        
        # Create indexes for better performance
        database = db.client[db.db_name]
        
        # Users collection indexes
        await database.users.create_index("username", unique=True)
        await database.users.create_index("email", unique=True)
        
        # Projects collection indexes
        await database.projects.create_index("title")
        await database.projects.create_index("client_name")
        await database.projects.create_index("created_at")
        
        # Drawings collection indexes
        await database.drawings.create_index([("project_id", 1), ("drawing_no", 1)])
        await database.drawings.create_index("project_id")
        await database.drawings.create_index("drawing_no")
        await database.drawings.create_index("filename")
        
        print("[OK] Database indexes created successfully")
        
    except Exception as e:
        print(f"[ERROR] Could not connect to MongoDB: {e}")
        raise

async def close_mongo_connection():
    """Close MongoDB connection on application shutdown"""
    if db.client:
        db.client.close()
        print("[OK] Closed async MongoDB connection")
    if db.sync_client:
        db.sync_client.close()
        print("[OK] Closed sync MongoDB connection")
