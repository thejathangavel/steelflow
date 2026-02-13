"""
Quick Fix Script - Diagnose and Fix SteelFlow Issues
"""
import subprocess
import sys
import time

def print_header(text):
    print("\n" + "="*60)
    print(f" {text}")
    print("="*60)

def check_process(name):
    """Check if a process is running"""
    try:
        result = subprocess.run(
            ["powershell", "-Command", f"Get-Process | Where-Object {{$_.ProcessName -match '{name}'}}"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return name.lower() in result.stdout.lower()
    except:
        return False

def main():
    print_header("STEELFLOW DIAGNOSTIC & FIX TOOL")
    
    issues = []
    fixes = []
        
    # Check 1: MongoDB
    print("\n[1/4] Checking MongoDB...")
    if check_process("mongod"):
        print("  ✓ MongoDB is running")
    else:
        print("  ✗ MongoDB is NOT running")
        issues.append("MongoDB is not running")
        fixes.append("Start MongoDB: Run 'install_mongodb.bat' or start MongoDB service")
    
    # Check 2: Python Backend
    print("\n[2/4] Checking Python Backend...")
    if check_process("python"):
        print("  ✓ Python process is running")
    else:
        print("  ✗ Python backend is NOT running")
        issues.append("Python backend is not running")
        fixes.append("Start backend: cd backend && uvicorn app.main:app --reload")
    
    # Check 3: Node Frontend
    print("\n[3/4] Checking Node Frontend...")
    if check_process("node"):
        print("  ✓ Node process is running (likely frontend)")
    else:
        print("  ✗ Node process is NOT running")
        issues.append("Frontend dev server might not be running")
        fixes.append("Start frontend: cd frontend && npm run dev")
    
    # Check 4: Test Backend API
    print("\n[4/4] Testing Backend API...")
    try:
        import requests
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Backend API is responding")
            print(f"    Status: {data.get('status')}")
            print(f"   Database: {data.get('database')}")
            print(f"    Version: {data.get('version')}")
        else:
            print(f"  ✗ Backend returned status code: {response.status_code}")
            issues.append(f"Backend API error (status {response.status_code})")
    except ImportError:
        print("  ⚠ 'requests' module not installed, skipping API test")
        print("    Install with: pip install requests")
    except Exception as e:
        print(f"  ✗ Cannot reach backend API: {e}")
        issues.append("Backend API is not accessible")
        fixes.append("Verify backend is running on http://localhost:8000")
    
    # Summary
    print_header("DIAGNOSTIC SUMMARY")
    
    if not issues:
        print("\n✅ ALL CHECKS PASSED!")
        print("\nYour system appears to be running correctly.")
        print("\nIf you're still having issues:")
        print("  1. Clear your browser cache (Ctrl+Shift+Delete)")
        print("  2. Logout and login again")
        print("  3. Check browser console for errors (F12)")
        print("  4. Try creating a project using these credentials:")
        print("     - Username: jack")
        print("     - Password: jack123")
    else:
        print(f"\n❌ FOUND {len(issues)} ISSUE(S):\n")
        for i, issue in enumerate(issues, 1):
            print(f"  {i}. {issue}")
        
        print(f"\n💡 RECOMMENDED FIXES:\n")
        for i, fix in enumerate(fixes, 1):
            print(f"  {i}. {fix}")
    
    print("\n" + "="*60)
    print("For detailed troubleshooting, see: TROUBLESHOOTING-GUIDE.md")
    print("="*60 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDiagnostic interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Diagnostic tool error: {e}")
        sys.exit(1)
