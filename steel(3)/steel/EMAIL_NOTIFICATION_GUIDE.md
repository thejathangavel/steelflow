# Email Notification Feature - Configuration Guide

## Overview
The system now sends automatic email notifications to users when an admin assigns them to a project.

## What Was Implemented

### 1. Email Service (`app/services/email_service.py`)
- **Purpose**: Handles sending emails via SMTP
- **Main Function**: `send_project_assignment_email()`
- **Features**:
  - Beautiful HTML email template
  - Plain text fallback
  - Role-based permission details
  - Professional styling with project information

### 2. Updated Admin API (`app/api/admin.py`)
- **Endpoint**: `POST /admin/permissions/assign`
- **New Behavior**:
  - Assigns project permission to user (existing functionality)
  - Fetches user, project, and admin details from database
  - Sends email notification to user
  - Returns status indicating if email was sent successfully
  - **Graceful degradation**: If email fails, permission is still assigned

### 3. Database Helper Functions (`app/db/mongodb_crud.py`)
- Added `get_user_by_id_mongo()` - Fetch user by ID
- Added `get_admin_by_id()` - Fetch admin by ID
- These are used to get email addresses and names

### 4. Configuration Files
- Updated `.env` with SMTP settings
- Updated `app/core/config.py` to read SMTP configuration

## Email Configuration

### Step 1: Update `.env` File

Edit `backend/.env` and configure your SMTP settings:

```env
# Email Configuration (SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_FROM_EMAIL=steelflow@yourdomain.com
```

### Step 2: For Gmail Users

If using Gmail, you need to generate an **App Password**:

1. Go to your Google Account: https://myaccount.google.com/
2. Navigate to **Security**
3. Enable **2-Step Verification** (if not already enabled)
4. Go to **App Passwords**
5. Create a new app password for "Mail"
6. Copy the generated 16-character password
7. Use this password in `SMTP_PASSWORD` (not your regular Gmail password)

**Example Configuration for Gmail:**
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=john.doe@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop
SMTP_FROM_EMAIL=noreply@steelflow.com
```

### Step 3: For Other Email Providers

**Microsoft Outlook/Office 365:**
```env
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SMTP_USERNAME=your_email@outlook.com
SMTP_PASSWORD=your_password
```

**Yahoo Mail:**
```env
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587
SMTP_USERNAME=your_email@yahoo.com
SMTP_PASSWORD=your_app_password
```

**Custom Domain (e.g., SendGrid, Mailgun):**
```env
SMTP_SERVER=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USERNAME=apikey
SMTP_PASSWORD=your_api_key
```

## How It Works

### Workflow:
1. Admin logs into the admin dashboard
2. Admin assigns a project to a user via `/admin/permissions/assign`
3. System validates the request
4. Permission is saved to database
5. System fetches:
   - User details (email, username)
   - Project details (project name)
   - Admin details (admin name)
6. Email service sends notification to user
7. API returns response with email status

### Email Content:
The email includes:
- **Project name** that was assigned
- **Admin name** who assigned it
- **User's role** (viewer, editor, or admin)
- **Permission details** based on role
- **Next steps** for the user

## Testing the Feature

### Test 1: Email Configuration Test

Create a test script `backend/test_email.py`:

```python
from app.services.email_service import email_service

# Test sending email
result = email_service.send_project_assignment_email(
    user_email="test@example.com",  # Replace with your test email
    user_name="Test User",
    project_name="Test Project",
    admin_name="Admintest",
    role="editor"
)

if result:
    print("✓ Email sent successfully!")
else:
    print("✗ Email sending failed. Check your SMTP configuration.")
```

Run it:
```bash
cd backend
python test_email.py
```

### Test 2: Full Integration Test

1. Create a user via admin panel
2. Create a project via admin panel
3. Assign the user to the project
4. Check the user's email inbox
5. Verify email received with correct information

## API Response Format

### Success with Email Sent:
```json
{
  "message": "Permission assigned successfully",
  "email_sent": true,
  "notification": "Email sent to user@example.com"
}
```

### Success but Email Failed:
```json
{
  "message": "Permission assigned successfully",
  "email_sent": false,
  "notification": "Failed to send email notification"
}
```

## Troubleshooting

### Issue 1: "SMTPAuthenticationError"
**Cause**: Invalid username/password or app password not configured
**Solution**: 
- Verify SMTP_USERNAME and SMTP_PASSWORD in `.env`
- For Gmail, ensure you're using an App Password, not regular password
- Check if 2-step verification is enabled (required for Gmail)

### Issue 2: "Connection refused" or "Timeout"
**Cause**: Firewall blocking SMTP port or wrong server
**Solution**:
- Verify SMTP_SERVER and SMTP_PORT are correct
- Check if your network/firewall allows outbound connections on port 587
- Try port 465 with SSL if 587 doesn't work

### Issue 3: Email not received
**Cause**: Email might be in spam or incorrect recipient email
**Solution**:
- Check spam/junk folder
- Verify user's email address in database is correct
- Check email service logs for errors

### Issue 4: HTML not rendering
**Cause**: Email client doesn't support HTML
**Solution**: The email includes plain text fallback automatically

## Security Best Practices

1. **Never commit .env file to version control**
   - Add `.env` to `.gitignore`
   
2. **Use App Passwords, not regular passwords**
   - Especially for Gmail/Google Workspace
   
3. **Limit email rate**
   - Consider implementing rate limiting if sending many emails
   
4. **Monitor email logs**
   - Check application logs for email sending status

## Code Safety & Non-Breaking Changes

### What Was NOT Changed:
✓ All existing API endpoints remain unchanged
✓ Database schema not modified
✓ Frontend code not affected
✓ User authentication flows untouched
✓ Project creation/deletion logic unchanged
✓ File upload functionality unchanged

### What WAS Changed (Safe Additions):
✓ Added new email service (completely isolated)
✓ Added helper functions to mongodb_crud.py (non-breaking additions)
✓ Enhanced `/admin/permissions/assign` endpoint **only** (backward compatible)
✓ Added email configuration to .env and config.py (optional settings)

### Graceful Degradation:
- If email configuration is incorrect or missing, **permission assignment still works**
- Email failure does not block project assignment
- Errors are logged but don't crash the application
- API returns clear status about email delivery

## Email Template Preview

The email looks like this:

```
🎯 Project Assignment Notification

Dear Test User,

You have been assigned to a new project in SteelFlow.

📁 Project Details
Project Name: Construction Project Alpha
Your Role: EDITOR
Assigned By: Admin Jack

🔑 Access Permissions
Based on your EDITOR role, you have the following permissions:
✓ View project drawings and details
✓ Upload and edit files
✗ Delete content
✗ Manage permissions

Next Steps:
1. Log in to SteelFlow using your credentials
2. Navigate to your projects dashboard
3. Select "Construction Project Alpha" to start working

If you have any questions, please contact your administrator.
```

## Monitoring & Logs

Email sending activity is logged in the application logs:

```
INFO: Email sent successfully to user@example.com
ERROR: Failed to send email to user@example.com: Connection refused
```

Check logs at runtime to monitor email delivery.

## Future Enhancements (Optional)

Consider these improvements:
1. Email templates for other events (project updates, file uploads)
2. User preferences for email notifications
3. Email queuing for better performance
4. Email delivery tracking
5. Custom email templates per organization

---

**All changes are backward compatible. No existing functionality has been broken.**
