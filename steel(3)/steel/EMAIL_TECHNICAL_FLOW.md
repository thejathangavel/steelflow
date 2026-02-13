# Email Notification Feature - Technical Flow Diagram

## Overall System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         STEELFLOW APPLICATION                        │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    │
    ┌───────────────────────────────┼───────────────────────────────┐
    │                               │                               │
    ▼                               ▼                               ▼
┌────────┐                    ┌──────────┐                   ┌──────────┐
│Frontend│                    │ Backend  │                   │ MongoDB  │
│ React  │                    │ FastAPI  │                   │ Database │
└────────┘                    └──────────┘                   └──────────┘
                                    │
                                    │ When admin assigns project
                                    ▼
                         ┌──────────────────────┐
                         │  Email Notification  │ ← NEW FEATURE
                         │      Service         │
                         └──────────────────────┘
                                    │
                                    │ Sends email via SMTP
                                    ▼
                              ┌──────────┐
                              │   SMTP   │
                              │  Server  │
                              │ (Gmail)  │
                              └──────────┘
                                    │
                                    │
                                    ▼
                              ┌──────────┐
                              │   User   │
                              │  Inbox   │
                              └──────────┘
```

## Detailed Flow: Project Assignment with Email

```
┌─────────────┐
│ Admin Panel │
│   (React)   │
└──────┬──────┘
       │
       │ 1. Click "Assign Project"
       │    POST /admin/permissions/assign
       │    { user_id, project_id, role }
       ▼
┌──────────────────────────────────────────────────────────────────┐
│                     Backend API (FastAPI)                        │
│  File: app/api/admin.py                                         │
│  Function: assign_permission()                                   │
└──────┬───────────────────────────────────────────────────────────┘
       │
       │ 2. Validate request
       │    Check if user & project exist
       ▼
┌──────────────────────────────────────────────────────────────────┐
│                     MongoDB Database                             │
│  - Check existing permission                                    │
│  - Create/Update permission record                              │
└──────┬───────────────────────────────────────────────────────────┘
       │
       │ 3. Permission saved ✅
       │
       ▼
┌──────────────────────────────────────────────────────────────────┐
│                  Fetch Details for Email                         │
│  - Get user details (email, username)                           │
│  - Get project details (project_name)                           │
│  - Get admin details (admin_name)                               │
└──────┬───────────────────────────────────────────────────────────┘
       │
       │ 4. All details retrieved
       ▼
┌──────────────────────────────────────────────────────────────────┐
│                     Email Service                                │
│  File: app/services/email_service.py                            │
│  Function: send_project_assignment_email()                       │
│                                                                  │
│  - Build HTML email template                                    │
│  - Build plain text version                                     │
│  - Add role-based permission details                            │
└──────┬───────────────────────────────────────────────────────────┘
       │
       │ 5. Connect to SMTP server
       │    (smtp.gmail.com:587)
       ▼
┌──────────────────────────────────────────────────────────────────┐
│                      SMTP Server                                 │
│  - Authenticate with credentials                                │
│  - Send email to user                                           │
└──────┬───────────────────────────────────────────────────────────┘
       │
       │ 6. Email delivered ✅
       ▼
┌──────────────────────────────────────────────────────────────────┐
│                      User Inbox                                  │
│  📧 "Project Assignment Notification"                           │
│  From: steelflow@yourdomain.com                                 │
│  To: user@example.com                                           │
│  Subject: Project Assigned: [Project Name]                      │
└──────┬───────────────────────────────────────────────────────────┘
       │
       │ 7. Return API response
       ▼
┌──────────────────────────────────────────────────────────────────┐
│                    API Response                                  │
│  {                                                               │
│    "message": "Permission assigned successfully",               │
│    "email_sent": true,                                          │
│    "notification": "Email sent to user@example.com"             │
│  }                                                               │
└──────────────────────────────────────────────────────────────────┘
       │
       │ 8. Display success message
       ▼
┌──────────────┐
│ Admin Panel  │
│  ✅ Success! │
└──────────────┘
```

## Error Handling Flow

```
What if email fails?
━━━━━━━━━━━━━━━━━━━

