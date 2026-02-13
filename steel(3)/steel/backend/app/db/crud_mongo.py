"""
MongoDB CRUD Operations
Replaces SQLAlchemy crud.py
"""
from typing import List, Optional
from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.database import Database
from datetime import datetime

from .models_mongo import (
    UserCreate, UserInDB,
    ProjectCreate, ProjectInDB,
    DrawingCreate, DrawingInDB,
    DrawingRevisionCreate, DrawingRevisionInDB,
    AdminCreate, AdminInDB,
    DrawingType
)
from ..core.security import pwd_context

# ============ USER CRUD ============
async def get_user_by_username(db: AsyncIOMotorDatabase, username: str) -> Optional[dict]:
    """Get user by username"""
    user = await db.users.find_one({"username": username})
    return user

async def get_user_by_id(db: AsyncIOMotorDatabase, user_id: str) -> Optional[dict]:
    """Get user by ID"""
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    return user

async def create_user(db: AsyncIOMotorDatabase, user: UserCreate) -> dict:
    """Create new user"""
    hashed_password = pwd_context.hash(user.password)
    user_dict = {
        "username": user.username,
        "email": user.email,
        "hashed_password": hashed_password,
        "created_at": datetime.utcnow()
    }
    result = await db.users.insert_one(user_dict)
    user_dict["_id"] = result.inserted_id
    return user_dict

# Synchronous versions for compatibility
def get_user_by_username_sync(db: Database, username: str) -> Optional[dict]:
    """Get user by username (sync)"""
    return db.users.find_one({"username": username})

def create_user_sync(db: Database, user: UserCreate) -> dict:
    """Create new user (sync)"""
    hashed_password = pwd_context.hash(user.password)
    user_dict = {
        "username": user.username,
        "email": user.email,
        "hashed_password": hashed_password,
        "created_at": datetime.utcnow()
    }
    result = db.users.insert_one(user_dict)
    user_dict["_id"] = result.inserted_id
    return user_dict

# ============ PROJECT CRUD ============
async def get_projects(db: AsyncIOMotorDatabase, skip: int = 0, limit: int = 100) -> List[dict]:
    """Get all projects with pagination"""
    cursor = db.projects.find().sort("created_at", -1).skip(skip).limit(limit)
    projects = await cursor.to_list(length=limit)
    return projects

async def get_project(db: AsyncIOMotorDatabase, project_id: str) -> Optional[dict]:
    """Get project by ID"""
    project = await db.projects.find_one({"_id": ObjectId(project_id)})
    return project

async def create_project(db: AsyncIOMotorDatabase, project: ProjectCreate, folder_path: str) -> dict:
    """Create new project"""
    project_dict = {
        "title": project.title,
        "client_name": project.client_name,
        "folder_path": folder_path,
        "created_at": datetime.utcnow()
    }
    result = await db.projects.insert_one(project_dict)
    project_dict["_id"] = result.inserted_id
    return project_dict

async def delete_project(db: AsyncIOMotorDatabase, project_id: str) -> bool:
    """Delete project and all associated drawings"""
    # Delete all drawings for this project
    await db.drawings.delete_many({"project_id": project_id})
    
    # Delete all revisions for drawings in this project
    await db.drawing_revisions.delete_many({"project_id": project_id})
    
    # Delete the project
    result = await db.projects.delete_one({"_id": ObjectId(project_id)})
    return result.deleted_count > 0

# Synchronous versions
def get_projects_sync(db: Database, skip: int = 0, limit: int = 100) -> List[dict]:
    """Get all projects (sync)"""
    cursor = db.projects.find().sort("created_at", -1).skip(skip).limit(limit)
    return list(cursor)

def get_project_sync(db: Database, project_id: str) -> Optional[dict]:
    """Get project by ID (sync)"""
    return db.projects.find_one({"_id": ObjectId(project_id)})

def create_project_sync(db: Database, project: ProjectCreate, folder_path: str) -> dict:
    """Create new project (sync)"""
    project_dict = {
        "title": project.title,
        "client_name": project.client_name,
        "folder_path": folder_path,
        "created_at": datetime.utcnow()
    }
    result = db.projects.insert_one(project_dict)
    project_dict["_id"] = result.inserted_id
    return project_dict

