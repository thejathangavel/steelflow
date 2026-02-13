# 🚀 Email Notification - Quick Start Guide

## ⚡ 3-Minute Setup

### Step 1: Configure Email (2 minutes)

Edit `backend/.env` file:

```env
# Replace these with your actual email settings
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=youremail@gmail.com
SMTP_PASSWORD=your_app_password_here
SMTP_FROM_EMAIL=noreply@steelflow.com
```

**For Gmail:**
1. Go to https://myaccount.google.com/apppasswords
2. Create app password for "Mail"
3. Copy the 16-character password
4. Paste it in `SMTP_PASSWORD`

### Step 2: Test Email (1 minute)

```bash
cd backend
python test_email_notification.py
```

Enter your email address when prompted and check your inbox!

### Step 3: Use the Feature

1. Login as admin
2. Go to admin dashboard
3. Assign a project to a user
4. User receives email notification automatically! 📧

---

## 📧 What the Email Looks Like

Users receive a professional email with:
- ✅ Project name
- ✅ Their role (viewer/editor/admin)
- ✅ Admin who assigned them
- ✅ Clear permissions list
- ✅ Instructions to get started

---

## 🔧 How It Works

```
Admin assigns project → API endpoint → Email sent to user
```

**API Endpoint:**
```
POST /admin/permissions/assign
{
  "user_id": "user123",
  "project_id": "project456",
  "role": "editor"
}
```

**Response:**
```json
{
  "message": "Permission assigned successfully",
  "email_sent": true,
  "notification": "Email sent to user@example.com"
}
```

---

## ✅ Safety Features

- ✅ **No breaking changes** - everything else works as before
- ✅ **Graceful failure** - if email fails, permission still assigns
- ✅ **Error logging** - all issues are logged for debugging
- ✅ **Backward compatible** - old API clients still work

---

## 📚 Full Documentation

For detailed information, see:
- **Configuration**: `EMAIL_NOTIFICATION_GUIDE.md`
- **Implementation**: `EMAIL_FEATURE_SUMMARY.md`
- **Verification**: `EMAIL_VERIFICATION_REPORT.md`

---

## 🆘 Troubleshooting

### Email not sending?
1. Check SMTP settings in `.env`
2. For Gmail: Use app password, not regular password
3. Check spam/junk folder
4. Run test script to diagnose: `python test_email_notification.py`

### Still not working?
1. Check backend logs for error messages
2. Verify SMTP server and port are correct
3. Ensure firewall allows port 587
4. Try different email provider

---

## 🎯 That's It!

Your email notification feature is ready to use.

**Quick recap:**
1. ✅ Configure `.env` file
2. ✅ Test with test script
3. ✅ Assign project to user
4. ✅ User receives email

**Need help?** See detailed guides in the documentation files.
