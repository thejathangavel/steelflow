import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
import os
from dotenv import load_dotenv
import datetime

# Load environment variables
load_dotenv()
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "steel_db")

# Password hashing context
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

async def create_admin(username, email, password):
    print(f"Connecting to MongoDB at {MONGODB_URL}...")
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    
    # Check if admin exists
    existing_admin = await db.admins.find_one({"username": username})
    if existing_admin:
        print(f"Error: Admin with username '{username}' already exists.")
        return

    existing_email = await db.admins.find_one({"email": email})
    if existing_email:
        print(f"Error: Admin with email '{email}' already exists.")
        return

    # Hash password
    hashed_password = pwd_context.hash(password)
    
    # Create admin document
    admin_doc = {
        "username": username,
        "email": email,
        # Using both keys for compatibility as per recent fixes
        "password_hash": hashed_password,
        "hashed_password": hashed_password,
        "status": "active",
        "created_at": datetime.datetime.utcnow(),
        "created_by": "manual_script"
    }
    
    result = await db.admins.insert_one(admin_doc)
    print(f"Successfully created admin user:")
    print(f"Username: {username}")
    print(f"Email: {email}")
    print(f"Password: {password}")
    print(f"ID: {result.inserted_id}")

if __name__ == "__main__":
    # You can change these values
    NEW_USER = "admin_master"
    NEW_EMAIL = "master@steelflow.com"
    NEW_PASS = "admin123"
    
    loop = asyncio.get_event_loop()
    loop.run_until_complete(create_admin(NEW_USER, NEW_EMAIL, NEW_PASS))
