import os
import re
import json
import pickle
import numpy as np
import google.generativeai as genai

# A list of common English stopwords to improve TF-IDF performance
STOPWORDS = {
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', "you're", "you've", "you'll", "you'd",
    'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', "she's", 'her', 'hers',
    'herself', 'it', "it's", 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which',
    'who', 'whom', 'this', 'that', "that'll", 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been',
    'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if',
    'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against', 'between',
    'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out',
    'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why',
    'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
    'only', 'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', "don't", 'should',
    "should've", 'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', "aren't", 'couldn', "couldn't",
    'didn', "didn't", 'doesn', "doesn't", 'hadn', "hadn't", 'hasn', "hasn't", 'haven', "haven't", 'isn', "isn't",
    'ma', 'mightn', "mightn't", 'mustn', "mustn't", 'needn', "needn't", 'shan', "shan't", 'shouldn', "shouldn't",
    'wasn', "wasn't", 'weren', "weren't", 'won', "won't", 'wouldn', "wouldn't"
}

def clean_and_tokenize(text):
    """Lowercase, remove punctuation, and split text into words."""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    tokens = text.split()
    return [t for t in tokens if t not in STOPWORDS]

class PurePythonTFIDF:
    """
    A pure Python & NumPy TF-IDF vectorizer and search engine.
    Requires no Cython or compiled DLLs, making it 100% immune to Windows App Control policy blocks.
    """
    def __init__(self):
        self.vocab = {}
        self.idf = {}
        self.doc_vectors = []
        self.items = []

    def fit_and_transform(self, items):
        """
        items: list of dicts containing 'description' and 'query_id'
        """
        self.items = items
        self.vocab = {}
        self.doc_vectors = []
        
        # Tokenize all documents
        tokenized_docs = [clean_and_tokenize(item['description']) for item in items]
        
        # Build vocabulary
        vocab_set = set()
        for doc in tokenized_docs:
            vocab_set.update(doc)
        
        self.vocab = {word: idx for idx, word in enumerate(sorted(list(vocab_set)))}
        vocab_size = len(self.vocab)
        num_docs = len(items)
        
        if vocab_size == 0:
            return
        
        # Calculate DF (document frequency)
        df = {word: 0 for word in self.vocab}
        for doc in tokenized_docs:
            unique_words = set(doc)
            for word in unique_words:
                if word in df:
                    df[word] += 1
                    
        # Calculate IDF
        self.idf = {}
        for word, count in df.items():
            self.idf[word] = np.log((1 + num_docs) / (1 + count)) + 1
            
        # Calculate TF-IDF vectors for documents
        for doc in tokenized_docs:
            vector = np.zeros(vocab_size)
            # Term Frequency
            word_counts = {}
            for word in doc:
                word_counts[word] = word_counts.get(word, 0) + 1
                
            for word, count in word_counts.items():
                if word in self.vocab:
                    word_idx = self.vocab[word]
                    vector[word_idx] = count * self.idf[word]
            
            # Normalize vector
            norm = np.linalg.norm(vector)
            if norm > 0:
                vector = vector / norm
                
            self.doc_vectors.append(vector)

    def transform_query(self, query):
        """Convert a query string to a normalized TF-IDF vector."""
        tokens = clean_and_tokenize(query)
        vocab_size = len(self.vocab)
        vector = np.zeros(vocab_size)
        
        word_counts = {}
        for word in tokens:
            word_counts[word] = word_counts.get(word, 0) + 1
            
        for word, count in word_counts.items():
            if word in self.vocab:
                word_idx = self.vocab[word]
                vector[word_idx] = count * self.idf[word]
                
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector

    def search(self, query):
        """Compute cosine similarity against all document vectors."""
        if not self.doc_vectors:
            return None, 0.0
            
        query_vector = self.transform_query(query)
        if np.linalg.norm(query_vector) == 0:
            # Query has no overlapping vocabulary
            return None, 0.0
            
        best_idx = -1
        best_score = -1.0
        
        for idx, doc_vector in enumerate(self.doc_vectors):
            similarity = np.dot(query_vector, doc_vector)
            if similarity > best_score:
                best_score = similarity
                best_idx = idx
                
        if best_idx != -1:
            return self.items[best_idx], best_score
        return None, 0.0


