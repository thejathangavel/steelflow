import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import requests
import json
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "steel_db")

async def check_mongo():
    print(f"Connecting to MongoDB at {MONGODB_URL}...")
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client[DATABASE_NAME]
    
    count = await db.admins.count_documents({})
    print(f"Total admins in DB: {count}")
    
    cursor = db.admins.find({})
    admins = await cursor.to_list(length=100)
    print("Admins in DB:")
    for admin in admins:
        print(f" - {admin.get('username')} ({admin.get('email')}, status={admin.get('status')})")

def check_api():
    print("\nChecking API endpoint...")
    try:
        response = requests.get("http://localhost:8000/api/admin/list")
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Response Data ({len(data)} items):")
            print(json.dumps(data, indent=2))
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"API Request Failed: {e}")

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(check_mongo())
    check_api()
