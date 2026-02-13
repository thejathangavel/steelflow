"""
MongoDB Models for RBAC System
Collections: admins, users, projects, permissions, activity_logs
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler):
        from pydantic_core import core_schema
        
        def validate(value):
            if isinstance(value, ObjectId):
                return value
            if isinstance(value, str):
                if not ObjectId.is_valid(value):
                    raise ValueError("Invalid ObjectId")
                return ObjectId(value)
            raise ValueError("Invalid ObjectId")
        
        return core_schema.no_info_plain_validator_function(
            validate,
            serialization=core_schema.plain_serializer_function_ser_schema(
                lambda x: str(x),
                return_schema=core_schema.str_schema(),
            ),
        )



# ============ ADMIN MODELS ============
class AdminBase(BaseModel):
    username: str
    email: EmailStr
    status: str = "active"  # active / disabled

class AdminCreate(AdminBase):
    password: str
    created_by: str = "superadmin"

class AdminInDB(AdminBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: str

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============ USER MODELS (MongoDB) ============
class UserMongo(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    username: str
    email: EmailStr
    password_hash: str
    status: str = "active"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============ PROJECT MODELS (MongoDB) ============
class ProjectMongo(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    project_name: str
    description: Optional[str] = None
    created_by_admin: str  # admin ObjectId as string
    created_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = "active"

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============ PERMISSION MODELS (RBAC Core) ============
class RoleEnum:
    VIEWER = "viewer"
    EDITOR = "editor"
    ADMIN = "admin"

class PermissionBase(BaseModel):
    user_id: str  # ObjectId as string
    project_id: str  # ObjectId as string
    role: str  # viewer | editor | admin

class PermissionCreate(PermissionBase):
    assigned_by: str  # admin ObjectId as string

class PermissionInDB(PermissionBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    assigned_by: str
    assigned_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}


# ============ ACTIVITY LOG MODELS ============
class ActivityLog(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    user_id: str  # ObjectId as string
    project_id: Optional[str] = None  # ObjectId as string
    action: str  # e.g., "uploaded_folder", "created_project", "assigned_permission"
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    details: Optional[str] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