def delete_project_sync(db: Database, project_id: str) -> bool:
    """Delete project (sync)"""
    # Delete all drawings for this project
    db.drawings.delete_many({"project_id": project_id})
    
    # Delete all revisions
    db.drawing_revisions.delete_many({"project_id": project_id})
    
    # Delete the project
    result = db.projects.delete_one({"_id": ObjectId(project_id)})
    return result.deleted_count > 0

# ============ DRAWING CRUD ============
async def get_project_drawings(db: AsyncIOMotorDatabase, project_id: str) -> List[dict]:
    """Get all drawings for a project with their revisions"""
    cursor = db.drawings.find({"project_id": project_id}).sort("created_at", 1)
    drawings = await cursor.to_list(length=None)
    
    # Fetch revisions for each drawing
    for drawing in drawings:
        drawing_id = str(drawing["_id"])
        revisions_cursor = db.drawing_revisions.find({"drawing_id": drawing_id}).sort("created_at", 1)
        revisions = await revisions_cursor.to_list(length=None)
        drawing["revisions"] = revisions
    
    return drawings

async def get_drawing_by_id(db: AsyncIOMotorDatabase, drawing_id: str) -> Optional[dict]:
    """Get drawing by ID"""
    drawing = await db.drawings.find_one({"_id": ObjectId(drawing_id)})
    if drawing:
        # Fetch revisions
        revisions_cursor = db.drawing_revisions.find({"drawing_id": drawing_id}).sort("created_at", 1)
        drawing["revisions"] = await revisions_cursor.to_list(length=None)
    return drawing

async def get_drawing_by_filename(db: AsyncIOMotorDatabase, project_id: str, filename: str) -> Optional[dict]:
    """Get drawing by project and filename"""
    drawing = await db.drawings.find_one({"project_id": project_id, "filename": filename})
    if drawing:
        drawing_id = str(drawing["_id"])
        revisions_cursor = db.drawing_revisions.find({"drawing_id": drawing_id}).sort("created_at", 1)
        drawing["revisions"] = await revisions_cursor.to_list(length=None)
    return drawing

async def get_drawing_by_number(db: AsyncIOMotorDatabase, project_id: str, drawing_no: str) -> Optional[dict]:
    """Get drawing by project and drawing number"""
    drawing = await db.drawings.find_one({"project_id": project_id, "drawing_no": drawing_no})
    if drawing:
        drawing_id = str(drawing["_id"])
        revisions_cursor = db.drawing_revisions.find({"drawing_id": drawing_id}).sort("created_at", 1)
        drawing["revisions"] = await revisions_cursor.to_list(length=None)
    return drawing

async def create_drawing(db: AsyncIOMotorDatabase, drawing: DrawingCreate) -> dict:
    """Create new drawing"""
    drawing_dict = drawing.dict()
    drawing_dict["created_at"] = datetime.utcnow()
    result = await db.drawings.insert_one(drawing_dict)
    drawing_dict["_id"] = result.inserted_id
    drawing_dict["revisions"] = []
    return drawing_dict

async def update_drawing(db: AsyncIOMotorDatabase, drawing_id: str, update_data: dict) -> bool:
    """Update drawing"""
    result = await db.drawings.update_one(
        {"_id": ObjectId(drawing_id)},
        {"$set": update_data}
    )
    return result.modified_count > 0

# Synchronous versions
def get_project_drawings_sync(db: Database, project_id: str) -> List[dict]:
    """Get all drawings for a project (sync)"""
    cursor = db.drawings.find({"project_id": project_id}).sort("created_at", 1)
    drawings = list(cursor)
    
    # Fetch revisions for each drawing
    for drawing in drawings:
        drawing_id = str(drawing["_id"])
        revisions = list(db.drawing_revisions.find({"drawing_id": drawing_id}).sort("created_at", 1))
        drawing["revisions"] = revisions
    
    return drawings

def get_drawing_by_filename_sync(db: Database, project_id: str, filename: str) -> Optional[dict]:
    """Get drawing by filename (sync)"""
    drawing = db.drawings.find_one({"project_id": project_id, "filename": filename})
    if drawing:
        drawing_id = str(drawing["_id"])
        drawing["revisions"] = list(db.drawing_revisions.find({"drawing_id": drawing_id}).sort("created_at", 1))
    return drawing

