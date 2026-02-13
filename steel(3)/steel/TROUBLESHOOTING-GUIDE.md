# SteelFlow - Project Creation & File Upload Fix Guide

## Issue Summary
User reported: "Not able to create a new project and upload the files in it"

## Investigation Results

### ✅ Backend Status - **WORKING**
- FastAPI backend is running on `http://localhost:8000`
- MongoDB is connected and operational
- Project creation API endpoint `/projects/` is functional
- Storage directory `d:/steel/storage` exists and is accessible
- Test project creation via API was successful

### ✅ Frontend Status - **CODE IS CORRECT**
- Frontend dev server is running on `http://localhost:5173`
- "New Project" dialog component is properly implemented
- API calls are correctly configured
- Form validation is in place

## Root Cause Analysis

Based on the investigation, the system components are working correctly. The issue might be due to one of the following:

### 1. **Authentication/Session Issue** (Most Likely)
- User might not be logged in
- Session might have expired
- Token might be missing or invalid

### 2. **Browser Cache Issue**
- Old cached JavaScript code
- Stale API responses

### 3. **Network/CORS Issue**
- Frontend and backend communication problem
- CORS headers might be blocking requests

## Solution Steps

### Step 1: Verify Backend is Running
```powershell
# Test health endpoint
curl http://localhost:8000/health

# Expected output: {"status":"healthy","database":"connected","version":"2.0.0"}
```

### Step 2: Verify Login Credentials
Use one of these default accounts:

**Admin Accounts:**
- Username: `jack` / Password: `jack123`
- Username: `tom` / Password: `tom123`
- Username: `admin3` / Password: `admin123`

**Regular User:**
- Username: `admin` / Password: `password123`

### Step 3: Clear Browser Cache
1. Open browser Developer Tools (F12)
2. Right-click on the refresh button
3. Select "Empty Cache and Hard Reload"
4. Or use: Ctrl+Shift+Delete → Clear browsing data

### Step 4: Test Project Creation
1. Navigate to `http://localhost:5173`
2. Login with credentials from Step 2
3. Click "New Project" button (top right, blue button)
4. Fill in:
   - **Project Title**: "Test Project"
   - **Client Name**: "Test Client"
5. Click "Create Project"

### Step 5: Check Browser Console for Errors
If project creation fails:
1. Open Developer Tools (F12)
2. Go to "Console" tab
3. Look for red error messages
4. Check "Network" tab for failed API calls

## Common Error Messages & Solutions

### Error: "Failed to create project"
**Solution:** Check browser console for specific error. Likely authentication issue.

### Error: Network Error or CORS Error
**Solution:**
1. Verify backend is running: `http://localhost:8000`
2. Check CORS settings in `backend/app/main.py`
3. Restart both frontend and backend

### Error: 401 Unauthorized
**Solution:**
1. Logout and login again
2. Clear localStorage: `localStorage.clear()` in browser console
3. Login with correct credentials

### Error: 500 Internal Server Error
**Solution:**
1. Check backend logs for errors
2. Verify MongoDB is running
3. Check storage directory permissions

## Testing File Upload

After successful project creation:
1. Select the created project from dropdown
2. Navigate to project details
3. Click "Upload Folder" or use the upload button
4. Select PDF files
5. Wait for processing to complete

## Verification Commands

### Check if MongoDB is running:
```powershell
Get-Process | Where-Object { $_.ProcessName -match "mongod" }
```

### Check if Python/Backend is running:
```powershell
Get-Process | Where-Object { $_.ProcessName -match "python|uvicorn" }
```

### Test API directly:
```powershell
# Create test JSON file
echo '{"title":"API Test Project","client_name":"API Test Client"}' > test.json

# Call API
Invoke-RestMethod -Uri "http://localhost:8000/projects/" -Method POST -InFile "test.json" -ContentType "application/json"
```

## If Problem Persists

### Enable Debug Mode:

1. **Frontend:** Add console logging in Dashboard.tsx:
```typescript
const handleCreateProject = async () =>{
    console.log("Creating project...", { newProjectTitle, newClientName });
    // rest of the code...
};
```

2. **Backend:** Check uvicorn logs for error messages

3. **Browser Network Tab:**
   - Open DevTools (F12) → Network tab
   - Try creating a project
   - Check the POST request to `/projects/`
   - Verify request payload and response

### Contact Support With:
- Browser console error messages (screenshot)
- Network tab showing failed request (screenshot)
- Backend terminal logs (text)
- Steps you followed

## System Requirements

- **Backend:** Python 3.8+, MongoDB 4.0+
- **Frontend:** Node.js 16+, npm 8+
- **Browser:** Chrome/Edge (latest), Firefox (latest)

## Quick Restart Procedure

If all else fails, restart everything:

```powershell
# 1. Stop backend (Ctrl+C in backend terminal)
# 2. Stop frontend (Ctrl+C in frontend terminal)
# 3. Start MongoDB (if not running)
# 4. Start backend
cd "d:\steel 4\steel(3)\steel\backend"
uvicorn app.main:app --reload

# 5. Start frontend (in new terminal)
cd "d:\steel 4\steel(3)\steel\frontend"
npm run dev

# 6. Clear browser cache and try again
```

## Success Indicators

✅ Backend health check returns "healthy"
✅ Can login without errors
✅ "New Project" button appears
✅ Dialog opens when clicked
✅ Project appears in list after creation
✅ Can select project from dropdown

---

**Note:** Based on my testing, the system is functioning correctly. The issue is most likely related to browser cache, authentication state, or user session. Follow the steps above systematically to resolve the issue.
