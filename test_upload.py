import requests
import json

BASE_URL = "http://localhost:8000"

# Test health
print("Testing health...")
r = requests.get(f"{BASE_URL}/health")
print(r.json())

# Test upload
print("\nUploading document...")
with open("test_lease.txt", "rb") as f:
    files = {"file": ("test_lease.txt", f, "text/plain")}
    r = requests.post(f"{BASE_URL}/upload", files=files)
    result = r.json()
    print(json.dumps(result, indent=2))
    doc_id = result.get("id")

# Test get document
if doc_id:
    print(f"\nGetting document {doc_id}...")
    r = requests.get(f"{BASE_URL}/documents/{doc_id}")
    print(json.dumps(r.json(), indent=2))

# Test list documents
print("\nListing documents...")
r = requests.get(f"{BASE_URL}/documents")
print(json.dumps(r.json(), indent=2))
