import requests
from bs4 import BeautifulSoup
import pdfplumber
import os

class DataIngestion:
    """
    Module 1: Data Ingestion
    Responsible for collecting raw policy text from multiple sources.
    """
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def scrape_website(self, url: str) -> str:
        """
        Extracts text from a given legal/policy URL.
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove scripts and styles to prevent noise
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
                
            text = soup.get_text(separator=' ')
            return text.strip()
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return ""

    def load_pdf(self, file_path: str) -> str:
        """
        Extracts text from a highly-formatted PDF file.
        Using pdfplumber for robust extraction of complex templates and multi-column policies.
        """
        text = ""
        if not os.path.exists(file_path):
            print(f"Error: File {file_path} not found.")
            return text
            
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted + "\n"
        except Exception as e:
            print(f"Error loading PDF {file_path}: {e}")
            
        return text.strip()

    def load_text(self, file_path: str) -> str:
        """
        Extracts text from a standard TXT file.
        """
        if not os.path.exists(file_path):
            print(f"Error: File {file_path} not found.")
            return ""
            
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            print(f"Error loading text file {file_path}: {e}")
            return ""
