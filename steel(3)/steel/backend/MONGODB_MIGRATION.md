# MongoDB Migration Guide for SteelFlow

## Overview
This guide documents the complete migration from SQLite/SQLAlchemy to MongoDB for the SteelFlow application.

## What Changed

### 1. Database Layer
- **Removed**: SQLite + SQLAlchemy
- **Added**: MongoDB with Motor (async) and PyMongo (sync)

### 2. New Files Created
```
app/db/
├── mongodb.py          # MongoDB connection (replaces database.py)
├── models_mongo.py     # Pydantic models (replaces models.py)
└── crud_mongo.py       # MongoDB CRUD operations (replaces crud.py)
```

### 3. Updated Files
- `app/schemas.py` - Changed ID types from `int` to `str` for MongoDB ObjectIds
- `app/main.py` - Updated to use MongoDB instead of SQLAlchemy
- `app/api/auth.py` - Updated to use MongoDB CRUD
- `app/api/projects.py` - Updated to use MongoDB CRUD

## MongoDB Connection String

### Default (Local)
```python
MONGODB_URL = "mongodb://localhost:27017"
DATABASE_NAME = "steelflow_db"
```

### MongoDB Atlas (Cloud)
```python
MONGODB_URL = "mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority"
DATABASE_NAME = "steelflow_db"
```

### Environment Variables
Create a `.env` file:
```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=steelflow_db
```

## Installation

### 1. Install MongoDB Dependencies
```bash
pip install motor pymongo python-dotenv
```

### 2. Remove SQLAlchemy (Optional)
```bash
pip uninstall sqlalchemy
```

### 3. Install MongoDB Server

#### Windows
Download from: https://www.mongodb.com/try/download/community
Or use MongoDB Atlas (cloud): https://www.mongodb.com/cloud/atlas

#### Linux/Mac
```bash
# Ubuntu/Debian
sudo apt-get install mongodb

# Mac
brew install mongodb-community
```

### 4. Start MongoDB
```bash
# Windows
mongod

# Linux/Mac
sudo systemctl start mongod
```

## Database Schema

### Collections

#### 1. users
```json
{
  "_id": ObjectId,
  "username": "string (unique)",
  "email": "string (unique, optional)",
  "hashed_password": "string",
  "created_at": "datetime"
}
```

#### 2. projects
```json
{
  "_id": ObjectId,
  "title": "string",
  "client_name": "string",
  "folder_path": "string",
  "created_at": "datetime"
}
```

#### 3. drawings
```json
{
  "_id": ObjectId,
  "project_id": "string (ObjectId ref)",
  "filename": "string",
  "drawing_no": "string",
  "revision_no": "string",
  "description": "string",
  "drawing_type": "PART|SHOP|ERECTION|UNKNOWN",
  "subfolder": "string",
  "status": "string",
  "drawing_date": "string",
  "created_at": "datetime"
}
```

#### 4. drawing_revisions
```json
{
  "_id": ObjectId,
  "drawing_id": "string (ObjectId ref)",
  "project_id": "string (ObjectId ref)",
  "revision_no": "string",
  "drawing_date": "string",
  "status": "string",
  "filename": "string",
  "created_at": "datetime"
}
```

#### 5. admins (RBAC)
```json
{
  "_id": ObjectId,
  "username": "string (unique)",
  "email": "string (unique)",
  "password_hash": "string",
  "status": "active|disabled",
  "created_by": "string",
  "created_at": "datetime"
}
```

#### 6. permissions (RBAC)
```json
{
  "_id": ObjectId,
  "user_id": "string (ObjectId ref)",
  "project_id": "string (ObjectId ref)",
  "role": "viewer|editor|admin",
  "assigned_by": "string (ObjectId ref)",
  "assigned_at": "datetime"
}
```

## Indexes Created Automatically

The system automatically creates these indexes on startup:

```python
# Users
users.username (unique)
users.email (unique)

# Projects
projects.title
projects.client_name
projects.created_at

# Drawings
drawings.project_id + drawings.drawing_no (compound)
drawings.project_id
drawings.drawing_no
drawings.filename
```

## API Changes

### ID Format Change
- **Before**: Integer IDs (1, 2, 3...)
- **After**: MongoDB ObjectIds as strings ("507f1f77bcf86cd799439011")

### Example API Calls

#### Create Project
```bash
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
  "folder_path": "/path/to/folder",
  "created_at": "2024-02-12T10:00:00"
}
```

#### Get Project
```bash
GET /projects/507f1f77bcf86cd799439011
```

#### Upload Files
```bash
POST /projects/507f1f77bcf86cd799439011/upload
```

## Migration from Existing SQLite Data

If you have existing data in SQLite, use this migration script:

