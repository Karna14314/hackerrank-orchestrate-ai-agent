"""Domain classifier: maps a ticket to hackerrank | claude | visa | unknown."""

def classify_domain(ticket: dict) -> str:
    """Returns one of: hackerrank, claude, visa, unknown"""
    company = str(ticket.get("Company", "")).lower()
    subject = str(ticket.get("Subject", "")).lower()
    issue = str(ticket.get("Issue", "")).lower()
    
    text = f"{company} {subject} {issue}"
    
    if "hackerrank" in text:
        return "hackerrank"
    if "claude" in text or "anthropic" in text:
        return "claude"
    if "visa" in text:
        return "visa"
        
    return "unknown"
