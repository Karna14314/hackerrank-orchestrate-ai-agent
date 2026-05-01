import argparse
import os
import uuid
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
from tqdm import tqdm
from config import (
    DATA_DIR, CHROMA_DIR, DOMAINS, EMBED_MODEL,
    CHUNK_SIZE, CHUNK_OVERLAP
)

def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    chunks = []
    start = 0
    if not text or not text.strip():
        return []
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start += (size - overlap)
    return chunks

def ingest(reset: bool = False):
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    
    if reset:
        print(f"Resetting collection in {CHROMA_DIR}")
        try:
            client.delete_collection("support_corpus")
        except:
            pass
            
    collection = client.get_or_create_collection(name="support_corpus")
    print(f"Loading embedding model: {EMBED_MODEL}")
    model = SentenceTransformer(EMBED_MODEL)
    
    metrics = {domain: 0 for domain in DOMAINS}
    metrics["total"] = 0
    
    all_chunks = []
    all_metadatas = []
    all_ids = []
    
    for domain in DOMAINS:
        domain_path = DATA_DIR / domain
        if not domain_path.exists():
            continue
            
        print(f"Reading files for domain: {domain}")
        files = list(domain_path.glob("**/*.md"))
        
        for file_path in tqdm(files, desc=f"Reading {domain}"):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                
                chunks = chunk_text(content, CHUNK_SIZE, CHUNK_OVERLAP)
                for i, chunk in enumerate(chunks):
                    all_chunks.append(chunk)
                    all_metadatas.append({
                        "domain": domain, 
                        "source": str(file_path.relative_to(DATA_DIR)),
                        "filename": file_path.name
                    })
                    # Use UUIDs to prevent collisions
                    all_ids.append(str(uuid.uuid4()))
            except Exception as e:
                print(f"Error reading {file_path}: {e}")
    
    if all_chunks:
        print(f"\nTotal chunks collected: {len(all_chunks)}")
        print("Starting embedding and upsert to ChromaDB...")
        
        batch_size = 100
        for i in tqdm(range(0, len(all_chunks), batch_size), desc="Embedding & Upserting"):
            batch_chunks = all_chunks[i:i + batch_size]
            batch_metadatas = all_metadatas[i:i + batch_size]
            batch_ids = all_ids[i:i + batch_size]
            
            embeddings = model.encode(batch_chunks).tolist()
            collection.upsert(
                ids=batch_ids,
                documents=batch_chunks,
                metadatas=batch_metadatas,
                embeddings=embeddings
            )
            
            # Update metrics per domain
            for meta in batch_metadatas:
                metrics[meta["domain"]] += 1
                metrics["total"] += 1
                
    print("\n--- Ingestion Metrics ---")
    for domain in DOMAINS:
        print(f"{domain}: {metrics[domain]} chunks")
    print(f"Total: {metrics['total']} chunks")
    
    if metrics["total"] < 2000:
        print("FLAG: UNDER-CHUNKED")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="Reset ChromaDB collection")
    args = parser.parse_args()
    
    ingest(reset=args.reset)
