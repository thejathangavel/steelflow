"""
Admin API endpoints for RBAC system
Handles admin authentication, user management, project creation, and permission assignment
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import List
from pydantic import BaseModel, EmailStr
from datetime import timedelta

from ..db.mongodb import get_database
from ..db import mongodb_crud
from ..core import security
from ..core.config import settings

router = APIRouter()


# ============ SCHEMAS ============
class AdminLoginRequest(BaseModel):
    username: str
    password: str


class AdminCreateRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserCreateRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


class ProjectCreateRequest(BaseModel):
    project_name: str
    description: str = ""


class PermissionAssignRequest(BaseModel):
    user_id: str
    project_id: str
    role: str  # viewer | editor | admin


class AdminResponse(BaseModel):
    id: str
    username: str
    email: str
    status: str


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    status: str


class ProjectResponse(BaseModel):
    id: str
    project_name: str
    description: str
    created_by_admin: str
    status: str


class PermissionResponse(BaseModel):
    id: str
    user_id: str
    project_id: str
    role: str
    assigned_by: str


# ============ ADMIN AUTHENTICATION ============
@router.post("/admin/login")
async def admin_login(credentials: AdminLoginRequest):
    """Admin login endpoint"""
    db = await get_database()
    
    # Check if admin exists
    admin = await mongodb_crud.get_admin_by_username(db, credentials.username)
    
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Verify password
    password_hash = admin.get("password_hash") or admin.get("hashed_password")
    
    if not password_hash:
        # In case of data corruption or old schema
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Admin data corrupted (missing password hash)"
        )
        
    if not security.verify_password(credentials.password, password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Check if admin is active
    if admin.get("status") != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin account is disabled"
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": admin["username"], "type": "admin", "admin_id": str(admin["_id"])},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_type": "admin",
        "admin_id": str(admin["_id"]),
        "username": admin["username"]
    }


@router.get("/admin/list")
async def list_admins():
    """Get list of all admin names for selection page"""
    db = await get_database()
    admins = await mongodb_crud.get_all_admins(db)
    
    return [
        {
            "id": str(admin["_id"]),
            "username": admin["username"],
            "email": admin["email"]
        }
        for admin in admins
    ]


# ============ USER MANAGEMENT ============
@router.post("/admin/users/create")
async def create_user(user_data: UserCreateRequest):
    """Admin creates a new user"""
    db = await get_database()
    
    # Check if user already exists
    existing_user = await mongodb_crud.get_user_by_username_mongo(db, user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    existing_email = await mongodb_crud.get_user_by_email_mongo(db, user_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists"
        )
    
    # Create user
    user = await mongodb_crud.create_user_mongo(
        db,
        username=user_data.username,
        email=user_data.email,
        password=user_data.password
    )
    
    return {
        "id": str(user["_id"]),
        "username": user["username"],
        "email": user["email"],
        "status": user["status"]
    }


@router.get("/admin/users/list")
async def list_users():
    """Get all users"""
    db = await get_database()
    users = await mongodb_crud.get_all_users(db)
    
    return [
        {
            "id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "status": user["status"]
        }
        for user in users
    ]


@router.post("/admin/users/{user_id}/send-projects-email")
async def send_user_projects_email(user_id: str, admin_id: str):
    """Send email to user with their assigned projects"""
    db = await get_database()
    
    try:
        from ..services.email_service import email_service
        
        # Get user details
        user = await mongodb_crud.get_user_by_id_mongo(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Get user's permissions (assigned projects)
        permissions = await mongodb_crud.get_user_permissions(db, user_id)
        
        if not permissions:
            return {
                "success": False,
                "message": "User has no assigned projects",
                "email_sent": False
            }
        
        # Get project details for each permission
        assigned_projects = []
        for perm in permissions:
            project = await mongodb_crud.get_project_by_id_mongo(db, perm["project_id"])
            if project:
                assigned_projects.append({
                    "name": project["project_name"],
                    "description": project.get("description", ""),
                    "role": perm["role"],
                    "status": project.get("status", "active")
                })
        
        if not assigned_projects:
            return {
                "success": False,
                "message": "User has no active assigned projects",
                "email_sent": False
            }
        
        # Get admin details
        admin = await mongodb_crud.get_admin_by_id(db, admin_id)
        admin_name = admin["username"] if admin else "Administrator"
        
        # Build email content
        subject = f"Your Assigned Projects - SteelFlow"
        
        # HTML email body
        projects_html = ""
        for idx, proj in enumerate(assigned_projects, 1):
            role_color = {
                "viewer": "#3b82f6",
                "editor": "#f59e0b",
                "admin": "#ef4444"
            }.get(proj["role"], "#3b82f6")
            
            projects_html += f"""
            <div style="background-color: #f9fafb; padding: 20px; border-radius: 12px; margin-bottom: 15px; border-left: 4px solid {role_color};">
                <h3 style="margin: 0 0 10px 0; color: #1f2937; font-size: 18px;">
                    {idx}. {proj['name']}
                </h3>
                <p style="margin: 5px 0; color: #6b7280; font-size: 14px;">
                    <strong>Description:</strong> {proj['description'] if proj['description'] else 'No description'}
                </p>
                <p style="margin: 5px 0; color: #6b7280; font-size: 14px;">
                    <strong>Your Role:</strong> <span style="background-color: {role_color}; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold; text-transform: uppercase; font-size: 12px;">{proj['role']}</span>
                </p>
                <p style="margin: 5px 0; color: #6b7280; font-size: 14px;">
                    <strong>Status:</strong> <span style="color: #22c55e; font-weight: 600;">{proj['status']}</span>
                </p>
            </div>
            """
        
        body_html = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        line-height: 1.6;
                        color: #333;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                    }}
                    .header {{
                        background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
                        color: white;
                        padding: 30px;
                        border-radius: 12px 12px 0 0;
                        text-align: center;
                    }}
                    .content {{
                        background-color: white;
                        padding: 30px;
                        border-radius: 0 0 12px 12px;
                        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                    }}
                    .footer {{
                        margin-top: 30px;
                        padding-top: 20px;
                        border-top: 1px solid #e5e7eb;
                        font-size: 12px;
                        color: #6b7280;
                        text-align: center;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1 style="margin: 0; font-size: 28px;">📂 Your Assigned Projects</h1>
                        <p style="margin: 10px 0 0 0; font-size: 16px; opacity: 0.9;">SteelFlow Project Management</p>
                    </div>
                    <div class="content">
                        <p style="font-size: 16px; color: #1f2937;">Dear <strong>{user["username"]}</strong>,</p>
                        
                        <p style="font-size: 14px; color: #4b5563;">
                            Here is a summary of all projects currently assigned to you. You can access these projects by logging into your SteelFlow account.
                        </p>
                        
                        <h2 style="color: #1f2937; font-size: 20px; margin-top: 30px; margin-bottom: 20px;">
                            📋 Your Projects ({len(assigned_projects)})
                        </h2>
                        
                        {projects_html}
                        
                        <div style="background-color: #eff6ff; padding: 20px; border-radius: 12px; margin-top: 30px; border-left: 4px solid #3b82f6;">
                            <h3 style="margin: 0 0 10px 0; color: #1f2937; font-size: 16px;">📌 Quick Access</h3>
                            <p style="margin: 5px 0; color: #4b5563; font-size: 14px;">
                                1. Login to SteelFlow using your credentials<br>
                                2. Navigate to your dashboard<br>
                                3. Select any project to view details and drawings
                            </p>
                        </div>
                        
                        <p style="margin-top: 30px; font-size: 14px; color: #6b7280;">
                            If you have any questions or need assistance, please contact <strong>{admin_name}</strong> or your project administrator.
                        </p>
                        
                        <div class="footer">
                            <p>This is an automated notification from SteelFlow.<br>
                            Please do not reply to this email.</p>
                            <p style="margin-top: 10px;">Sent by: {admin_name}</p>
                        </div>
                    </div>
                </div>
            </body>
        </html>
        """
        
        # Plain text version
        projects_text = ""
        for idx, proj in enumerate(assigned_projects, 1):
            projects_text += f"""
{idx}. {proj['name']}
   Description: {proj['description'] if proj['description'] else 'No description'}
   Your Role: {proj['role'].upper()}
   Status: {proj['status']}

"""
        
        body_text = f"""
Your Assigned Projects - SteelFlow

Dear {user["username"]},

Here is a summary of all projects currently assigned to you:

YOUR PROJECTS ({len(assigned_projects)}):
{projects_text}

QUICK ACCESS:
1. Login to SteelFlow using your credentials
2. Navigate to your dashboard
3. Select any project to view details and drawings

If you have any questions, please contact {admin_name} or your project administrator.

---
This is an automated notification from SteelFlow.
Please do not reply to this email.
Sent by: {admin_name}
"""
        
        # Send email
        email_sent = email_service.send_email(
            to_email=user["email"],
            subject=subject,
            body_html=body_html,
            body_text=body_text
        )
        
        # Log activity
        await mongodb_crud.log_activity(
            db,
            user_id=admin_id,
            action="sent_projects_email",
            details=f"Sent projects email to user {user['username']} ({len(assigned_projects)} projects)"
        )
        
        if email_sent:
            return {
                "success": True,
                "message": f"Email sent successfully to {user['email']}",
                "email_sent": True,
                "projects_count": len(assigned_projects),
                "user_email": user["email"]
            }
        else:
            return {
                "success": False,
                "message": "Failed to send email",
                "email_sent": False
            }
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending email: {str(e)}"
        )


