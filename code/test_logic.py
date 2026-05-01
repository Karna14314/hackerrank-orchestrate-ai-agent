import pandas as pd
from router import classify_domain
from safety import should_escalate_early
from pathlib import Path

def test_logic():
    csv_path = Path(__file__).parent.parent / "support_tickets" / "sample_support_tickets.csv"
    df = pd.read_csv(csv_path)
    
    print(f"Testing Routing and Safety logic on {len(df)} sample tickets...\n")
    print(f"{'INDEX':<7} | {'ACTUAL COMPANY':<15} | {'ROUTED DOMAIN':<15} | {'PRE-ESCALATED?':<15}")
    print("-" * 65)
    
    for idx, row in df.iterrows():
        ticket = row.to_dict()
        
        # Test Router
        routed_domain = classify_domain(ticket)
        
        # Test Safety
        escalated = should_escalate_early(ticket)
        
        actual_company = str(ticket.get('Company', 'None'))
        if actual_company == 'nan' or actual_company == 'None':
            actual_company = 'None'
            
        print(f"#{idx:<5} | {actual_company:<15} | {routed_domain:<15} | {str(escalated):<15}")

if __name__ == "__main__":
    test_logic()
