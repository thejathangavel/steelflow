# 🚀 SteelFlow - MongoDB Edition

## Overview

SteelFlow has been successfully migrated from **SQLite + SQLAlchemy** to **MongoDB**! This provides better scalability, flexibility, and performance for managing your steel drawing workflow.

---

## 📚 Documentation

| Document | Description | When to Read |
|----------|-------------|--------------|
| **[MONGODB_QUICKSTART.md](MONGODB_QUICKSTART.md)** | Quick setup guide | **START HERE** |
| **[MONGODB_SUMMARY.md](MONGODB_SUMMARY.md)** | Migration overview | After quickstart |
| **[MONGODB_MIGRATION.md](MONGODB_MIGRATION.md)** | Detailed technical guide | For deep dive |
| **[MONGODB_ARCHITECTURE.md](MONGODB_ARCHITECTURE.md)** | System architecture | For understanding design |
| **[MONGODB_CHECKLIST.md](MONGODB_CHECKLIST.md)** | Progress tracking | To see what's done |

---

## ⚡ Quick Start (3 Steps)

### 1️⃣ Install MongoDB

**Windows:**
```bash
# Download from: https://www.mongodb.com/try/download/community
# Or use the installer script:
.\install_mongodb.bat
```

**Linux:**
```bash
sudo apt-get install mongodb
sudo systemctl start mongod
```

**Mac:**
```bash
brew install mongodb-community
brew services start mongodb-community
```

**Cloud (MongoDB Atlas):**
- Free tier available at https://www.mongodb.com/cloud/atlas

### 2️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ Run Application

```bash
python -m uvicorn app.main:app --reload
```

**That's it!** Your application is now running with MongoDB! 🎉

---

## 🔧 Configuration

Create a `.env` file in the backend directory:

```env
# MongoDB Connection
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=steelflow_db

# JWT Settings
SECRET_KEY=your-secret-key-here-change-this-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

For MongoDB Atlas (cloud):
```env
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
DATABASE_NAME=steelflow_db
```

---

## 📦 What Changed

### ✅ Completed
- ✅ MongoDB connection setup
- ✅ User authentication with MongoDB
- ✅ Pydantic models for data validation
- ✅ CRUD operations (async + sync)
- ✅ Automatic index creation
- ✅ Health check endpoint
- ✅ Default users creation
- ✅ Comprehensive documentation

### ⏳ Pending
- ⏳ Update `app/api/projects.py` (manual update needed)
- ⏳ Update frontend TypeScript interfaces
- ⏳ Comprehensive testing
- ⏳ Remove old SQL files

---

## 🎯 Default Users

The application creates these users automatically on first startup:

### Regular User
- **Username:** `admin`
- **Password:** `password123`
- **Email:** `admin@steelflow.com`

### Admin Users (RBAC)
- **Username:** `jack` / **Password:** `jack123`
- **Username:** `tom` / **Password:** `tom123`
- **Username:** `admin3` / **Password:** `admin123`

**⚠️ Change these passwords in production!**

---

## 🗄️ Database Structure

### Collections

1. **users** - Application users
2. **projects** - Project information
3. **drawings** - Drawing files metadata
4. **drawing_revisions** - Revision history
5. **admins** - Admin users (RBAC)
6. **permissions** - User permissions (RBAC)

### Indexes (Created Automatically)

- `users.username` (unique)
- `users.email` (unique)
- `projects.title`
- `projects.client_name`
- `drawings.project_id + drawings.drawing_no` (compound)
- `drawings.filename`

---

## 🔍 MongoDB Tools

### MongoDB Compass (Recommended)
Visual database browser with query builder and performance monitoring.

**Download:** https://www.mongodb.com/products/compass

### MongoDB Shell
```bash
mongosh                    # Connect to local MongoDB
use steelflow_db          # Switch to database
db.users.find()           # Query users
db.projects.find()        # Query projects
db.drawings.countDocuments()  # Count drawings
```

---

## 🧪 Testing

### Test Health Endpoint
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "database": "connected",
  "version": "2.0.0"
}
```

### Test Login
```bash
curl -X POST "http://localhost:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=password123"
```

Expected response:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer",
  "username": "admin"
}
```

---

## 📊 API Changes

### ID Format
**Before:** Integer IDs (1, 2, 3...)  
**After:** MongoDB ObjectIds as strings ("507f1f77bcf86cd799439011")

### Example API Responses

#### Create Project
```json
POST /projects/
{
  "title": "New Building",
  "client_name": "ABC Corp"
}

Response:
{
  "id": "507f1f77bcf86cd799439011",
  "title": "New Building",
  "client_name": "ABC Corp",
  "folder_path": "d:/steel/storage/new_building",
  "created_at": "2024-02-12T10:00:00"
}
```

#### Get Projects
```json
GET /projects/

