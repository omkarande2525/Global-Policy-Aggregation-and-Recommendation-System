import requests
import os
import json
from modules.data_ingestion import DataIngestion
from modules.preprocessing import Preprocessing
from modules.ner import NamedEntityExtractor
from modules.classifier import PolicyClassifier
from modules.dpdp_engine import DPDPEngine
from modules.database import DatabaseManager
from modules.search import PolicySearch

def test_pipeline():
    ingestion = DataIngestion()
    preprocessor = Preprocessing()
    classifier = PolicyClassifier()
    engine = DPDPEngine()
    db = DatabaseManager()
    search = PolicySearch(db)
    
    print("Loading NER Model...")
    ner = NamedEntityExtractor()
    print("NER Model loaded.\n")

    print("=== Pipeline Test with Search Integration ===")
    sample_text = "Policy ensures user consent and protects personal GDPR data via encryption."
    source_url = "https://example.com/gdpr-privacy"
    
    raw_text = sample_text
    cleaned_text = preprocessor.preprocess_pipeline(raw_text)
    entities = ner.extract_entities(cleaned_text)
    classification = classifier.classify_policy(cleaned_text, entities)
    category = classification["category"]
    dpdp_compliance = engine.check_dpdp_compliance(cleaned_text, entities)
    
    if db.check_connection():
        # Clean collection for a fresh test run
        db.collection.delete_many({})
        
        # 1. Save Document
        policy_id = db.save_policy(
            source=source_url,
            raw_text=raw_text,
            cleaned_text=cleaned_text,
            entities=entities,
            category=category,
            compliance=dpdp_compliance
        )
        print(f"✅ Saved Test Policy! ID: {policy_id}\n")
        
        print("=== Testing Search System ===")
        
        # 2. Keyword Search
        keyword = "encryption"
        print(f"🔍 Keyword Search ('{keyword}'):")
        kw_results = search.search_by_keyword(keyword)
        for r in kw_results:
            print(f"- {r['policy_id']} | Category: {r['category']} | Compliance: {r['compliance']['compliance_score']}%")
            
        # 3. Entity Search
        print(f"\n🔍 Entity Search (Law: 'GDPR'):")
        ent_results = search.search_by_entity("laws", "GDPR")
        for r in ent_results:
            print(f"- {r['policy_id']} | Category: {r['category']} | Compliance: {r['compliance']['compliance_score']}%")
            
        # 4. Filter by Category
        print(f"\n🔍 Filter by Category ('Data Privacy'):")
        cat_results = search.filter_by_category("Data Privacy")
        for r in cat_results:
            print(f"- {r['policy_id']} | Category: {r['category']} | Compliance: {r['compliance']['compliance_score']}%")
            
        # 5. Filter by Compliance
        print(f"\n🔍 Filter by Compliance (> 30%):")
        comp_results = search.filter_by_compliance(30)
        for r in comp_results:
            print(f"- {r['policy_id']} | Category: {r['category']} | Compliance: {r['compliance']['compliance_score']}%")
            
        db.delete_policy(policy_id)
    else:
        print("⚠️ Warning: MongoDB is not running on localhost:27017. Skipping Search System tests.")

if __name__ == "__main__":
    test_pipeline()
