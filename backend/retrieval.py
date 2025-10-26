import faiss
import pickle
from sentence_transformers import SentenceTransformer

#Load FAISS ndex and chunks 
index = faiss.read_index("./backend/vector_store.faiss")
with open("./backend/chunks.pkl", "rb") as f :  # rb = Read Binary
	chunks = pickle.load(f)

#Load embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def search(query, top_k=3):
	"""
	searching the best 3 embeddings for the given query 
	"""
	#Encode the query
	query_embedding = model.encode([query], convert_to_numpy = True)

	#search FAISS
	distance, indices = index.search(query_embedding, top_k)

	results = []
	for i ,idx in enumerate(indices[0]):
		results.append({
			"rank": i+1,
			"chunk": chunks[idx],
			"distances": distance[0][1]
		})
	
	return results

# --- Example Run ---
if __name__ == "__main__":
    query = "Explain pruning in decision trees"
    results = search(query, top_k=3)

    print("\n🔍 Query:", query)
    for r in results:
        print(f"\nRank {r['rank']} (score={r['distances']:.4f})")
        print(r["chunk"][:500], "...")