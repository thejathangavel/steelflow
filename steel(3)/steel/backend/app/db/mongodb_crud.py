"""
CRUD operations for MongoDB RBAC collections
"""
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
from typing import Optional, List
from ..core.security import pwd_context
from .mongodb_models import (
    AdminCreate, AdminInDB,
    UserMongo,
    ProjectMongo,
    PermissionCreate, PermissionInDB,
    ActivityLog,
    RoleEnum
)


# ============ ADMIN CRUD ============
async def get_admin_by_username(db: AsyncIOMotorDatabase, username: str) -> Optional[dict]:
    """Get admin by username"""
    return await db.admins.find_one({"username": username})


async def get_admin_by_email(db: AsyncIOMotorDatabase, email: str) -> Optional[dict]:
    """Get admin by email"""
    return await db.admins.find_one({"email": email})


async def create_admin(db: AsyncIOMotorDatabase, admin: AdminCreate) -> dict:
    """Create new admin"""
    hashed_password = pwd_context.hash(admin.password)
    admin_dict = {
        "username": admin.username,
        "email": admin.email,
        "password_hash": hashed_password,
        "status": admin.status,
        "created_at": datetime.utcnow(),
        "created_by": admin.created_by
    }
    result = await db.admins.insert_one(admin_dict)
    admin_dict["_id"] = result.inserted_id
    return admin_dict


async def get_all_admins(db: AsyncIOMotorDatabase) -> List[dict]:
    """Get all admins"""
    cursor = db.admins.find({"status": "active"})
    return await cursor.to_list(length=100)


async def update_admin_status(db: AsyncIOMotorDatabase, admin_id: str, status: str) -> bool:
    """Update admin status (active/disabled)"""
    result = await db.admins.update_one(
        {"_id": ObjectId(admin_id)},
        {"$set": {"status": status}}
    )
    return result.modified_count > 0


# ============ USER CRUD (MongoDB) ============
async def get_user_by_username_mongo(db: AsyncIOMotorDatabase, username: str) -> Optional[dict]:
    """Get user by username from MongoDB"""
    return await db.users.find_one({"username": username})


async def get_user_by_email_mongo(db: AsyncIOMotorDatabase, email: str) -> Optional[dict]:
    """Get user by email from MongoDB"""
    return await db.users.find_one({"email": email})


async def create_user_mongo(db: AsyncIOMotorDatabase, username: str, email: str, password: str) -> dict:
    """Create new user in MongoDB"""
    hashed_password = pwd_context.hash(password)
    user_dict = {
        "username": username,
        "email": email,
        "password_hash": hashed_password,
        "status": "active",
        "created_at": datetime.utcnow()
    }
    result = await db.users.insert_one(user_dict)
    user_dict["_id"] = result.inserted_id
    return user_dict


async def get_all_users(db: AsyncIOMotorDatabase) -> List[dict]:
    """Get all users"""
    cursor = db.users.find({"status": "active"})
    return await cursor.to_list(length=1000)


async def get_user_by_id_mongo(db: AsyncIOMotorDatabase, user_id: str) -> Optional[dict]:
    """Get user by ID from MongoDB"""
    return await db.users.find_one({"_id": ObjectId(user_id)})


async def get_admin_by_id(db: AsyncIOMotorDatabase, admin_id: str) -> Optional[dict]:
    """Get admin by ID from MongoDB"""
    return await db.admins.find_one({"_id": ObjectId(admin_id)})


# ============ PROJECT CRUD (MongoDB) ============
async def create_project_mongo(db: AsyncIOMotorDatabase, project_name: str, description: str, admin_id: str) -> dict:
    """Create new project in MongoDB"""
    project_dict = {
        "project_name": project_name,
        "description": description,
        "created_by_admin": admin_id,
        "created_at": datetime.utcnow(),
        "status": "active"
    }
    result = await db.projects.insert_one(project_dict)
    project_dict["_id"] = result.inserted_id
    return project_dict


async def get_all_projects_mongo(db: AsyncIOMotorDatabase) -> List[dict]:
    """Get all projects from MongoDB"""
    cursor = db.projects.find({"status": "active"})
    return await cursor.to_list(length=1000)


async def get_project_by_id_mongo(db: AsyncIOMotorDatabase, project_id: str) -> Optional[dict]:
    """Get project by ID from MongoDB"""
    return await db.projects.find_one({"_id": ObjectId(project_id)})


# ============ PERMISSION CRUD (RBAC Core) ============
async def create_permission(db: AsyncIOMotorDatabase, permission: PermissionCreate) -> dict:
    """Assign permission to user for a project"""
    permission_dict = {
        "user_id": permission.user_id,
        "project_id": permission.project_id,
        "role": permission.role,
        "assigned_by": permission.assigned_by,
        "assigned_at": datetime.utcnow()
    }
    result = await db.permissions.insert_one(permission_dict)
    permission_dict["_id"] = result.inserted_id
    return permission_dict


async def get_user_permissions(db: AsyncIOMotorDatabase, user_id: str) -> List[dict]:
    """Get all permissions for a user"""
    cursor = db.permissions.find({"user_id": user_id})
    return await cursor.to_list(length=1000)


async def get_project_permissions(db: AsyncIOMotorDatabase, project_id: str) -> List[dict]:
    """Get all permissions for a project"""
    cursor = db.permissions.find({"project_id": project_id})
    return await cursor.to_list(length=1000)


async def check_permission(db: AsyncIOMotorDatabase, user_id: str, project_id: str) -> Optional[str]:
    """Check user's permission for a project. Returns role or None"""
    permission = await db.permissions.find_one({
        "user_id": user_id,
        "project_id": project_id
    })
    return permission["role"] if permission else None


async def update_permission(db: AsyncIOMotorDatabase, user_id: str, project_id: str, new_role: str) -> bool:
    """Update user's permission for a project"""
    result = await db.permissions.update_one(
        {"user_id": user_id, "project_id": project_id},
        {"$set": {"role": new_role}}
    )
    return result.modified_count > 0


async def delete_permission(db: AsyncIOMotorDatabase, user_id: str, project_id: str) -> bool:
    """Remove user's permission for a project"""
    result = await db.permissions.delete_one({
        "user_id": user_id,
        "project_id": project_id
    })
    return result.deleted_count > 0


# ============ ACTIVITY LOG CRUD ============
async def log_activity(db: AsyncIOMotorDatabase, user_id: str, action: str, project_id: Optional[str] = None, details: Optional[str] = None):
    """Log user activity"""
    log_dict = {
        "user_id": user_id,
        "project_id": project_id,
        "action": action,
        "timestamp": datetime.utcnow(),
        "details": details
    }
    await db.activity_logs.insert_one(log_dict)


async def get_user_activity(db: AsyncIOMotorDatabase, user_id: str, limit: int = 100) -> List[dict]:
    """Get user activity logs"""
    cursor = db.activity_logs.find({"user_id": user_id}).sort("timestamp", -1).limit(limit)
    return await cursor.to_list(length=limit)


async def get_project_activity(db: AsyncIOMotorDatabase, project_id: str, limit: int = 100) -> List[dict]:
    """Get project activity logs"""
    cursor = db.activity_logs.find({"project_id": project_id}).sort("timestamp", -1).limit(limit)
    return await cursor.to_list(length=limit)
