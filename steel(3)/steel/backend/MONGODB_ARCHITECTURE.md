# SteelFlow MongoDB Architecture

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React)                         │
│                                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │Dashboard │  │ Projects │  │ Settings │  │   Auth   │       │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘       │
│       │             │              │             │              │
│       └─────────────┴──────────────┴─────────────┘              │
│                         │                                        │
│                    HTTP/REST API                                 │
└─────────────────────────┼────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND (FastAPI)                           │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                     API Routes                            │  │
│  │  ┌──────┐  ┌─────────┐  ┌──────┐  ┌────────┐  ┌──────┐ │  │
│  │  │ Auth │  │Projects │  │ Users│  │ Admins │  │Notif.│ │  │
│  │  └──┬───┘  └────┬────┘  └──┬───┘  └───┬────┘  └──┬───┘ │  │
│  └─────┼───────────┼──────────┼──────────┼──────────┼──────┘  │
│        │           │          │          │          │          │
│        └───────────┴──────────┴──────────┴──────────┘          │
│                              │                                  │
│  ┌───────────────────────────┼──────────────────────────────┐  │
│  │              MongoDB CRUD Layer                           │  │
│  │                                                            │  │
│  │  ┌─────────────────────────────────────────────────────┐ │  │
│  │  │           crud_mongo.py                             │ │  │
│  │  │                                                      │ │  │
│  │  │  • get_user_by_username()                          │ │  │
│  │  │  • create_project()                                │ │  │
│  │  │  • get_project_drawings()                          │ │  │
│  │  │  • create_drawing()                                │ │  │
│  │  │  • create_revision()                               │ │  │
│  │  │  • ... (async + sync versions)                     │ │  │
│  │  └─────────────────────────────────────────────────────┘ │  │
│  └───────────────────────────┬──────────────────────────────┘  │
│                              │                                  │
│  ┌───────────────────────────┼──────────────────────────────┐  │
│  │          MongoDB Connection Layer                         │  │
│  │                                                            │  │
│  │  ┌────────────────────┐  ┌────────────────────┐          │  │
│  │  │  Async Client      │  │   Sync Client      │          │  │
│  │  │  (Motor)           │  │   (PyMongo)        │          │  │
│  │  │                    │  │                    │          │  │
│  │  │  • FastAPI routes  │  │  • File processing │          │  │
│  │  │  • Async ops       │  │  • Blocking ops    │          │  │
│  │  └────────────────────┘  └────────────────────┘          │  │
│  └───────────────────────────┬──────────────────────────────┘  │
└────────────────────────────────┼─────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                      MongoDB Database                            │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │    users     │  │   projects   │  │   drawings   │          │
│  ├──────────────┤  ├──────────────┤  ├──────────────┤          │
│  │ _id          │  │ _id          │  │ _id          │          │
│  │ username     │  │ title        │  │ project_id   │          │
│  │ email        │  │ client_name  │  │ drawing_no   │          │
│  │ hashed_pwd   │  │ folder_path  │  │ filename     │          │
│  │ created_at   │  │ created_at   │  │ revision_no  │          │
│  └──────────────┘  └──────────────┘  │ description  │          │
│                                       │ drawing_type │          │
│  ┌──────────────┐  ┌──────────────┐  │ status       │          │
│  │   admins     │  │ permissions  │  │ created_at   │          │
│  ├──────────────┤  ├──────────────┤  └──────────────┘          │
│  │ _id          │  │ _id          │                             │
│  │ username     │  │ user_id      │  ┌──────────────┐          │
│  │ email        │  │ project_id   │  │  revisions   │          │
│  │ password_hash│  │ role         │  ├──────────────┤          │
│  │ status       │  │ assigned_by  │  │ _id          │          │
│  │ created_at   │  │ assigned_at  │  │ drawing_id   │          │
│  └──────────────┘  └──────────────┘  │ revision_no  │          │
│                                       │ drawing_date │          │
│                                       │ status       │          │
│                                       │ filename     │          │
│                                       │ created_at   │          │
│                                       └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. User Login Flow
```
User enters credentials
    ↓
Frontend → POST /auth/token
    ↓
Backend validates with MongoDB
    ↓
MongoDB: users.find_one({username: "..."})
    ↓
Backend generates JWT token
    ↓
Frontend stores token
    ↓
All subsequent requests include token
```

