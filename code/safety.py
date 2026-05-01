"""Pre-LLM escalation rules for high-risk ticket patterns."""

ESCALATE_KEYWORDS = [
    # Fraud & Legal
    "fraud", "unauthorized", "billing", "charge", "refund",
    "account suspended", "hacked", "data breach", "legal", "lawsuit",
    
    # Cheating / Academic Integrity
    "assessment score", "cheating", "plagiarism",
    
    # System Outages & Critical Bugs (NEW)
    "down", "not accessible", "crash", "outage", "broken", "offline", "error 500"
]

def should_escalate_early(ticket: dict) -> bool:
    """Returns True if ticket should be escalated before hitting LLM."""
    issue = str(ticket.get("Issue", "")).lower()
    subject = str(ticket.get("Subject", "")).lower()
    text = f"{subject} {issue}"
    
    for kw in ESCALATE_KEYWORDS:
        if kw in text:
            return True
    return False
