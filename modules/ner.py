import spacy
from spacy.matcher import PhraseMatcher
import re

class NamedEntityExtractor:
    """
    Module 3/4: Named Entity Recognition (NER)
    A hybrid NER approach combining pretrained models with domain-specific 
    rule-based extraction to ensure both generalization and accuracy 
    in policy understanding.
    """
    def __init__(self):
        # Load the small english model for pretrained NER
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback if model isn't downloaded
            print("Downloading spacy model 'en_core_web_sm'...")
            from spacy.cli import download
            download("en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")
            
        self.matcher = PhraseMatcher(self.nlp.vocab, attr="LOWER")
        self._initialize_custom_matchers()

    def _initialize_custom_matchers(self):
        """
        Sets up the PhraseMatcher with domain-specific vocabulary.
        """
        # 1. Laws and Regulations
        laws = [
            "DPDP", "DPDP Act", "Digital Personal Data Protection Act",
            "GDPR", "General Data Protection Regulation",
            "IT Act", "Information Technology Act",
            "AI Act", "Artificial Intelligence Act",
            "CCPA", "HIPAA"
        ]
        
        # 2. Security Terms
        security_terms = [
            "personal data", "encryption", "breach", "consent", 
            "cybersecurity", "data processing", "third party", 
            "PII", "personally identifiable information", 
            "data protection", "unauthorized access", "cookies", 
            "anonymization", "data retention"
        ]
        
        # Add to matcher
        law_patterns = [self.nlp.make_doc(text) for text in laws]
        security_patterns = [self.nlp.make_doc(text) for text in security_terms]
        
        self.matcher.add("LAW", law_patterns)
        self.matcher.add("SECURITY_TERM", security_patterns)

    def extract_entities(self, text: str) -> dict:
        """
        Extracts countries, laws, organizations, and security terms 
        from the given text.
        """
        if not text:
            return {
                "countries": [],
                "laws": [],
                "organizations": [],
                "security_terms": []
            }
            
        doc = self.nlp(text)
        
        entities = {
            "countries": set(),
            "laws": set(),
            "organizations": set(),
            "security_terms": set()
        }
        
        # 1. Base spaCy NER (For GPE/Countries and ORG/Organizations)
        for ent in doc.ents:
            if ent.label_ == "GPE":
                entities["countries"].add(ent.text)
            elif ent.label_ == "ORG":
                entities["organizations"].add(ent.text)
                
        # 2. Custom Matcher for Laws & Security Terms
        matches = self.matcher(doc)
        for match_id, start, end in matches:
            span = doc[start:end]
            label = self.nlp.vocab.strings[match_id]
            
            # Since matcher is case-insensitive, we retain the exact text found
            if label == "LAW":
                entities["laws"].add(span.text)
            elif label == "SECURITY_TERM":
                entities["security_terms"].add(span.text.lower())
                
        # Additionally, sometimes standard NER misses laws, so we also Regex fallback:
        # Looking for capitalized words ending in 'Act' or 'Regulation'
        law_regex = re.findall(r'\b(?:[A-Z][A-Za-z]+\s*)+(?:Act|Regulation)\b', text)
        for act in law_regex:
            entities["laws"].add(act.strip())

        return {
            "countries": sorted(list(entities["countries"])),
            "laws": sorted(list(entities["laws"])),
            "organizations": sorted(list(entities["organizations"])),
            "security_terms": sorted(list(entities["security_terms"]))
        }

# Example Testing
if __name__ == "__main__":
    extractor = NamedEntityExtractor()
    sample_text = "India's DPDP Act regulates personal data usage by the Ministry of Electronics. Under the GDPR, encryption is mandatory."
    print(extractor.extract_entities(sample_text))
