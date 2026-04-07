import requests
import os
from modules.data_ingestion import DataIngestion

def test_ingestion():
    ingestion = DataIngestion()
    
    print("=== 1. Web Scraping Test ===")
    url = "https://en.wikipedia.org/wiki/Wikipedia:Privacy_policy"
    print(f"URL: {url}")
    web_text = ingestion.scrape_website(url)
    print(f"Extracted Length: {len(web_text)}")
    print(f"Preview (first 500 chars):\n{web_text[:500]}")
    print("-" * 50)
    
    print("=== 2. PDF Test ===")
    # Using a sample dummy PDF
    pdf_url = "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
    pdf_path = "sample_policy.pdf"
    if not os.path.exists(pdf_path):
        resp = requests.get(pdf_url)
        with open(pdf_path, 'wb') as f:
            f.write(resp.content)
            
    pdf_text = ingestion.load_pdf(pdf_path)
    print(f"Extracted Length: {len(pdf_text)}")
    print(f"Preview (first 500 chars):\n{pdf_text[:500]}")
    print("-" * 50)
    
    print("=== 3. Text File Test ===")
    txt_path = "sample_policy.txt"
    txt_text = ingestion.load_text_file(txt_path)
    print(f"Extracted Length: {len(txt_text)}")
    print(f"Preview (first 500 chars):\n{txt_text[:500]}")
    print("-" * 50)

if __name__ == "__main__":
    test_ingestion()
