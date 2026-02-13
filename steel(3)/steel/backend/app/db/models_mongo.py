"""
MongoDB Models (Pydantic)
Replaces SQLAlchemy models.py
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field
from bson import ObjectId
from enum import Enum

class PyObjectId(ObjectId):
    """Custom ObjectId type for Pydantic"""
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

# ============ ENUMS ============
class DrawingType(str, Enum):
    PART = "PART"
    SHOP = "SHOP"
    ERECTION = "ERECTION"
    UNKNOWN = "UNKNOWN"

# ============ USER MODELS ============
class UserBase(BaseModel):
    username: str
    email: Optional[EmailStr] = None

class UserCreate(UserBase):
    password: str

class UserInDB(UserBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class User(UserBase):
    id: str = Field(alias="_id")
    created_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# ============ PROJECT MODELS ============
class ProjectBase(BaseModel):
    title: str
    client_name: str

class ProjectCreate(ProjectBase):
    pass

class ProjectInDB(ProjectBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    folder_path: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class Project(ProjectBase):
    id: str = Field(alias="_id")
    folder_path: str
    created_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# ============ DRAWING REVISION MODELS ============
class DrawingRevisionBase(BaseModel):
    revision_no: str
    drawing_date: Optional[str] = None
    status: str = "Active"
    filename: Optional[str] = None

class DrawingRevisionCreate(DrawingRevisionBase):
    pass

class DrawingRevisionInDB(DrawingRevisionBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    drawing_id: str  # Reference to parent drawing
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class DrawingRevision(DrawingRevisionBase):
    id: str = Field(alias="_id")
    created_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# ============ DRAWING MODELS ============
class DrawingBase(BaseModel):
    filename: str
    drawing_no: str
    revision_no: str = "0"
    description: Optional[str] = None
    drawing_type: DrawingType = DrawingType.UNKNOWN
    subfolder: str = "Drawings"
    status: str = "Active"
    drawing_date: Optional[str] = None

class DrawingCreate(DrawingBase):
    project_id: str

class DrawingInDB(DrawingBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    project_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class Drawing(DrawingBase):
    id: str = Field(alias="_id")
    project_id: str
    created_at: datetime
    revisions: List[DrawingRevision] = []
    
    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

# ============ ADMIN MODELS (RBAC) ============
class AdminBase(BaseModel):
    username: str
    email: EmailStr
    status: str = "active"

class AdminCreate(AdminBase):
    password: str
    created_by: str = "system"

class AdminInDB(AdminBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    password_hash: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: str
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

# ============ PERMISSION MODELS (RBAC) ============
class RoleEnum:
    VIEWER = "viewer"
    EDITOR = "editor"
    ADMIN = "admin"

class PermissionBase(BaseModel):
    user_id: str
    project_id: str
    role: str

class PermissionCreate(PermissionBase):
    assigned_by: str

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
    user_id: str
    project_id: Optional[str] = None
    action: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    details: Optional[str] = None
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
