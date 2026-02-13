"""
Pydantic Schemas for API Responses (MongoDB Compatible)
"""
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime
from enum import Enum

class DrawingType(str, Enum):
    PART = "PART"
    SHOP = "SHOP"
    ERECTION = "ERECTION"
    UNKNOWN = "UNKNOWN"

# ============ USER SCHEMAS ============
class UserBase(BaseModel):
    username: str
    email: Optional[EmailStr] = None

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

# ============ DRAWING REVISION SCHEMAS ============
class DrawingRevisionBase(BaseModel):
    revision_no: str
    drawing_date: Optional[str] = None
    status: str = "Active"
    filename: Optional[str] = None

class DrawingRevisionCreate(DrawingRevisionBase):
    pass

class DrawingRevision(DrawingRevisionBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ============ DRAWING SCHEMAS ============
class DrawingBase(BaseModel):
    drawing_no: str
    revision_no: str = "0"
    description: Optional[str] = None
    drawing_type: DrawingType = DrawingType.UNKNOWN
    subfolder: Optional[str] = "Drawings"
    quantity: Optional[int] = 1
    status: str = "Active"
    drawing_date: Optional[str] = None

class DrawingCreate(DrawingBase):
    filename: str
    project_id: str

class Drawing(DrawingBase):
    id: str
    project_id: str
    filename: str
    created_at: datetime
    revisions: List[DrawingRevision] = []
    
    class Config:
        from_attributes = True

# ============ PROJECT SCHEMAS ============
class ProjectBase(BaseModel):
    title: str
    client_name: str

class ProjectCreate(ProjectBase):
    pass

class Project(ProjectBase):
    id: str
    folder_path: str
    created_at: datetime
    drawings: List[Drawing] = []

    class Config:
        from_attributes = True

# ============ ADMIN SCHEMAS ============
class AdminBase(BaseModel):
    username: str
    email: EmailStr
    status: str = "active"

class AdminCreate(AdminBase):
    password: str
    created_by: str = "system"

class Admin(AdminBase):
    id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# ============ PERMISSION SCHEMAS ============
class PermissionBase(BaseModel):
    user_id: str
    project_id: str
    role: str  # viewer, editor, admin

class PermissionCreate(PermissionBase):
    assigned_by: str

class Permission(PermissionBase):
    id: str
    assigned_by: str
    assigned_at: datetime
    
    class Config:
        from_attributes = True
