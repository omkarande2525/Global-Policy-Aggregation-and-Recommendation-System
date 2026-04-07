from modules.database import DatabaseManager

class PolicySearch:
    def __init__(self, db_manager: DatabaseManager):
        self.collection = db_manager.collection
        
    def _format_results(self, cursor) -> list:
        results = list(cursor)
        for r in results:
            if "_id" in r:
                del r["_id"]
        return results

    def search_by_keyword(self, query: str) -> list:
        mongo_query = {"cleaned_text": {"$regex": query, "$options": "i"}}
        return self._format_results(self.collection.find(mongo_query))

    def search_by_entity(self, entity_type: str, value: str) -> list:
        field = f"entities.{entity_type}"
        mongo_query = {field: {"$regex": f"^{value}$", "$options": "i"}}
        return self._format_results(self.collection.find(mongo_query))

    def filter_by_category(self, category: str) -> list:
        mongo_query = {"category": category}
        return self._format_results(self.collection.find(mongo_query))

    def filter_by_compliance(self, min_score: int) -> list:
        mongo_query = {"compliance.compliance_score": {"$gte": min_score}}
        return self._format_results(self.collection.find(mongo_query))
        
    def complex_search(self, category: str = None, entity_type: str = None, entity_value: str = None, min_compliance: int = None, max_compliance: int = None) -> list:
        query = {}
        if category:
            query["category"] = category
        if entity_type and entity_value:
            query[f"entities.{entity_type}"] = {"$regex": f"^{entity_value}$", "$options": "i"}
            
        if min_compliance is not None or max_compliance is not None:
            comp_query = {}
            if min_compliance is not None:
                comp_query["$gte"] = min_compliance
            if max_compliance is not None:
                comp_query["$lt"] = max_compliance
            query["compliance.compliance_score"] = comp_query
            
        return self._format_results(self.collection.find(query))
