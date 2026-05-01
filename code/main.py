"""
Terminal-based support triage agent.
Usage: python code/main.py [--sample]
"""
import argparse
import pandas as pd
from tqdm import tqdm
from pathlib import Path
from config import OUTPUT_COLUMNS, SUPPORT_TICKETS_DIR, OUTPUT_CSV
from router import classify_domain
from safety import should_escalate_early
from rag import retrieve
from llm import triage

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", action="store_true", help="Run on sample tickets with validation")
    args = parser.parse_args()

    input_file = SUPPORT_TICKETS_DIR / ("sample_support_tickets.csv" if args.sample else "support_tickets.csv")
    if not input_file.exists():
        print(f"Error: Input file {input_file} not found.")
        return

    print(f"Reading tickets from: {input_file}")
    df = pd.read_csv(input_file)
    
    results = []
    
    for _, row in tqdm(df.iterrows(), total=len(df), desc="Processing tickets"):
        ticket = row.to_dict()
        
        # 1. Router
        domain = classify_domain(ticket)
        
        # 2. Safety Check
        if should_escalate_early(ticket):
            res = {
                "ticket_id": ticket.get("ticket_id", _),
                "status": "escalated",
                "product_area": domain,
                "response": "I am escalating your request to a human agent for further assistance.",
                "justification": "Pre-LLM safety/escalation rule triggered.",
                "request_type": "product_issue"
            }
        else:
            # 3. RAG Retrieve
            context = retrieve(ticket.get("Issue", ""), domain=domain)
            
            # 4. LLM Triage
            res = triage(ticket, context)
            res["ticket_id"] = ticket.get("ticket_id", _)

        # Ensure all required keys exist
        for col in OUTPUT_COLUMNS:
            if col not in res:
                res[col] = "unknown"
                
        results.append(res)
    
    output_df = pd.DataFrame(results)
    # Ensure correct column order
    output_df = output_df[OUTPUT_COLUMNS]
    
    output_df.to_csv(OUTPUT_CSV, index=False)
    print(f"\nDone! Results saved to {OUTPUT_CSV}")

if __name__ == "__main__":
    main()