### 2. Create Project Flow
```
User creates project
    ↓
Frontend → POST /projects/
    ↓
Backend creates folder on disk
    ↓
crud_mongo.create_project()
    ↓
MongoDB: projects.insert_one({...})
    ↓
Returns project with ObjectId
    ↓
Frontend displays new project
```

### 3. Upload Files Flow
```
User uploads PDF files
    ↓
Frontend → POST /projects/{id}/upload
    ↓
Backend saves files to disk
    ↓
Parallel PDF extraction (ThreadPool)
    ↓
For each file:
  - Extract metadata
  - Check if drawing exists
  - Create or update drawing
  - Create revision records
    ↓
MongoDB operations:
  - drawings.find_one() or insert_one()
  - drawing_revisions.insert_one()
    ↓
Generate Excel reports
    ↓
Return upload summary
```

### 4. View Dashboard Flow
```
User opens dashboard
    ↓
Frontend → GET /projects/
    ↓
crud_mongo.get_projects()
    ↓
MongoDB: projects.find().sort().limit()
    ↓
For each project:
  - Get drawing count
  - Get latest activity
    ↓
Return aggregated data
    ↓
Frontend displays statistics
```

## File Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── auth.py          ✅ Updated for MongoDB
│   │   ├── projects.py      ⏳ Needs manual update
│   │   ├── admin.py         (Uses MongoDB already)
│   │   ├── users.py         (Uses MongoDB already)
│   │   └── notifications.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   │
│   ├── db/
│   │   ├── mongodb.py       ✅ NEW - Connection manager
│   │   ├── models_mongo.py  ✅ NEW - Pydantic models
│   │   ├── crud_mongo.py    ✅ NEW - CRUD operations
│   │   ├── database.py      ❌ OLD - Can be removed
│   │   ├── models.py        ❌ OLD - Can be removed
│   │   └── mongodb_models.py (RBAC models)
│   │
│   ├── services/
│   │   ├── extraction_service.py
│   │   ├── extraction_parser.py
│   │   └── excel_manager.py
│   │
│   ├── main.py              ✅ Updated for MongoDB
│   ├── schemas.py           ✅ Updated for MongoDB
│   └── crud.py              ❌ OLD - Can be removed
│
├── requirements.txt         ✅ Updated with MongoDB deps
├── MONGODB_SUMMARY.md       ✅ This overview
├── MONGODB_QUICKSTART.md    ✅ Quick start guide
└── MONGODB_MIGRATION.md     ✅ Detailed migration guide
```

## Technology Stack

### Before Migration
```
┌─────────────┐
│   FastAPI   │
├─────────────┤
│ SQLAlchemy  │  ← ORM Layer
├─────────────┤
│   SQLite    │  ← Database
└─────────────┘
```

### After Migration
```
┌─────────────┐
│   FastAPI   │
├─────────────┤
│   Pydantic  │  ← Validation Layer
├─────────────┤
│Motor/PyMongo│  ← Driver Layer
├─────────────┤
│   MongoDB   │  ← Database
└─────────────┘
```

## Key Components

### 1. Connection Manager (`mongodb.py`)
- Manages async (Motor) and sync (PyMongo) clients
- Creates database indexes on startup
- Provides dependency injection for FastAPI

### 2. Models (`models_mongo.py`)
- Pydantic models for data validation
- Custom ObjectId handling
- Enum definitions (DrawingType, etc.)

### 3. CRUD Operations (`crud_mongo.py`)
- Async versions for API endpoints
- Sync versions for blocking operations
- Handles relationships (drawings ↔ revisions)

### 4. Schemas (`schemas.py`)
- API request/response models
- Converts MongoDB documents to API responses
- Handles ObjectId → string conversion

## MongoDB Features Used

### 1. Indexes
```python
# Automatically created on startup
users.username (unique)
users.email (unique)
projects.title
drawings.project_id + drawings.drawing_no (compound)
```

### 2. Queries
```python
# Find one
db.users.find_one({"username": "admin"})

