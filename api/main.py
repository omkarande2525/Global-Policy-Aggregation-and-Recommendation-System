import sys
import os
import tempfile

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException, Body, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from pydantic import BaseModel

from modules.data_ingestion import DataIngestion
from modules.preprocessing import Preprocessing
from modules.ner import NamedEntityExtractor
from modules.classifier import PolicyClassifier
from modules.dpdp_engine import DPDPEngine
from modules.database import DatabaseManager
from modules.search import PolicySearch
from modules.summarizer import Summarizer
from modules.extractor import extract_policy_info
from modules.policy_monitor import detect_policy_status

app = FastAPI(
    title="Policy Intelligence API",
    description="Backend API for the AI-powered Digital Governance Portal",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ingestion = DataIngestion()
preprocessor = Preprocessing()
ner = NamedEntityExtractor()
classifier = PolicyClassifier()
engine = DPDPEngine()
summarizer = Summarizer(use_transformers=True) 
db = DatabaseManager()
search = PolicySearch(db)

class AnalyzeRequest(BaseModel):
    url: Optional[str] = None
    text: Optional[str] = None
    source_name: Optional[str] = "Manual Input"

def process_and_save_policy(raw_text: str, source: str):
    """Helper function to run the intelligence pipeline on raw text and save to DB."""
    
    # Safety truncation for massive PDFs to prevent CPU lockup
    if len(raw_text) > 15000:
        raw_text = raw_text[:15000] + "\n...[TRUNCATED FOR DEMO PERFORMANCE]..."
        
    cleaned_text = preprocessor.preprocess_pipeline(raw_text)
    
    # Emerging Policy Detection & Versioning Phase
    existing_policies = db.get_all_policies() if db.check_connection() else []
    status, matched_policy_id, matched_record_id, max_version = detect_policy_status(cleaned_text, existing_policies)
    
    # If policy already identically exists
    if status == "existing" and matched_record_id:
        return db.get_policy(matched_record_id)
        
    # Standard Intelligence Pipeline Processing
    entities = ner.extract_entities(cleaned_text)
    classification = classifier.classify_policy(cleaned_text, entities)
    category = classification["category"]
    compliance = engine.check_dpdp_compliance(cleaned_text, entities)
    
    # Extract keys FIRST, so the slow Transform Model only runs against dense data!
    extracted_info = extract_policy_info(cleaned_text, entities)
    summary = summarizer.generate_summary(extracted_info.get("key_points", []), cleaned_text)
    
    version = 1
    previous_version_id = None
    policy_id = None
    
    if status == "updated":
        version = max_version + 1
        previous_version_id = matched_record_id
        policy_id = matched_policy_id

    document_data = {
        "title": extracted_info["title"],
        "status": status,
        "version": version,
        "previous_version_id": previous_version_id,
        "policy_id": policy_id, 
        "source": source,
        "raw_text": raw_text,
        "cleaned_text": cleaned_text,
        "summary": summary,
        "entities": entities,
        "category": category,
        "compliance": compliance,
        "extracted_info": extracted_info
    }
    
    if db.check_connection():
        record_id = db.save_policy(document_data)
        return db.get_policy(record_id)
        
    return document_data

@app.get("/")
def home():
    return {"message": "Policy Intelligence API is Running! 🚀"}

@app.post("/analyze")
def analyze_policy(request: AnalyzeRequest):
    if not request.url and not request.text:
        raise HTTPException(status_code=400, detail="Must provide either 'url' or 'text'.")
        
    raw_text = ""
    if request.url:
        raw_text = ingestion.scrape_website(request.url)
        if not raw_text:
            raise HTTPException(status_code=400, detail=f"Failed to extract text from URL: {request.url}")
    elif request.text:
        raw_text = request.text
        
    source = request.url if request.url else request.source_name
    return process_and_save_policy(raw_text, source)

@app.post("/analyze/file")
async def analyze_file(file: UploadFile = File(...)):
    """Accepts a PDF or TXT file upload directly from the frontend."""
    print(f"\n[BACKEND TRACE] 📥 Instantly received file upload: {file.filename}")
    try:
        suffix = ".pdf" if file.filename.lower().endswith(".pdf") else ".txt"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            contents = await file.read()
            tmp.write(contents)
            tmp_path = tmp.name
        
        print(f"[BACKEND TRACE] 💾 File written to temp disk. Size: {len(contents)} bytes")
            
        if suffix == ".pdf":
            print("[BACKEND TRACE] 📄 Crunching PDF with pdfplumber...")
            raw_text = ingestion.load_pdf(tmp_path)
        else:
            raw_text = ingestion.load_text(tmp_path)
            
        os.remove(tmp_path)
        
        if not raw_text:
            print("[BACKEND TRACE] ❌ Error: The extracted text was absolutely blank.")
            raise HTTPException(status_code=400, detail="Could not extract text from the file.")
            
        print("[BACKEND TRACE] ⚙️ Firing AI Analysis Pipeline (This takes time...)")
        return process_and_save_policy(raw_text, file.filename)
    except Exception as e:
        print(f"[BACKEND TRACE] 💥 CRITICAL ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=f"File processing failed: {str(e)}")

@app.get("/policies")
def get_all_policies():
    """Gets all policy versions across the entire database."""
    if not db.check_connection():
        raise HTTPException(status_code=503, detail="Database is unreachable.")
    return db.get_all_policies()

@app.get("/policy/{policy_id}/latest")
def get_latest_policy_endpoint(policy_id: str):
    if not db.check_connection():
        raise HTTPException(status_code=503, detail="Database is unreachable.")
    pol = db.get_latest_policy(policy_id)
    if not pol:
        raise HTTPException(status_code=404, detail="Policy not found.")
    return pol

@app.get("/policy/{policy_id}/history")
def get_policy_versions_endpoint(policy_id: str):
    if not db.check_connection():
        raise HTTPException(status_code=503, detail="Database is unreachable.")
    history = db.get_policy_versions(policy_id)
    if not history:
        raise HTTPException(status_code=404, detail="Policy history not found.")
    return history

@app.get("/policies/recent")
def get_recent_policies(limit: int = 5):
    if not db.check_connection():
        raise HTTPException(status_code=503, detail="Database is unreachable.")
    return db.get_recent_policies(limit)

@app.get("/policies/new")
def get_new_policies(limit: int = 5):
    if not db.check_connection():
        raise HTTPException(status_code=503, detail="Database is unreachable.")
    return db.get_policies_by_status("new", limit)

@app.get("/policies/updated")
def get_updated_policies(limit: int = 5):
    if not db.check_connection():
        raise HTTPException(status_code=503, detail="Database is unreachable.")
    return db.get_policies_by_status("updated", limit)

@app.get("/search")
def search_keyword(query: str):
    if not db.check_connection():
        raise HTTPException(status_code=503, detail="Database is unreachable.")
    return search.search_by_keyword(query)

@app.get("/search/entity")
def search_entity(type: str, value: str):
    if not db.check_connection():
        raise HTTPException(status_code=503, detail="Database is unreachable.")
    return search.search_by_entity(type, value)

@app.get("/filter")
def filter_policies(category: Optional[str] = None, min_compliance: Optional[int] = None, max_compliance: Optional[int] = None):
    if not db.check_connection():
        raise HTTPException(status_code=503, detail="Database is unreachable.")
    return search.complex_search(category=category, min_compliance=min_compliance, max_compliance=max_compliance)
