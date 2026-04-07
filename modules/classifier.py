class PolicyClassifier:
    """
    Module 5: Policy Classification
    Converts extracted + cleaned policy text into a categorized domain using 
    both keyword-based heuristics and entity-aware logic.
    """
    
    def __init__(self):
        # Define categories and their corresponding heuristic keywords
        self.categories = {
            "Data Privacy": [
                "personal data", "consent", "gdpr", "dpdp", "privacy", 
                "pii", "user data", "data protection", "breach"
            ],
            "Network Security": [
                "firewall", "network", "intrusion", "ddos", "vpn", 
                "router", "bandwidth", "traffic", "penetration"
            ],
            "Cloud Security": [
                "cloud", "storage", "aws", "azure", "gcp", "bucket", 
                "s3", "tenant", "hosting", "saas", "iaas", "paas"
            ],
            "Application Security": [
                "application", "api", "software", "vulnerability", 
                "owasp", "sql injection", "xss", "endpoints", "code"
            ]
        }

    def classify_policy(self, text: str, entities: dict) -> dict:
        """
        Classifies the policy into a domain using cleaned text and NER entities.
        """
        scores = {category: 0 for category in self.categories}
        text_lower = text.lower()
        
        # 1. Entity-Aware Scoring (Higher Weight = 3)
        # We heavily weight the security terms and laws extracted by the NER module
        extracted_terms = [t.lower() for t in entities.get("security_terms", [])]
        extracted_laws = [l.lower() for l in entities.get("laws", [])]
        
        all_entities = extracted_terms + extracted_laws
        
        for category, keywords in self.categories.items():
            for entity in all_entities:
                if any(keyword in entity for keyword in keywords):
                    scores[category] += 3
        
        # 2. Keyword-Based Heuristics (Lower Weight = 1)
        # We do a basic keyword frequency count across the entire cleaned text
        for category, keywords in self.categories.items():
            for keyword in keywords:
                # Count occurrences of keyword in the text
                count = text_lower.count(keyword)
                scores[category] += count * 1
                
        # Determine the highest scoring category
        best_category = max(scores, key=scores.get)
        
        # If no score was accumulated, default to Uncategorized
        if scores[best_category] == 0:
            best_category = "Uncategorized"
            
        return {
            "category": best_category,
            "scores": scores
        }

# Example Testing
if __name__ == "__main__":
    classifier = PolicyClassifier()
    sample_text = "The DPDP Act regulates personal data and consent for users."
    sample_entities = {
        "laws": ["DPDP Act"],
        "security_terms": ["personal data", "consent"]
    }
    print(classifier.classify_policy(sample_text, sample_entities))
