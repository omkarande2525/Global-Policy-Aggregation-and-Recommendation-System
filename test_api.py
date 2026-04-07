import json
from fastapi.testclient import TestClient
from api.main import app
from modules.database import DatabaseManager

def test_api():
    # Only test if MongoDB is running, otherwise we just print a warning.
    db = DatabaseManager()
    if not db.check_connection():
        print("⚠️ MongoDB is not running on localhost:27017. Skipping API test.")
        return

    print("Loading API Client...")
    client = TestClient(app)
    
    # 1. Test Home
    print("=== Testing GET / ===")
    response = client.get("/")
    print(f"Status: {response.status_code}")
    print(response.json())
    print("-" * 50)
    
    # 2. Test Analyze
    print("=== Testing POST /analyze ===")
    sample_payload = {
        "text": "The company collects personal data and requires user consent under the GDPR. We have a firewall.",
        "source_name": "API_Test_Policy"
    }
    response = client.post("/analyze", json=sample_payload)
    print(f"Status: {response.status_code}")
    analyze_result = response.json()
    
    print("\n--- Analyze Result Preview ---")
    print(f"Policy ID: {analyze_result.get('policy_id')}")
    print(f"Category: {analyze_result.get('category')}")
    print(f"Compliance Score: {analyze_result.get('compliance', {}).get('compliance_score')}%")
    
    if not analyze_result.get('policy_id'):
        print("Failed to save policy to DB.")
        return
        
    policy_id = analyze_result['policy_id']
    print("-" * 50)
    
    # 3. Test Search
    print("=== Testing GET /search (Keyword: 'firewall') ===")
    response = client.get("/search?query=firewall")
    print(f"Status: {response.status_code}")
    print(f"Found {len(response.json())} policies.")
    print("-" * 50)
    
    # 4. Test Filter
    print("=== Testing GET /filter (Category: 'Data Privacy') ===")
    response = client.get("/filter?category=Data Privacy")
    print(f"Status: {response.status_code}")
    print(f"Found {len(response.json())} policies.")
    print("-" * 50)
    
    # 5. Clean Up
    db.delete_policy(policy_id)
    print(f"🗑️ Cleaned up test document {policy_id} from DB.")

if __name__ == "__main__":
    test_api()
