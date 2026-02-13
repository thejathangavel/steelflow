"""
User API endpoints for RBAC system
Handles user authentication and user-specific operations
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from pydantic import BaseModel
from datetime import timedelta

from ..db.mongodb import get_database
from ..db import mongodb_crud
from ..core import security
from ..core.config import settings

router = APIRouter()


# ============ SCHEMAS ============
class UserLoginRequest(BaseModel):
    username: str
    password: str


class UserProjectResponse(BaseModel):
    id: str
    project_name: str
    description: str
    role: str  # viewer | editor | admin


# ============ USER AUTHENTICATION ============
@router.post("/user/login")
async def user_login(credentials: UserLoginRequest):
    """User login endpoint"""
    db = await get_database()
    
    # Check if user exists
    user = await mongodb_crud.get_user_by_username_mongo(db, credentials.username)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Verify password
    password_hash = user.get("password_hash") or user.get("hashed_password")
    
    if not password_hash:
        # In case of data corruption or old schema
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User data corrupted (missing password hash)"
        )
        
    if not security.verify_password(credentials.password, password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Check if user is active
    if user.get("status") != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user["username"], "type": "user", "user_id": str(user["_id"])},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_type": "user",
        "user_id": str(user["_id"]),
        "username": user["username"]
    }


# ============ USER PROJECTS ============
@router.get("/user/projects/{user_id}")
async def get_user_projects(user_id: str):
    """Get all projects assigned to a user with their roles"""
    db = await get_database()
    
    # Get user's permissions
    permissions = await mongodb_crud.get_user_permissions(db, user_id)
    
    # Get project details for each permission
    user_projects = []
    for perm in permissions:
        project = await mongodb_crud.get_project_by_id_mongo(db, perm["project_id"])
        if project:
            user_projects.append({
                "id": str(project["_id"]),
                "project_name": project["project_name"],
                "description": project.get("description", ""),
                "role": perm["role"],
                "status": project["status"]
            })
    
    return user_projects


# ============ PERMISSION CHECK ============
@router.get("/user/check-permission/{user_id}/{project_id}")
async def check_user_permission(user_id: str, project_id: str):
    """Check user's permission for a specific project"""
    db = await get_database()
    
    role = await mongodb_crud.check_permission(db, user_id, project_id)
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User does not have access to this project"
        )
    
    # Define permissions based on role
    permissions = {
        "viewer": {
            "can_view": True,
            "can_upload": False,
            "can_edit": False,
            "can_delete": False,
            "can_manage_permissions": False
        },
        "editor": {
            "can_view": True,
            "can_upload": True,
            "can_edit": True,
            "can_delete": False,
            "can_manage_permissions": False
        },
        "admin": {
            "can_view": True,
            "can_upload": True,
            "can_edit": True,
            "can_delete": True,
            "can_manage_permissions": True
        }
    }
    
    return {
        "role": role,
        "permissions": permissions.get(role, permissions["viewer"])
    }


# ============ ACTIVITY LOGS ============
@router.get("/user/activity/{user_id}")
async def get_user_activity(user_id: str, limit: int = 50):
    """Get user's activity logs"""
    db = await get_database()
    
    activities = await mongodb_crud.get_user_activity(db, user_id, limit)
    
    return [
        {
            "id": str(activity["_id"]),
            "action": activity["action"],
            "project_id": activity.get("project_id"),
            "details": activity.get("details"),
            "timestamp": activity["timestamp"].isoformat()
        }
        for activity in activities
    ]
