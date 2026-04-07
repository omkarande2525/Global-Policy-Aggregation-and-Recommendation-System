import uuid
from datetime import datetime
from pymongo import MongoClient, DESCENDING
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

class DatabaseManager:
    def __init__(self, uri: str = "mongodb://localhost:27017/", database_name: str = "policy_governance"):
        self.uri = uri
        self.client = MongoClient(self.uri, serverSelectionTimeoutMS=2000)
        self.db = self.client[database_name]
        self.collection = self.db["policies"]
        
    def check_connection(self) -> bool:
        try:
            self.client.admin.command('ping')
            return True
        except (ConnectionFailure, ServerSelectionTimeoutError):
            return False

    def save_policy(self, document_data: dict) -> str:
        record_id = str(uuid.uuid4())
        document_data["record_id"] = record_id
        
        # If this is a brand new policy, assign a new policy group ID
        if not document_data.get("policy_id"):
            document_data["policy_id"] = str(uuid.uuid4())
            
        document_data["timestamp"] = datetime.utcnow().isoformat()
        
        self.collection.insert_one(document_data)
        return document_data["record_id"]

    def get_policy(self, record_id: str) -> dict:
        return self.collection.find_one({"record_id": record_id}, {"_id": 0})

    def get_latest_policy(self, policy_id: str) -> dict:
        """Returns the most recent version of a specific policy timeline."""
        results = list(self.collection.find({"policy_id": policy_id}, {"_id": 0}).sort("version", DESCENDING).limit(1))
        return results[0] if results else None
        
    def get_policy_versions(self, policy_id: str) -> list:
        """Returns the full history track of a policy, sorted natively by version ascending."""
        from pymongo import ASCENDING
        return list(self.collection.find({"policy_id": policy_id}, {"_id": 0}).sort("version", ASCENDING))

    def get_all_policies(self) -> list:
        return list(self.collection.find({}, {"_id": 0}))
        
    def get_recent_policies(self, limit: int = 5) -> list:
        try:
            return list(self.collection.find({}, {"_id": 0}).sort("timestamp", DESCENDING).limit(limit))
        except Exception:
            return []
            
    def get_policies_by_status(self, status: str, limit: int = 5) -> list:
        try:
            return list(self.collection.find({"status": status}, {"_id": 0}).sort("timestamp", DESCENDING).limit(limit))
        except Exception:
            return []

    def delete_policy(self, policy_id: str) -> bool:
        result = self.collection.delete_many({"policy_id": policy_id})
        return result.deleted_count > 0