# ============ PROJECT MANAGEMENT ============
@router.post("/admin/projects/create")
async def create_project(project_data: ProjectCreateRequest, admin_id: str):
    """Admin creates a new project"""
    db = await get_database()
    
    project = await mongodb_crud.create_project_mongo(
        db,
        project_name=project_data.project_name,
        description=project_data.description,
        admin_id=admin_id
    )
    
    # Log activity
    await mongodb_crud.log_activity(
        db,
        user_id=admin_id,
        action="created_project",
        project_id=str(project["_id"]),
        details=f"Created project: {project_data.project_name}"
    )
    
    return {
        "id": str(project["_id"]),
        "project_name": project["project_name"],
        "description": project["description"],
        "status": project["status"]
    }


@router.get("/admin/projects/list")
async def list_projects():
    """Get all projects"""
    db = await get_database()
    projects = await mongodb_crud.get_all_projects_mongo(db)
    
    return [
        {
            "id": str(project["_id"]),
            "project_name": project["project_name"],
            "description": project.get("description", ""),
            "status": project["status"],
            "created_at": project["created_at"].isoformat()
        }
        for project in projects
    ]


# ============ PERMISSION MANAGEMENT (RBAC) ============
@router.post("/admin/permissions/assign")
async def assign_permission(permission_data: PermissionAssignRequest, admin_id: str):
    """Admin assigns permission to user for a project"""
    db = await get_database()
    
    # Validate role
    valid_roles = ["viewer", "editor", "admin"]
    if permission_data.role not in valid_roles:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role. Must be one of: {', '.join(valid_roles)}"
        )
    
    # Check if permission already exists
    existing_permission = await mongodb_crud.check_permission(
        db,
        user_id=permission_data.user_id,
        project_id=permission_data.project_id
    )
    
    if existing_permission:
        # Update existing permission
        await mongodb_crud.update_permission(
            db,
            user_id=permission_data.user_id,
            project_id=permission_data.project_id,
            new_role=permission_data.role
        )
        action = "updated_permission"
    else:
        # Create new permission
        from ..db.mongodb_models import PermissionCreate
        permission = PermissionCreate(
            user_id=permission_data.user_id,
            project_id=permission_data.project_id,
            role=permission_data.role,
            assigned_by=admin_id
        )
        await mongodb_crud.create_permission(db, permission)
        action = "assigned_permission"
    
    # Log activity
    await mongodb_crud.log_activity(
        db,
        user_id=admin_id,
        action=action,
        project_id=permission_data.project_id,
        details=f"Assigned {permission_data.role} role to user {permission_data.user_id}"
    )
    
    # Send email notification to user
    try:
        from ..services.email_service import email_service
        
        # Get user details
        user = await mongodb_crud.get_user_by_id_mongo(db, permission_data.user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Get project details
        project = await mongodb_crud.get_project_by_id_mongo(db, permission_data.project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )
        
        # Get admin details
        admin = await mongodb_crud.get_admin_by_id(db, admin_id)
        admin_name = admin["username"] if admin else "Administrator"
        
        # Send email notification
        email_sent = email_service.send_project_assignment_email(
            user_email=user["email"],
            user_name=user["username"],
            project_name=project["project_name"],
            admin_name=admin_name,
            role=permission_data.role
        )
        
        if email_sent:
            return {
                "message": "Permission assigned successfully",
                "email_sent": True,
                "notification": f"Email sent to {user['email']}"
            }
        else:
            return {
                "message": "Permission assigned successfully",
                "email_sent": False,
                "notification": "Failed to send email notification"
            }
    
    except Exception as email_error:
        # If email fails, still return success for permission assignment
        # but indicate email failure
        import traceback
        traceback.print_exc()
        return {
            "message": "Permission assigned successfully",
            "email_sent": False,
            "notification": f"Email notification failed: {str(email_error)}"
        }



@router.get("/admin/permissions/project/{project_id}")
async def get_project_permissions(project_id: str):
    """Get all permissions for a project"""
    db = await get_database()
    permissions = await mongodb_crud.get_project_permissions(db, project_id)
    
    return [
        {
            "id": str(perm["_id"]),
            "user_id": perm["user_id"],
            "project_id": perm["project_id"],
            "role": perm["role"],
            "assigned_by": perm["assigned_by"]
        }
        for perm in permissions
    ]


@router.delete("/admin/permissions/revoke")
async def revoke_permission(user_id: str, project_id: str, admin_id: str):
    """Admin revokes user's permission for a project"""
    db = await get_database()
    
    success = await mongodb_crud.delete_permission(db, user_id, project_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Permission not found"
        )
    
    # Log activity
    await mongodb_crud.log_activity(
        db,
        user_id=admin_id,
        action="revoked_permission",
        project_id=project_id,
        details=f"Revoked permission for user {user_id}"
    )
    
    return {"message": "Permission revoked successfully"}


# ============ ADMIN MANAGEMENT ============
@router.post("/admin/create")
async def create_admin(admin_data: AdminCreateRequest, created_by_admin_id: str):
    """Create a new admin (only existing admins can do this)"""
    db = await get_database()
    
    # Check if admin already exists
    existing_admin = await mongodb_crud.get_admin_by_username(db, admin_data.username)
    if existing_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin username already exists"
        )
    
    existing_email = await mongodb_crud.get_admin_by_email(db, admin_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin email already exists"
        )
    
    # Create admin
    from ..db.mongodb_models import AdminCreate
    new_admin = AdminCreate(
        username=admin_data.username,
        email=admin_data.email,
        password=admin_data.password,
        created_by=created_by_admin_id
    )
    
    admin = await mongodb_crud.create_admin(db, new_admin)
    
    # Log activity
    await mongodb_crud.log_activity(
        db,
        user_id=created_by_admin_id,
        action="created_admin",
        details=f"Created new admin: {admin_data.username}"
    )
    
    return {
        "id": str(admin["_id"]),
        "username": admin["username"],
        "email": admin["email"],
        "status": admin["status"]
    }
