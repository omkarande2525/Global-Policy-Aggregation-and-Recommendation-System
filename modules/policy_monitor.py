from difflib import SequenceMatcher

def similarity(a, b):
    # Quick string comparison for demonstration. For production, use Embeddings or FAISS.
    return SequenceMatcher(None, a, b).ratio()

def detect_policy_status(new_text, existing_policies):
    """
    Compares the new policy text against existing policies in the database.
    Returns: status (new, updated, existing), matched_policy_id, matched_record_id, max_version
    """
    if not existing_policies:
        return "new", None, None, 0
        
    best_score = 0.0
    matched_policy_id = None
    matched_record_id = None
    max_version = 0
    
    for policy in existing_policies:
        score = similarity(new_text[:5000], policy.get("cleaned_text", "")[:5000]) # Cap for performance
        if score > best_score:
            best_score = score
            matched_policy_id = policy.get("policy_id")
            matched_record_id = policy.get("record_id")
            max_version = policy.get("version", 1)
            
    if best_score > 0.95:
        return "existing", matched_policy_id, matched_record_id, max_version
    elif best_score > 0.7:
        return "updated", matched_policy_id, matched_record_id, max_version
    else:
        return "new", None, None, 0
