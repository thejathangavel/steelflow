# 🔧 Email Configuration Fix Guide

## ❌ Problem: "Failed to send email" Error

You're seeing this error because the SMTP email settings in your `.env` file are not configured with real credentials yet.

---

## ✅ Solution: Configure SMTP Settings

### **Step 1: Choose an Email Provider**

#### **Option A: Gmail (Recommended for Testing)**

1. **Go to Google Account Settings**:
   - Visit: https://myaccount.google.com/apppasswords
   - Login with your Gmail account

2. **Enable 2-Step Verification** (if not enabled):
   - Go to: https://myaccount.google.com/security
   - Enable "2-Step Verification"

3. **Create App Password**:
   - Go back to: https://myaccount.google.com/apppasswords
   - Select app: "Mail"
   - Select device: "Windows Computer"
   - Click "Generate"
   - Copy the **16-character password** (example: `abcd efgh ijkl mnop`)

4. **Update `.env` file**:
   ```env
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=youremail@gmail.com
   SMTP_PASSWORD=abcdefghijklmnop
   SMTP_FROM_EMAIL=youremail@gmail.com
   ```
   Replace `youremail@gmail.com` with your actual Gmail address and paste the 16-character app password (remove spaces).

#### **Option B: Outlook/Hotmail**

```env
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
SMTP_USERNAME=youremail@outlook.com
SMTP_PASSWORD=your_password
SMTP_FROM_EMAIL=youremail@outlook.com
```

#### **Option C: Yahoo Mail**

```env
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587
SMTP_USERNAME=youremail@yahoo.com
SMTP_PASSWORD=your_app_password
SMTP_FROM_EMAIL=youremail@yahoo.com
```

---

### **Step 2: Edit the .env File**

1. Open: `d:\steel 4\steel(3)\steel\backend\.env`
2. Replace the placeholders:
   - `your_actual_gmail@gmail.com` → Your real email
   - `your_16_character_app_password_here` → Your app password
3. **Save the file**

**Example (with real values)**:
```env
# Email Configuration (SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=john.doe@gmail.com
SMTP_PASSWORD=abcdefghijklmnop
SMTP_FROM_EMAIL=john.doe@gmail.com
```

---

### **Step 3: Restart the Backend Server**

After updating `.env`, you MUST restart the backend:

```bash
cd "d:\steel 4\steel(3)\steel\backend"
.\run_server.bat
```

Or if using the `npm run dev` command, it should auto-reload.

---

### **Step 4: Test the Email**

1. Go to Admin Dashboard
2. Click "Send Email" button on a user
3. Check your terminal/console for any error messages
4. Check the user's inbox (and spam folder)

---

## 🧪 Test Your SMTP Configuration

Run this test script to verify your email settings:

```bash
cd "d:\steel 4\steel(3)\steel\backend"
python test_email_notification.py
```

This will:
1. Check if your SMTP configuration is valid
2. Send a test email to an address you specify
3. Show any errors

---

## 🔍 Common Issues & Solutions

### Issue 1: "Authentication failed"
**Solution**: 
- For Gmail: Make sure you're using App Password, not your regular password
- Check that 2-Step Verification is enabled
- Make sure there are no spaces in the app password

### Issue 2: "Connection refused" or "Timeout"
**Solution**:
- Check your internet connection
- Verify SMTP_SERVER and SMTP_PORT are correct
- Firewall might be blocking port 587
- Try port 465 with SSL instead

### Issue 3: "Sender address rejected"
**Solution**:
- Make sure SMTP_FROM_EMAIL matches SMTP_USERNAME
- For Gmail: Use the same email address for both

### Issue 4: Email goes to spam
**Solution**:
- This is normal for testing
- Check the spam/junk folder
- Mark as "Not Spam" to train the filter

---

## 📋 Quick Checklist

Before testing, make sure:
- [ ] `.env` file has real email address (not placeholder)
- [ ] `.env` file has real app password (not placeholder)
- [ ] App password has no spaces (remove them)
- [ ] For Gmail: 2-Step Verification is enabled
- [ ] For Gmail: App Password is generated
- [ ] Backend server has been restarted after changing `.env`
- [ ] SMTP_FROM_EMAIL matches SMTP_USERNAME

---

## 🎯 Example: Gmail Configuration

**Your `.env` file should look like this**:

```env
# MongoDB Configuration
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=steelflow_db

# JWT Security Settings
SECRET_KEY=steelflow-secret-key-change-this-in-production-2024
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Email Configuration (SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=john.doe@gmail.com
SMTP_PASSWORD=abcdefghijklmnop
SMTP_FROM_EMAIL=john.doe@gmail.com
```

(Replace `john.doe@gmail.com` and `abcdefghijklmnop` with your actual values)

---

## 📞 Still Getting Errors?

If you're still seeing "Failed to send email":

1. **Check backend console** for detailed error message
2. **Run the test script**:
   ```bash
   python test_email_notification.py
   ```
3. **Look at the error output** - it will tell you exactly what's wrong

---

## 🔐 Security Notes

- **Never commit `.env` file** to Git (it's already in `.gitignore`)
- **Use App Passwords**, not your actual email password
- **Don't share** your app password
- For production, use a dedicated email service (SendGrid, Mailgun, etc.)

---

**Need help?** Check the detailed guide: `EMAIL_NOTIFICATION_GUIDE.md`