┌─────────────────┐
│ Permission      │
│ Saved to DB ✅  │
└────────┬────────┘
         │
         │ Try to send email...
         ▼
    ┌────────────┐
    │ SMTP Error │
    │ (timeout)  │
    └─────┬──────┘
          │
          │ Catch exception
          ▼
    ┌──────────────────┐
    │ Log error        │
    │ Continue anyway  │
    └────────┬─────────┘
             │
             │ Return response with email_sent: false
             ▼
    ┌──────────────────────────────────────┐
    │ API Response                         │
    │ {                                    │
    │   "message": "Permission assigned",  │
    │   "email_sent": false,              │
    │   "notification": "Email failed"    │
    │ }                                    │
    └──────────────────────────────────────┘

✅ Permission is STILL ASSIGNED
✅ User can still access project
✅ App doesn't crash
✅ Admin sees warning about email failure
```

## Database Queries

```
Queries executed during project assignment with email:
───────────────────────────────────────────────────────

1. check_permission(user_id, project_id)
   ↓ Check if permission already exists

2. create_permission() OR update_permission()
   ↓ Save permission to database

3. log_activity(admin_id, action, project_id)
   ↓ Log the assignment action

4. get_user_by_id_mongo(user_id)         ← NEW
   ↓ Get user email and username

5. get_project_by_id_mongo(project_id)   ← NEW
   ↓ Get project name

6. get_admin_by_id(admin_id)             ← NEW
   ↓ Get admin name

Total: 6 queries (3 new for email feature)
Performance impact: Minimal (~10-20ms additional)
```

## Configuration Flow

```
Application Startup
━━━━━━━━━━━━━━━━━━━

1. Load .env file
   ↓
2. Read SMTP_* environment variables
   ↓
3. Initialize Settings in config.py
   ↓
4. Email service reads settings
   ↓
5. Ready to send emails ✅
```

## Email Template Structure

```
Email Composition
━━━━━━━━━━━━━━━━━

┌────────────────────────────────────────────┐
│  HTML Version (Primary)                    │
│  ┌──────────────────────────────────────┐  │
│  │  Header (Blue gradient)              │  │
│  │  🎯 Project Assignment Notification  │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  Greeting                            │  │
│  │  Dear [User Name],                   │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  Project Details Box (highlighted)   │  │
│  │  📁 Project Name: [Project]          │  │
│  │  🔑 Role: [EDITOR]                   │  │
│  │  👤 Assigned By: [Admin]             │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  Permissions List                    │  │
│  │  ✓ View drawings                     │  │
│  │  ✓ Upload files                      │  │
│  │  ✗ Delete content                    │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  Next Steps                          │  │
│  │  1. Login to SteelFlow               │  │
│  │  2. Navigate to projects             │  │
│  │  3. Select "[Project]"               │  │
│  └──────────────────────────────────────┘  │
│  ┌──────────────────────────────────────┐  │
│  │  Footer                              │  │
│  │  Automated notification              │  │
│  └──────────────────────────────────────┘  │
└────────────────────────────────────────────┘

┌────────────────────────────────────────────┐
│  Plain Text Version (Fallback)             │
│                                            │
│  Project Assignment Notification           │
│                                            │
│  Dear [User Name],                         │
│                                            │
│  Project Name: [Project]                   │
│  Your Role: EDITOR                         │
│  Assigned By: [Admin]                      │
│                                            │
│  Your permissions:                         │
│  - View drawings                           │
│  - Upload files                            │
│                                            │
│  Next Steps:                               │
│  1. Login to SteelFlow                     │
│  2. Navigate to projects                   │
│  3. Select "[Project]"                     │
└────────────────────────────────────────────┘
```

## Code Integration Points

```
Where the code lives:
━━━━━━━━━━━━━━━━━━━━

backend/
├── app/
│   ├── api/
│   │   └── admin.py                    ← Modified: assign_permission()
│   ├── services/
│   │   └── email_service.py            ← NEW: Email functionality
│   ├── db/
│   │   └── mongodb_crud.py             ← Modified: Added helper functions
│   └── core/
│       └── config.py                   ← Modified: Added SMTP settings
├── .env                                ← Modified: Added SMTP config
└── test_email_notification.py         ← NEW: Test script
```

## Security Layer

```
Security Measures
━━━━━━━━━━━━━━━━━

1. SMTP Credentials
   ↓ Stored in .env file (not in code)
   ↓ .env in .gitignore (not committed)

2. Email Content
   ↓ Only non-sensitive info (project name, role)
   ↓ No passwords, tokens, or private data

3. Error Messages
   ↓ Generic errors to user
   ↓ Detailed errors in logs only

4. Rate Limiting
   ↓ Can be added if needed
   ↓ Prevents email spam
```

---

This diagram shows the complete technical flow of the email notification feature.
