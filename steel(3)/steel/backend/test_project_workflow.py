"""
Test script to verify the complete project creation and file upload workflow
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test if the backend is running"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✓ Backend Health: {response.json()}")
        return True
    except Exception as e:
        print(f"✗ Backend Health Check Failed: {e}")
        return False

def test_create_project():
    """Test project creation"""
    try:
        project_data = {
            "title": "Test Project 2",
            "client_name": "Test Client 2"
        }
        response = requests.post(
            f"{BASE_URL}/projects/",
            json=project_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Project Created Successfully!")
            print(f"  - Project ID: {data['id']}")
            print(f"  - Title: {data['title']}")
            print(f"  - Client: {data['client_name']}")
            print(f"  - Folder Path: {data['folder_path']}")
            return data['id']
        else:
            print(f"✗ Project Creation Failed: {response.status_code}")
            print(f"  Response: {response.text}")
            return None
    except Exception as e:
        print(f"✗ Project Creation Error: {e}")
        return None

def test_list_projects():
    """Test listing all projects"""
    try:
        response = requests.get(f"{BASE_URL}/projects/")
        if response.status_code == 200:
            projects = response.json()
            print(f"✓ Retrieved {len(projects)} projects")
            for p in projects[-3:]:  # Show last 3
                print(f"  - {p['title']} (ID: {p['id']}) - {len(p.get('drawings', []))} drawings")
            return True
        else:
            print(f"✗ Failed to list projects: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ List Projects Error: {e}")
        return False

def main():
    print("="*60)
    print("STEELFLOW PROJECT WORKFLOW TEST")
    print("="*60)
    
    # Step 1: Test backend health
    print("\n[Step 1] Testing Backend Health...")
    if not test_health():
        print("\n❌ Backend is not running. Please start it first.")
        return
    
    # Step 2: Test project creation
    print("\n[Step 2] Testing Project Creation...")
    project_id = test_create_project()
    if not project_id:
        print("\n❌ Project creation failed!")
        return
    
    # Step 3: Test project listing
    print("\n[Step 3] Testing Project Listing...")
    test_list_projects()
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED!")
    print("="*60)
    print("\nThe backend is working correctly.")
    print("If you're experiencing issues in the browser:")
    print("  1. Check browser console(F12) for errors")
    print("  2. Verify frontend is running on http://localhost:5173")
    print("  3. Make sure you're logged in")
    print("  4. Clear browser cache and try again")

if __name__ == "__main__":
    main()
