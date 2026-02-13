from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "steel_db")

def list_admins():
    try:
        client = MongoClient(MONGODB_URL)
        db = client[DATABASE_NAME]
        admins = list(db.admins.find({}, {"username": 1, "email": 1, "status": 1, "_id": 0}))
        
        print(f"Found {len(admins)} admins:")
        for admin in admins:
            print(f"- Username: {admin.get('username')}")
            print(f"  Email: {admin.get('email')}")
            print(f"  Status: {admin.get('status')}")
            print("---")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    list_admins()
