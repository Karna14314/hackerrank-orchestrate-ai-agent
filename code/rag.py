import chromadb
from sentence_transformers import SentenceTransformer
from config import CHROMA_DIR, EMBED_MODEL, TOP_K

DEBUG = True

class RAGRetriever:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        self.collection = self.client.get_collection("support_corpus")
        self.model = SentenceTransformer(EMBED_MODEL)

    def retrieve(self, query: str, domain: str = None, top_k: int = TOP_K) -> list[dict]:
        query_embedding = self.model.encode([query]).tolist()[0]
        
        where = {}
        if domain and domain != "unknown":
            where = {"domain": domain}
        
        # ChromaDB expects None instead of empty dict for where
        query_where = where if where else None
            
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=query_where
        )
        
        chunks = []
        for i in range(len(results["ids"][0])):
            chunk = {
                "id": results["ids"][0][i],
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "score": results["distances"][0][i]
            }
            chunks.append(chunk)
            
            if DEBUG:
                print(f"\n[DEBUG] Result {i+1}:")
                print(f"  Score: {chunk['score']:.4f}")
                print(f"  Domain: {chunk['metadata']['domain']}")
                print(f"  Source: {chunk['metadata']['source']}")
                print(f"  Snippet: {chunk['text'][:150]}...")
                
        return chunks

def retrieve(query: str, domain: str = None, top_k: int = TOP_K) -> list[dict]:
    retriever = RAGRetriever()
    return retriever.retrieve(query, domain, top_k)

def test_retrieval():
    print("--- Running Retrieval Diagnostics ---")
    test_cases = [
        ("reset password", "hackerrank"),
        ("refund not processed", "visa"),
        ("data privacy policy", "claude"),
        ("assessment cheating flagged", "hackerrank"),
        ("account hacked", None)
    ]
    
    all_scores = []
    
    for query, domain in test_cases:
        print(f"\nTEST CASE: Query='{query}', Domain='{domain}'")
        chunks = retrieve(query, domain)
        if chunks:
            scores = [c["score"] for c in chunks]
            all_scores.extend(scores)
            
            # Simple assessment
            min_score = min(scores)
            if min_score > 0.5: # ChromaDB distances are often cosine distance (0 to 2)
                # Note: ChromaDB default distance is L2. 
                # Lower is better for L2. 
                # If it's cosine similarity, higher is better.
                # Let's assume L2 for now as it's the default.
                pass

    if all_scores:
        avg_score = sum(all_scores) / len(all_scores)
        print(f"\nGlobal Score Stats: Min={min(all_scores):.4f}, Max={max(all_scores):.4f}, Avg={avg_score:.4f}")

if __name__ == "__main__":
    test_retrieval()
