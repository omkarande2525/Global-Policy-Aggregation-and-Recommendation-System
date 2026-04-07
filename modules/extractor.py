import re

def extract_title(text):
    if not text: return "Untitled Policy"
    lines = text.split(".")
    return lines[0].strip() if lines else "Untitled Policy"

def extract_from_ner(entities):
    return {
        "country": entities.get("countries", []),
        "laws": entities.get("laws", []),
        "organizations": entities.get("organizations", [])
    }

def extract_key_points(text):
    if not text: return []
    sentences = text.split(".")
    return [s.strip() for s in sentences if len(s.strip()) > 40][:5]

def generate_summary(text):
    if not text: return ""
    return " ".join(text.split(".")[:3]) + "."

def extract_date(text):
    if not text: return "Unknown"
    match = re.search(r'\b(20\d{2}|19\d{2})\b', text)
    return match.group() if match else "Unknown"

def extract_policy_info(text, entities):
    return {
        "title": extract_title(text),
        "country": extract_from_ner(entities)["country"],
        "laws": extract_from_ner(entities)["laws"],
        "organizations": extract_from_ner(entities)["organizations"],
        "key_points": extract_key_points(text),
        "summary": generate_summary(text),
        "effective_date": extract_date(text)
    }
