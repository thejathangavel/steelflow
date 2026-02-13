"""
Test MongoDB Connection and API
"""
import requests
import json

BASE_URL = "http://localhost:8000"

print("="*80)
print("Testing SteelFlow MongoDB API")
print("="*80)
print()

# Test 1: Root endpoint
print("[1/4] Testing root endpoint...")
try:
    response = requests.get(f"{BASE_URL}/")
    print(f"✓ Status: {response.status_code}")
    print(f"✓ Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"✗ Error: {e}")
print()

# Test 2: Health check
print("[2/4] Testing health check...")
try:
    response = requests.get(f"{BASE_URL}/health")
    print(f"✓ Status: {response.status_code}")
    print(f"✓ Response: {json.dumps(response.json(), indent=2)}")
except Exception as e:
    print(f"✗ Error: {e}")
print()

# Test 3: Login
print("[3/4] Testing login...")
try:
    response = requests.post(
        f"{BASE_URL}/auth/token",
        data={"username": "admin", "password": "password123"}
    )
    print(f"✓ Status: {response.status_code}")
    if response.status_code == 200:
        token_data = response.json()
        print(f"✓ Access token received: {token_data['access_token'][:50]}...")
        print(f"✓ Token type: {token_data['token_type']}")
        access_token = token_data['access_token']
    else:
        print(f"✗ Response: {response.text}")
        access_token = None
except Exception as e:
    print(f"✗ Error: {e}")
    access_token = None
print()

# Test 4: Get projects (requires authentication)
if access_token:
    print("[4/4] Testing get projects...")
    try:
        headers = {"Authorization": f"Bearer {access_token}"}
        response = requests.get(f"{BASE_URL}/projects/", headers=headers)
        print(f"✓ Status: {response.status_code}")
        projects = response.json()
        print(f"✓ Number of projects: {len(projects)}")
        if projects:
            print(f"✓ First project: {json.dumps(projects[0], indent=2)}")
        else:
            print("  (No projects yet - this is normal for a fresh install)")
    except Exception as e:
        print(f"✗ Error: {e}")
else:
    print("[4/4] Skipping projects test (no access token)")

print()
print("="*80)
print("✓ Testing complete!")
print("="*80)