# Find many with pagination
db.projects.find().sort("created_at", -1).skip(0).limit(10)

# Complex query
db.drawings.find({
    "project_id": project_id,
    "drawing_type": "SHOP"
})
```

### 3. Updates
```python
# Update one
db.drawings.update_one(
    {"_id": ObjectId(drawing_id)},
    {"$set": {"status": "Approved"}}
)

# Update many
db.drawings.update_many(
    {"project_id": project_id},
    {"$set": {"status": "Active"}}
)
```

### 4. Aggregation (Future Enhancement)
```python
# Get project statistics
pipeline = [
    {"$match": {"project_id": project_id}},
    {"$group": {
        "_id": "$drawing_type",
        "count": {"$sum": 1}
    }}
]
stats = await db.drawings.aggregate(pipeline).to_list()
```

## Performance Considerations

### 1. Indexes
✅ Created automatically for common queries
✅ Compound index on project_id + drawing_no

### 2. Connection Pooling
✅ Motor handles connection pooling automatically
✅ Configurable pool size

### 3. Async Operations
✅ Non-blocking I/O for API endpoints
✅ Sync operations for CPU-bound tasks

### 4. Query Optimization
✅ Use projections to fetch only needed fields
✅ Use pagination for large result sets

## Security

### 1. Authentication
- JWT tokens with expiration
- Password hashing with bcrypt
- Secure token storage

### 2. Authorization (RBAC)
- Admin users in separate collection
- Permission-based access control
- Role-based permissions (viewer, editor, admin)

### 3. Database Security
- Connection string in environment variables
- No hardcoded credentials
- MongoDB authentication (optional)

## Scalability

### Horizontal Scaling
```
┌──────────┐  ┌──────────┐  ┌──────────┐
│FastAPI #1│  │FastAPI #2│  │FastAPI #3│
└────┬─────┘  └────┬─────┘  └────┬─────┘
     │            │            │
     └────────────┴────────────┘
                  │
         ┌────────┴────────┐
         │  Load Balancer  │
         └────────┬────────┘
                  │
         ┌────────┴────────┐
         │  MongoDB Cluster│
         │  (Replica Set)  │
         └─────────────────┘
```

### Vertical Scaling
- Increase MongoDB server resources
- Add more RAM for larger working set
- Use SSD for better I/O performance

## Monitoring

### MongoDB Compass
- Visual query builder
- Performance metrics
- Index usage statistics

### MongoDB Atlas (Cloud)
- Real-time performance monitoring
- Automated backups
- Alerts and notifications

### Application Logs
```python
# Startup logs show:
✓ Connected to MongoDB
✓ Database indexes created
✓ Default users created
```

## Backup Strategy

### 1. mongodump (Recommended)
```bash
# Backup
mongodump --db steelflow_db --out /backup/$(date +%Y%m%d)

# Restore
mongorestore --db steelflow_db /backup/20240212/steelflow_db
```

### 2. MongoDB Atlas (Cloud)
- Automated continuous backups
- Point-in-time recovery
- Cross-region replication

### 3. File System Backup
- Backup project folders separately
- Sync to cloud storage (S3, Google Drive)

---

**Architecture Version**: 2.0.0  
**Last Updated**: 2026-02-12  
**Database**: MongoDB  
**Status**: ✅ Core migration complete, projects.py pending
