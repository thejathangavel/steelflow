# RBAC (Role-Based Access Control) System - Implementation Guide

## 🎯 Overview

This document describes the newly implemented RBAC (Role-Based Access Control) system for the SteelFlow application. The system provides comprehensive user and admin management with role-based permissions.

## 📋 System Flow

```
START
  │
  ▼
Landing Page
  │
  ├── Get Started Button
  │
  ▼
Role Selection Page
  │
  ├── [ Admin Login ] ──────┐
  │                          │
  └── [ User Login ] ────┐   │
                         │   │
┌────────────────────────┘   │
│                            │
▼                            ▼
User Flow                Admin Flow
```

## 🔹 ADMIN FLOW

```
Admin Login Clicked
        │
        ▼
Admin Selection Page
(Select from: Jack, Tom, Admin3)
        │
        ▼
Admin Credential Page
(Username + Password)
        │
        ▼
Validate Credentials
        │
        ├── Invalid → Show Error
        │
        └── Valid
                ▼
        Admin Dashboard
                │
                ├── Manage Users
                ├── Assign Permissions
                ├── Create Project
                ├── View All Projects
                └── Add More Admins
```

## 🔹 USER FLOW

```
User Login Clicked
        │
        ▼
User Login Page
(Username + Password)
        │
        ▼
Validate Credentials
        │
        ├── Invalid → Error
        │
        └── Valid
                ▼
        User Dashboard
                │
                ├── View Assigned Projects
                ├── Based on Role:
                │     ├── Viewer → Read Only
                │     ├── Editor → Modify Files
                │     └── Admin → Full Control
                └── Logout
```

## 🔐 Permission Structure (RBAC)

### 1️⃣ Viewer / Reader
- ✅ Can view project files
- ❌ Cannot upload
- ❌ Cannot edit
- ❌ Cannot delete

### 2️⃣ Editor / Contributor
- ✅ Can upload PDFs
- ✅ Can modify metadata
- ✅ Can organize folders
- ❌ Cannot manage permissions

### 3️⃣ Admin / Manager
- ✅ Full project control
- ✅ Can invite users
- ✅ Can assign roles
- ✅ Can change permissions
- ✅ Can delete projects
- ✅ Can add new admins

## 🗄️ Database Structure (MongoDB)

### Collections

#### 1. `admins`
```javascript
{
  "_id": ObjectId,
  "username": "jack",
  "email": "jack@steelflow.com",
  "password_hash": "bcrypt_hashed_password",
  "status": "active",   // active / disabled
  "created_at": ISODate(),
  "created_by": "system"
}
```

#### 2. `users`
```javascript
{
  "_id": ObjectId,
  "username": "thejaa",
  "email": "user@email.com",
  "password_hash": "bcrypt_hash",
  "status": "active",
  "created_at": ISODate()
}
```

#### 3. `projects`
```javascript
{
  "_id": ObjectId,
  "project_name": "Cleveland Brothers",
  "description": "Steel Structure Drawing Project",
  "created_by_admin": ObjectId("admin_id"),
  "created_at": ISODate(),
  "status": "active"
}
```

#### 4. `permissions` (CORE RBAC ENGINE)
```javascript
{
  "_id": ObjectId,
  "user_id": ObjectId("user_id"),
  "project_id": ObjectId("project_id"),
  "role": "viewer",   // viewer | editor | admin
  "assigned_by": ObjectId("admin_id"),
  "assigned_at": ISODate()
}
```

#### 5. `activity_logs`
```javascript
{
  "_id": ObjectId,
  "user_id": ObjectId("user_id"),
  "project_id": ObjectId("project_id"),
  "action": "uploaded_folder",
  "timestamp": ISODate(),
  "details": "Uploaded 25 drawings"
}
```

## 🚀 Getting Started

### Default Admin Accounts

The system comes with 3 pre-configured admin accounts:

| Username | Email | Password |
|----------|-------|----------|
| jack | jack@steelflow.com | jack123 |
| tom | tom@steelflow.com | tom123 |
| admin3 | admin3@steelflow.com | admin123 |

### First Time Setup

1. **Start the Application**
   ```bash
   # Backend
   cd backend
   uvicorn app.main:app --reload

   # Frontend
   cd frontend
   npm run dev
   ```

2. **Access the Landing Page**
   - Navigate to `http://localhost:5173`
   - Click "Get Started"

