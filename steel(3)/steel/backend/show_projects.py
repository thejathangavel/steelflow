import requests
import json

response = requests.get('http://localhost:8000/projects/')
projects = response.json()

print("\n" + "="*60)
print("CURRENT PROJECTS IN DATABASE")
print("="*60 + "\n")
print("Total Projects:", len(projects), "\n")

for idx, proj in enumerate(projects):
    print(f"{idx+1}. Title: {proj.get('title', 'N/A')}")
    print(f"   Client: {proj.get('client_name', 'N/A')}")
    print(f"   ID: {proj.get('id', 'N/A')}")
    print(f"   Drawings: {len(proj.get('drawings', []))}")
    print()

print("="*60 + "\n")