class HybridSemanticMatcher:
    """
    A robust semantic matcher that supports:
    1. SentenceTransformers (local, preferred if not blocked).
    2. Gemini Embeddings (remote, highly semantic, used if local is blocked/disabled and API key is set).
    3. Pure Python TF-IDF (local, immune to policy blocks, used as absolute fallback).
    """
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.mode = "tf-idf" # Default fallback
        self.local_model = None
        self.tfidf_model = PurePythonTFIDF()
        
        # Check if local embeddings are explicitly enabled
        use_local = os.environ.get("USE_LOCAL_EMBEDDINGS", "0") == "1"
        
        if use_local:
            try:
                print("Attempting to load local SentenceTransformers model...")
                from sentence_transformers import SentenceTransformer
                self.local_model = SentenceTransformer("all-MiniLM-L6-v2")
                self.mode = "local"
                print("Successfully loaded local SentenceTransformers model.")
            except Exception as e:
                print(f"Warning: Could not initialize local SentenceTransformers ({e}).")
                self._initialize_fallback()
        else:
            print("Local SentenceTransformers disabled by default to prevent DLL loading blocks.")
            self._initialize_fallback()

    def _initialize_fallback(self):
        if self.api_key:
            self.mode = "gemini"
            genai.configure(api_key=self.api_key)
            print("Defaulted to Gemini Embeddings mode.")
        else:
            self.mode = "tf-idf"
            print("Defaulted to Pure-Python TF-IDF mode.")


    def set_api_key(self, api_key):
        self.api_key = api_key
        if self.mode == "tf-idf" and api_key:
            self.mode = "gemini"
            genai.configure(api_key=api_key)
            print("Upgraded to Gemini Embeddings mode.")

    def fit_vetted_queries(self, items):
        """
        Prepare embeddings for all vetted queries.
        items: list of dicts with 'query_id', 'description', 'sql_query', 'query_file'
        """
        self.items = items
        
        # Always fit the TF-IDF engine so it's ready as a fallback
        self.tfidf_model.fit_and_transform(items)
        
        if self.mode == "local" and self.local_model:
            try:
                print("Generating local SentenceTransformers embeddings...")
                for item in self.items:
                    item["embedding"] = self.local_model.encode(item["description"])
            except Exception as e:
                print(f"Local embedding generation failed: {e}. Falling back...")
                if self.api_key:
                    self.mode = "gemini"
                else:
                    self.mode = "tf-idf"

        # If in Gemini mode, we will generate them dynamically or when key is set
        if self.mode == "gemini" and self.api_key:
            try:
                print("Generating Gemini API embeddings...")
                descriptions = [item["description"] for item in self.items]
                response = genai.embed_content(
                    model="models/text-embedding-004",
                    content=descriptions,
                    task_type="retrieval_document"
                )
                embeddings = response['embedding']
                for idx, item in enumerate(self.items):
                    item["embedding"] = np.array(embeddings[idx])
            except Exception as e:
                print(f"Gemini API embedding generation failed: {e}. Falling back to TF-IDF.")
                self.mode = "tf-idf"

    def search(self, query, threshold=0.35):
        """
        Search for the best query.
        """
        if self.mode == "local" and self.local_model:
            try:
                query_vector = self.local_model.encode(query)
                best_match = None
                best_similarity = -1.0
                for item in self.items:
                    if "embedding" not in item:
                        continue
                    embed_vector = item["embedding"]
                    similarity = np.dot(query_vector, embed_vector) / (np.linalg.norm(query_vector) * np.linalg.norm(embed_vector))
                    if similarity > best_similarity:
                        best_similarity = similarity
                        best_match = item
                if best_similarity >= threshold:
                    return best_match, best_similarity, "SentenceTransformers (Local)"
                return None, best_similarity, "SentenceTransformers (Local)"
            except Exception as e:
                print(f"Local search failed ({e}). Falling back...")
                self.mode = "gemini" if self.api_key else "tf-idf"

        if self.mode == "gemini" and self.api_key:
            try:
                # Ensure document embeddings are populated
                if "embedding" not in self.items[0]:
                    self.fit_vetted_queries(self.items)
                
                response = genai.embed_content(
                    model="models/text-embedding-004",
                    content=query,
                    task_type="retrieval_query"
                )
                query_vector = np.array(response['embedding'][0])
                
                best_match = None
                best_similarity = -1.0
                for item in self.items:
                    if "embedding" not in item:
                        continue
                    embed_vector = item["embedding"]
                    similarity = np.dot(query_vector, embed_vector) / (np.linalg.norm(query_vector) * np.linalg.norm(embed_vector))
                    if similarity > best_similarity:
                        best_similarity = similarity
                        best_match = item
                
                # Gemini text-embedding-004 has different cosine similarity properties. 
                # Scaling threshold to adjust for higher average similarities (e.g. 0.45 threshold)
                adjusted_threshold = max(threshold, 0.4) 
                if best_similarity >= adjusted_threshold:
                    return best_match, best_similarity, "Gemini API (models/text-embedding-004)"
                return None, best_similarity, "Gemini API (models/text-embedding-004)"
            except Exception as e:
                print(f"Gemini API search failed ({e}). Falling back to TF-IDF.")
                self.mode = "tf-idf"

        # Fallback to TF-IDF
        best_match, similarity = self.tfidf_model.search(query)
        # TF-IDF cosine similarity behaves differently (usually smaller values for short text).
        # We adjust threshold to 0.15 for TF-IDF to keep it responsive.
        tfidf_threshold = max(threshold - 0.2, 0.15)
        if similarity >= tfidf_threshold:
            return best_match, similarity, "Pure Python TF-IDF (Local Fallback)"
        return None, similarity, "Pure Python TF-IDF (Local Fallback)"
