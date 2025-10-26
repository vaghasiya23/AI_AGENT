# chunk_and_embed.py

from sentence_transformers import SentenceTransformer
import faiss
import os
import pickle

# Load your ingested text
with open("./backend/ingested_text.txt", "r", encoding="utf-8") as f:
    raw_text = f.read()

# Step 1: Chunking function
def chunk_text(text, chunk_size, overlap):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks

chunks = chunk_text(raw_text, chunk_size=300, overlap=50)
print(f"✅ Total Chunks Created: {len(chunks)}")

# Step 2: Load embedding model (small, free, good)
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Step 3: Create embeddings
embeddings = model.encode(chunks, convert_to_numpy=True)

# Step 4: Store in FAISS
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(embeddings)

print(embeddings.shape, "embeddings shape")

# Save FAISS index
faiss.write_index(index, "./backend/vector_store.faiss")

# Save chunks separately (so we know which vector = which text)
with open("./backend/chunks.pkl", "wb") as f:
    pickle.dump(chunks, f)

print("🎉 Embeddings saved to vector_store.faiss and chunks.pkl")