```python
# migration_script.py
import sqlite3
from pymongo import MongoClient
from datetime import datetime

# Connect to SQLite
sqlite_conn = sqlite3.connect('sql_app.db')
sqlite_cursor = sqlite_conn.cursor()

# Connect to MongoDB
mongo_client = MongoClient('mongodb://localhost:27017')
mongo_db = mongo_client['steelflow_db']

# Migrate Users
sqlite_cursor.execute("SELECT id, username, hashed_password FROM users")
for row in sqlite_cursor.fetchall():
    mongo_db.users.insert_one({
        "username": row[1],
        "hashed_password": row[2],
        "created_at": datetime.utcnow()
    })

# Migrate Projects
sqlite_cursor.execute("SELECT id, title, client_name, folder_path, created_at FROM projects")
project_id_map = {}
for row in sqlite_cursor.fetchall():
    result = mongo_db.projects.insert_one({
        "title": row[1],
        "client_name": row[2],
        "folder_path": row[3],
        "created_at": datetime.fromisoformat(row[4]) if row[4] else datetime.utcnow()
    })
    project_id_map[row[0]] = str(result.inserted_id)

# Migrate Drawings
sqlite_cursor.execute("""
    SELECT id, project_id, filename, drawing_no, revision_no, 
           description, drawing_type, subfolder, status, drawing_date, created_at 
    FROM drawings
""")
drawing_id_map = {}
for row in sqlite_cursor.fetchall():
    result = mongo_db.drawings.insert_one({
        "project_id": project_id_map.get(row[1]),
        "filename": row[2],
        "drawing_no": row[3],
        "revision_no": row[4],
        "description": row[5],
        "drawing_type": row[6],
        "subfolder": row[7],
        "status": row[8],
        "drawing_date": row[9],
        "created_at": datetime.fromisoformat(row[10]) if row[10] else datetime.utcnow()
    })
    drawing_id_map[row[0]] = str(result.inserted_id)

# Migrate Drawing Revisions
sqlite_cursor.execute("""
    SELECT drawing_id, revision_no, drawing_date, status, filename, created_at 
    FROM drawing_revisions
""")
for row in sqlite_cursor.fetchall():
    drawing_id = drawing_id_map.get(row[0])
    if drawing_id:
        # Get project_id from drawing
        drawing = mongo_db.drawings.find_one({"_id": ObjectId(drawing_id)})
        mongo_db.drawing_revisions.insert_one({
            "drawing_id": drawing_id,
            "project_id": drawing["project_id"] if drawing else None,
            "revision_no": row[1],
            "drawing_date": row[2],
            "status": row[3],
            "filename": row[4],
            "created_at": datetime.fromisoformat(row[5]) if row[5] else datetime.utcnow()
        })

print("Migration completed!")
sqlite_conn.close()
mongo_client.close()
```

## Testing

### 1. Test MongoDB Connection
```python
from app.db.mongodb import connect_to_mongo, get_database
import asyncio

async def test():
    await connect_to_mongo()
    db = await get_database()
    result = await db.users.find_one()
    print(result)

asyncio.run(test())
```

### 2. Test CRUD Operations
```python
from app.db.crud_mongo import create_user_sync, get_user_by_username_sync
from app.db.mongodb import get_sync_database
from app.schemas import UserCreate

db = get_sync_database()
user = create_user_sync(db, UserCreate(username="test", password="test123"))
print(user)

found = get_user_by_username_sync(db, "test")
print(found)
```

## Troubleshooting

### Connection Refused
```
Error: Could not connect to MongoDB: [Errno 111] Connection refused
```
**Solution**: Make sure MongoDB is running:
```bash
sudo systemctl start mongod  # Linux
mongod  # Windows
```

### Authentication Failed
```
Error: Authentication failed
```
**Solution**: Update connection string with credentials:
```python
MONGODB_URL = "mongodb://username:password@localhost:27017"
```

### Index Creation Failed
```
Error: Index already exists with different options
```
**Solution**: Drop and recreate indexes:
```python
await db.users.drop_indexes()
await db.projects.drop_indexes()
await db.drawings.drop_indexes()
```

## Performance Tips

1. **Use Indexes**: The system creates indexes automatically, but you can add more:
```python
await db.drawings.create_index([("drawing_type", 1), ("status", 1)])
```

2. **Batch Operations**: Use `insert_many` for bulk inserts:
```python
await db.drawings.insert_many(drawing_list)
```

3. **Projection**: Only fetch needed fields:
```python
await db.projects.find({}, {"title": 1, "client_name": 1})
```

4. **Connection Pooling**: Motor handles this automatically

## Backup and Restore

### Backup
```bash
mongodump --db steelflow_db --out /backup/path
```

### Restore
```bash
mongorestore --db steelflow_db /backup/path/steelflow_db
```

## Next Steps

1. ✅ MongoDB connection configured
2. ✅ Models migrated to Pydantic
3. ✅ CRUD operations implemented
4. ⏳ Update all API endpoints (in progress)
5. ⏳ Update frontend to handle string IDs
6. ⏳ Test all functionality
7. ⏳ Remove old SQLite files

## Support

For issues or questions:
- MongoDB Documentation: https://docs.mongodb.com/
- Motor Documentation: https://motor.readthedocs.io/
- PyMongo Documentation: https://pymongo.readthedocs.io/
