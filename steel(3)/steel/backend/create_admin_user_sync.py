from pymongo import MongoClient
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

def create_admin_sync(username, email, password):
    print(f"Connecting to MongoDB at {MONGODB_URL}...")
    try:
        client = MongoClient(MONGODB_URL)
        db = client[DATABASE_NAME]
        
        # Check if admin exists
        existing_admin = db.admins.find_one({"username": username})
        if existing_admin:
            print(f"Error: Admin with username '{username}' already exists.")
            return

        existing_email = db.admins.find_one({"email": email})
        if existing_email:
            print(f"Error: Admin with email '{email}' already exists.")
            return

        # Hash password
        print("Hashing password...")
        hashed_password = pwd_context.hash(password)
        
        # Create admin document
        admin_doc = {
            "username": username,
            "email": email,
            "password_hash": hashed_password,
            "hashed_password": hashed_password,  # redundant but safe for legacy code
            "status": "active",
            "created_at": datetime.datetime.utcnow(),
            "created_by": "manual_script"
        }
        
        result = db.admins.insert_one(admin_doc)
        print(f"\n[SUCCESS] Created new admin user:")
        print(f"Username: {username}")
        print(f"Email: {email}")
        print(f"Password: {password}")
        print(f"ID: {result.inserted_id}")
        
    except Exception as e:
        print(f"\n[ERROR] Failed to create admin: {e}")

if __name__ == "__main__":
    # You can change these values
    NEW_USER = "admin_master"
    NEW_EMAIL = "master@steelflow.com"
    NEW_PASS = "admin123"
    
    create_admin_sync(NEW_USER, NEW_EMAIL, NEW_PASS)