Response:
[
  {
    "id": "507f1f77bcf86cd799439011",
    "title": "Project A",
    "client_name": "Client A",
    "folder_path": "d:/steel/storage/project_a",
    "created_at": "2024-02-12T10:00:00",
    "drawings": []
  }
]
```

---

## 🐛 Troubleshooting

### "Connection refused" Error
```
Error: Could not connect to MongoDB
```
**Solution:** Make sure MongoDB is running
```bash
# Windows
mongod

# Linux
sudo systemctl start mongod

# Check status
mongosh
```

### "Module not found" Error
```
ModuleNotFoundError: No module named 'motor'
```
**Solution:** Install dependencies
```bash
pip install -r requirements.txt
```

### "Invalid ObjectId" Error
```
Error: Invalid ObjectId
```
**Solution:** Make sure you're using string IDs, not integers
```python
# ❌ Wrong
project_id = 1

# ✅ Correct
project_id = "507f1f77bcf86cd799439011"
```

---

## 🔐 Security

### Production Checklist
- [ ] Change default passwords
- [ ] Use strong SECRET_KEY
- [ ] Enable MongoDB authentication
- [ ] Use HTTPS for API
- [ ] Whitelist IP addresses (MongoDB Atlas)
- [ ] Set up firewall rules
- [ ] Regular backups
- [ ] Monitor access logs

---

## 📈 Performance Tips

1. **Use Indexes** - Already created automatically
2. **Connection Pooling** - Handled by Motor
3. **Async Operations** - Use async endpoints
4. **Pagination** - Limit query results
5. **Projections** - Fetch only needed fields

---

## 💾 Backup & Restore

### Backup
```bash
mongodump --db steelflow_db --out /backup/$(date +%Y%m%d)
```

### Restore
```bash
mongorestore --db steelflow_db /backup/20240212/steelflow_db
```

### MongoDB Atlas
- Automated continuous backups
- Point-in-time recovery
- Cross-region replication

---

## 🚀 Deployment

### Local Development
```bash
python -m uvicorn app.main:app --reload
```

### Production (Gunicorn)
```bash
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Docker (Future)
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 📞 Support

### Documentation
- Start with `MONGODB_QUICKSTART.md`
- Check `MONGODB_CHECKLIST.md` for progress
- Read `MONGODB_MIGRATION.md` for details

### External Resources
- MongoDB Docs: https://docs.mongodb.com/
- Motor Docs: https://motor.readthedocs.io/
- FastAPI Docs: https://fastapi.tiangolo.com/

### Community
- MongoDB Community: https://www.mongodb.com/community
- FastAPI Discord: https://discord.gg/fastapi

---

## 🎯 Next Steps

1. ✅ Read `MONGODB_QUICKSTART.md`
2. ✅ Install MongoDB
3. ✅ Install dependencies
4. ✅ Run application
5. ⏳ Update `projects.py` API
6. ⏳ Update frontend
7. ⏳ Test all features
8. ⏳ Deploy to production

---

## 📝 Version History

### Version 2.0.0 (2024-02-12)
- ✨ Migrated to MongoDB
- ✨ Added async operations
- ✨ Improved performance
- ✨ Better scalability
- ✨ Comprehensive documentation

### Version 1.0.0 (Previous)
- SQLite + SQLAlchemy
- Basic CRUD operations
- File upload/download
- Excel report generation

---

## 🏆 Benefits of MongoDB

| Feature | SQLite | MongoDB |
|---------|--------|---------|
| **Scalability** | Vertical only | Horizontal + Vertical |
| **Schema** | Fixed | Flexible |
| **Performance** | Good for small data | Excellent for large data |
| **Replication** | Not supported | Built-in |
| **Cloud Ready** | No | Yes (Atlas) |
| **JSON Native** | No | Yes |
| **Aggregation** | Limited | Powerful |

---

## ✨ Features

- 🔐 **Secure Authentication** - JWT tokens with bcrypt
- 📁 **Project Management** - Create, read, update, delete
- 📄 **PDF Processing** - Automatic metadata extraction
- 📊 **Excel Reports** - Transmittal and drawing logs
- 👥 **RBAC System** - Role-based access control
- 🔍 **Search & Filter** - Fast queries with indexes
- 📈 **Scalable** - Horizontal scaling support
- ☁️ **Cloud Ready** - MongoDB Atlas integration

---

## 🎉 Congratulations!

You're now running SteelFlow with MongoDB! Enjoy the improved performance and scalability.

**Questions?** Check the documentation files or MongoDB's official docs.

**Ready to code?** Start with updating `projects.py` and testing your endpoints!

---

**Version:** 2.0.0  
**Database:** MongoDB  
**Status:** ✅ Core migration complete  
**Last Updated:** 2026-02-12
