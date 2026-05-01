# HackerRank Orchestrate: Support Triage AI

An advanced, terminal-based AI support agent designed to triage and resolve support tickets for **HackerRank**, **Claude**, and **Visa** using a RAG-based (Retrieval-Augmented Generation) architecture.

## 1. Project Overview
This agent is built to handle real-world support workflows with a focus on safety, accuracy, and engineering hygiene. It processes incoming tickets from `support_tickets/support_tickets.csv` and outputs structured JSON responses to `output.csv`.

The core philosophy of this project is **Defense in Depth**, a 3-layer security and quality architecture that ensures the agent remains grounded in documentation and safe from malicious inputs.

---

## 2. Architecture & Approach: "Defense in Depth"

### Layer 1: Pre-LLM Safety & Routing
*   **Safety Filter (`safety.py`)**: Before reaching the LLM, every ticket is scanned for high-risk keywords (fraud, system outages, billing disputes). Matches are escalated immediately to human agents, preventing hallucinations on sensitive topics and saving token costs.
*   **Deterministic Routing (`router.py`)**: Tickets are mapped to specific domains based on keyword patterns. Out-of-scope or generic queries (e.g., "Thank you" or unrelated pop-culture questions) are flagged as `unknown`, preventing cross-domain context leakage.

### Layer 2: RAG & Strict Grounding
*   **Vector Database (`rag.py`)**: Uses **ChromaDB** and the `all-MiniLM-L6-v2` embedding model to index over 13,000 document chunks from the Markdown corpus.
*   **Strict Prompting (`prompts.py`)**: Uses a high-performance **Llama 3 70B** model (via NVIDIA Build API). The system prompt enforces a "No Fabrication" policy, requiring the model to escalate if the answer is not explicitly found in the retrieved RAG context.

### Layer 3: Cross-Lingual RAG Support
*   **Global Readiness**: The system handles multi-lingual support tickets natively. It translates the user's intent, searches the English support corpus, and generates a response in the user's original language, ensuring a consistent support experience across 100+ languages.

---

## 3. Setup & Execution Instructions

### Prerequisites
*   Python 3.10+
*   NVIDIA Build API Key (for Llama 3 70B)

### 1. Installation
Create a virtual environment and install dependencies:
```bash
python -m venv .venv
.venv\Scripts\activate  # On Windows
# source .venv/bin/activate # On Unix
pip install -r code/requirements.txt
```

### 2. Environment Configuration
Create a `.env` file in the root directory and add your API key:
```env
NVIDIA_API_KEY=your_api_key_here
```

### 3. Data Ingestion
Build the vector database by processing the support documentation:
```bash
python code/ingest.py --reset
```

### 4. Running the Triage Engine
Process the support tickets and generate the `output.csv`:
```bash
# Run on sample data for verification
python code/main.py --sample

# Run on the full challenge dataset
python code/main.py
```

---

## 4. Evaluation Criteria Compliance
*   **Engineering Hygiene**: Clear modular structure (`router`, `safety`, `rag`, `llm`).
*   **Determinism**: Set to `temperature: 0.0` for consistent results.
*   **Safety**: Multi-layered escalation for fraud, PII, and outages.
*   **Evaluation Path**: Main entry point is `code/main.py`.

---
*Built for the HackerRank Orchestrate Hackathon (May 2026).*