def get_drawing_by_number_sync(db: Database, project_id: str, drawing_no: str) -> Optional[dict]:
    """Get drawing by number (sync)"""
    drawing = db.drawings.find_one({"project_id": project_id, "drawing_no": drawing_no})
    if drawing:
        drawing_id = str(drawing["_id"])
        drawing["revisions"] = list(db.drawing_revisions.find({"drawing_id": drawing_id}).sort("created_at", 1))
    return drawing

def create_drawing_sync(db: Database, drawing: DrawingCreate) -> dict:
    """Create new drawing (sync)"""
    drawing_dict = drawing.dict()
    drawing_dict["created_at"] = datetime.utcnow()
    result = db.drawings.insert_one(drawing_dict)
    drawing_dict["_id"] = result.inserted_id
    drawing_dict["revisions"] = []
    return drawing_dict

def update_drawing_sync(db: Database, drawing_id: str, update_data: dict) -> bool:
    """Update drawing (sync)"""
    result = db.drawings.update_one(
        {"_id": ObjectId(drawing_id)},
        {"$set": update_data}
    )
    return result.modified_count > 0

# ============ DRAWING REVISION CRUD ============
async def create_revision(db: AsyncIOMotorDatabase, drawing_id: str, revision: DrawingRevisionCreate, project_id: str) -> dict:
    """Create new drawing revision"""
    revision_dict = revision.dict()
    revision_dict["drawing_id"] = drawing_id
    revision_dict["project_id"] = project_id  # For easier cleanup
    revision_dict["created_at"] = datetime.utcnow()
    result = await db.drawing_revisions.insert_one(revision_dict)
    revision_dict["_id"] = result.inserted_id
    return revision_dict

async def get_revisions_by_drawing(db: AsyncIOMotorDatabase, drawing_id: str) -> List[dict]:
    """Get all revisions for a drawing"""
    cursor = db.drawing_revisions.find({"drawing_id": drawing_id}).sort("created_at", 1)
    return await cursor.to_list(length=None)

async def update_revision(db: AsyncIOMotorDatabase, revision_id: str, update_data: dict) -> bool:
    """Update revision"""
    result = await db.drawing_revisions.update_one(
        {"_id": ObjectId(revision_id)},
        {"$set": update_data}
    )
    return result.modified_count > 0

async def get_revision_by_number(db: AsyncIOMotorDatabase, drawing_id: str, revision_no: str) -> Optional[dict]:
    """Get specific revision by number"""
    return await db.drawing_revisions.find_one({"drawing_id": drawing_id, "revision_no": revision_no})

# Synchronous versions
def create_revision_sync(db: Database, drawing_id: str, revision: DrawingRevisionCreate, project_id: str) -> dict:
    """Create new drawing revision (sync)"""
    revision_dict = revision.dict()
    revision_dict["drawing_id"] = drawing_id
    revision_dict["project_id"] = project_id
    revision_dict["created_at"] = datetime.utcnow()
    result = db.drawing_revisions.insert_one(revision_dict)
    revision_dict["_id"] = result.inserted_id
    return revision_dict

def get_revision_by_number_sync(db: Database, drawing_id: str, revision_no: str) -> Optional[dict]:
    """Get specific revision by number (sync)"""
    return db.drawing_revisions.find_one({"drawing_id": drawing_id, "revision_no": revision_no})

def update_revision_sync(db: Database, revision_id: str, update_data: dict) -> bool:
    """Update revision (sync)"""
    result = db.drawing_revisions.update_one(
        {"_id": ObjectId(revision_id)},
        {"$set": update_data}
    )
    return result.modified_count > 0

# ============ ADMIN CRUD (from existing mongodb_crud.py) ============
async def get_admin_by_username(db: AsyncIOMotorDatabase, username: str) -> Optional[dict]:
    """Get admin by username"""
    return await db.admins.find_one({"username": username})

async def create_admin(db: AsyncIOMotorDatabase, admin: AdminCreate) -> dict:
    """Create new admin"""
    hashed_password = pwd_context.hash(admin.password)
    admin_dict = {
        "username": admin.username,
        "email": admin.email,
        "password_hash": hashed_password,
        "status": admin.status,
        "created_by": admin.created_by,
        "created_at": datetime.utcnow()
    }
    result = await db.admins.insert_one(admin_dict)
    admin_dict["_id"] = result.inserted_id
    return admin_dict
