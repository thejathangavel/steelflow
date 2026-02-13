import requests

try:
    response = requests.get('http://localhost:8000/projects/')
    projects = response.json()
    
    print(f"\n{'='*60}")
    print(f"CURRENT PROJECTS IN DATABASE")
    print(f"{'='*60}\n")
    print(f"Total Projects: {len(projects)}\n")
    
    if projects:
        max_display = min(10, len(projects))
        for i in range(max_display):
            p = projects[i]
            drawings_count = len(p.get('drawings', []))
            print(f"{i+1}. {p['title']}")
            print(f"   Client: {p.get('client_name', 'N/A')}")
            print(f"   ID: {p['id']}")
            print(f"   Drawings: {drawings_count}")
            print(f"   Created: {p.get('created_at', 'N/A')}\n")
        
        if len(projects) > 10:
            print(f"... and {len(projects) - 10} more projects\n")
    else:
        print("No projects found in database.\n")
    
    print(f"{'='*60}\n")
    
except Exception as e:
    print(f"Error: {e}")
