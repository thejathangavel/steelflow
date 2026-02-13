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

def create_user_sync(username, email, password):
    print(f"Connecting to MongoDB at {MONGODB_URL}...")
    try:
        client = MongoClient(MONGODB_URL)
        db = client[DATABASE_NAME]
        
        # Check if user exists
        existing_user = db.users.find_one({"username": username})
        if existing_user:
            print(f"Error: User with username '{username}' already exists.")
            return

        existing_email = db.users.find_one({"email": email})
        if existing_email:
            print(f"Error: User with email '{email}' already exists.")
            return

        # Hash password
        print("Hashing password...")
        hashed_password = pwd_context.hash(password)
        
        # Create user document
        user_doc = {
            "username": username,
            "email": email,
            "password_hash": hashed_password,
            "hashed_password": hashed_password,  # redundant but safe for legacy code compatibility
            "status": "active",
            "created_at": datetime.datetime.utcnow(),
            "role": "user" # Basic user role
        }
        
        result = db.users.insert_one(user_doc)
        print(f"\n[SUCCESS] Created new USER account:")
        print(f"Username: {username}")
        print(f"Email: {email}")
        print(f"Password: {password}")
        print(f"ID: {result.inserted_id}")
        
    except Exception as e:
        print(f"\n[ERROR] Failed to create user: {e}")

if __name__ == "__main__":
    NEW_USER = "admin_master"
    NEW_EMAIL = "master@steelflow.com"
    NEW_PASS = "admin123"
    
    create_user_sync(NEW_USER, NEW_EMAIL, NEW_PASS)