3. **Login as Admin**
   - Select "Admin Login"
   - Choose an admin (e.g., Jack)
   - Enter credentials
   - Access Admin Dashboard

4. **Create Users**
   - Click "Create User"
   - Fill in username, email, password
   - User is now created

5. **Create Projects**
   - Click "Create Project"
   - Enter project name and description
   - Project is now available

6. **Assign Permissions**
   - Click "Assign Permission"
   - Select User, Project, and Role
   - Permission is assigned

## 📁 File Structure

### Backend Files (New)
```
backend/app/
├── api/
│   ├── admin.py          # Admin API endpoints
│   └── users.py          # User API endpoints
├── db/
│   ├── mongodb_models.py # MongoDB schemas
│   └── mongodb_crud.py   # MongoDB CRUD operations
└── main.py               # Updated with new routes
```

### Frontend Files (New)
```
frontend/src/pages/
├── RoleSelection.tsx     # Choose Admin or User
├── AdminSelection.tsx    # Select admin account
├── AdminLogin.tsx        # Admin credentials
├── UserLogin.tsx         # User credentials
├── AdminDashboard.tsx    # Admin management panel
└── UserDashboard.tsx     # User project view
```

## 🔌 API Endpoints

### Admin Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/admin/login` | Admin login |
| GET | `/api/admin/list` | Get all admins |
| POST | `/api/admin/users/create` | Create new user |
| GET | `/api/admin/users/list` | Get all users |
| POST | `/api/admin/projects/create` | Create new project |
| GET | `/api/admin/projects/list` | Get all projects |
| POST | `/api/admin/permissions/assign` | Assign permission |
| GET | `/api/admin/permissions/project/{id}` | Get project permissions |
| DELETE | `/api/admin/permissions/revoke` | Revoke permission |
| POST | `/api/admin/create` | Create new admin |

### User Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/user/login` | User login |
| GET | `/api/user/projects/{user_id}` | Get user's projects |
| GET | `/api/user/check-permission/{user_id}/{project_id}` | Check permissions |
| GET | `/api/user/activity/{user_id}` | Get user activity logs |

## 🎨 Frontend Routes

| Route | Component | Description |
|-------|-----------|-------------|
| `/` | Landing | Landing page |
| `/role-selection` | RoleSelection | Choose Admin or User |
| `/admin-selection` | AdminSelection | Select admin account |
| `/admin-login` | AdminLogin | Admin credentials |
| `/user-login` | UserLogin | User credentials |
| `/admin-dashboard` | AdminDashboard | Admin panel |
| `/user-dashboard` | UserDashboard | User projects |

## 🔒 Security Features

1. **Password Hashing**: All passwords are hashed using bcrypt
2. **JWT Tokens**: Secure authentication using JWT
3. **Role Validation**: Backend validates permissions before operations
4. **Activity Logging**: All actions are logged for audit trail

## ✅ Testing the System

### Test Admin Login
1. Go to `/role-selection`
2. Click "Admin Login"
3. Select "Jack"
4. Enter: username=`jack`, password=`jack123`
5. Should redirect to Admin Dashboard

### Test User Creation
1. Login as admin
2. Click "Create User"
3. Enter: username=`testuser`, email=`test@email.com`, password=`test123`
4. User should appear in users table

### Test Permission Assignment
1. Create a project first
2. Create a user
3. Click "Assign Permission"
4. Select user, project, and role (e.g., "Editor")
5. Permission is assigned

### Test User Login
1. Logout from admin
2. Go to `/role-selection`
3. Click "User Login"
4. Enter user credentials
5. Should see assigned projects with role badges

## 🛠️ Existing Functionality Preserved

✅ All existing features remain unchanged:
- PDF extraction and processing
- Drawing log generation
- Project management (original)
- Dashboard (original)
- Settings

The RBAC system is **additive** - it adds new functionality without modifying existing code.

## 📝 Notes

- MongoDB must be running on `localhost:27017`
- Default admins are created automatically on first startup
- All dates are stored in UTC
- Activity logs are automatically created for admin actions
- Permissions are flexible - one user can have different roles in different projects

## 🎯 Next Steps

1. Test the complete flow
2. Create test users and projects
3. Assign various permissions
4. Verify role-based access works correctly
5. Check activity logs

---

**Created**: February 2026  
**Version**: 1.0  
**System**: SteelFlow RBAC Implementation
