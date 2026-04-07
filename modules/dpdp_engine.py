class DPDPEngine:
    """
    Module 6: DPDP Rule Engine
    Evaluates policy completeness and flags missing regulatory components.
    With explainability logic for transparent AI decisions.
    """
    
    def __init__(self):
        self.dpdp_rules = {
            "consent_required": ["consent", "user permission", "opt-in", "agree"],
            "data_protection": ["data protection", "personal data", "encryption", "safeguard"],
            "data_breach_notification": ["breach", "data breach", "notify", "incident"],
            "data_storage_limitation": ["storage", "retention", "delete", "erase"],
            "user_rights": ["right to access", "right to correct", "right to erasure", "grievance"]
        }

    def check_dpdp_compliance(self, text: str, entities: dict) -> dict:
        if not text:
            return {
                "compliance_score": 0,
                "compliant": False,
                "matched_rules": [],
                "missing_rules": list(self.dpdp_rules.keys()),
                "explanations": ["Empty document detected → failed all rules."]
            }
            
        text_lower = text.lower()
        extracted_terms = [t.lower() for t in entities.get("security_terms", [])]
        
        matched_rules = []
        missing_rules = []
        explanations = []
        
        for rule_name, keywords in self.dpdp_rules.items():
            rule_matched = False
            matched_kw = None
            
            for keyword in keywords:
                if any(keyword in term for term in extracted_terms) or keyword in text_lower:
                    rule_matched = True
                    matched_kw = keyword
                    break
                        
            if rule_matched:
                matched_rules.append(rule_name)
                explanations.append(f"Detected '{matched_kw}' → matched '{rule_name.replace('_', ' ')}' DPDP rule")
            else:
                missing_rules.append(rule_name)
                explanations.append(f"Missing '{keywords[0]}' → flagged '{rule_name.replace('_', ' ')}' non-compliance")
                
        total_rules = len(self.dpdp_rules)
        score = int((len(matched_rules) / total_rules) * 100)
        compliant = (score == 100)
        
        return {
            "compliance_score": score,
            "compliant": compliant,
            "matched_rules": matched_rules,
            "missing_rules": missing_rules,
            "explanations": explanations
        }
