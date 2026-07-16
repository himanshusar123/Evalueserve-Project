import os
import json
import pickle

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DESCRIPTIONS_PATH = os.path.join(CURRENT_DIR, "descriptions.json")
EMBEDDINGS_PATH = os.path.join(CURRENT_DIR, "embeddings.pkl")

def generate_embeddings(force=False):
    if not force and os.path.exists(EMBEDDINGS_PATH):
        print(f"Embeddings file already exists at {EMBEDDINGS_PATH}. Use force=True to regenerate.")
        return

    print("Loading sentence-transformers package...")
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        print("sentence-transformers is not installed. Please install it using: pip install sentence-transformers")
        raise

    print(f"Loading embedding model '{EMBEDDING_MODEL_NAME}' (this might take a few moments on first run)...")
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    if not os.path.exists(DESCRIPTIONS_PATH):
        raise FileNotFoundError(f"Descriptions file not found at {DESCRIPTIONS_PATH}")

    with open(DESCRIPTIONS_PATH, "r") as f:
        queries_data = json.load(f)

    print("Generating embeddings for query descriptions...")
    embedded_items = []
    
    for item in queries_data:
        query_id = item["id"]
        query_file = item["query_file"]
        descriptions = item["descriptions"]
        
        # Read the SQL query from the file
        sql_path = os.path.join(CURRENT_DIR, query_file)
        if os.path.exists(sql_path):
            with open(sql_path, "r") as sql_f:
                sql_query = sql_f.read()
        else:
            sql_query = ""
            print(f"Warning: SQL file not found at {sql_path}")

        for desc in descriptions:
            print(f" - Embedding description for {query_id}: '{desc}'")
            # Generate embedding
            embedding = model.encode(desc)
            
            embedded_items.append({
                "query_id": query_id,
                "query_file": query_file,
                "sql_query": sql_query,
                "description": desc,
                "embedding": embedding
            })

    # Save to pickle file
    with open(EMBEDDINGS_PATH, "wb") as f:
        pickle.dump(embedded_items, f)
    
    print(f"Embeddings saved successfully to {EMBEDDINGS_PATH}. Total embedded descriptions: {len(embedded_items)}")

if __name__ == "__main__":
    generate_embeddings(force=True)
