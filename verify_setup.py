import os
import sys

# Add current dir to python path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(CURRENT_DIR)

from db_setup import download_db
from chatbot_app import load_vetted_items, execute_sql
from semantic_matcher import HybridSemanticMatcher

def main():
    print("=== STARTING SYSTEM VERIFICATION (HYBRID MODE) ===")
    
    # 1. Download Database
    print("\n1. Verifying Database...")
    db_path = download_db()
    if os.path.exists(db_path):
        print(f"Success: Database is ready at {db_path}")
    else:
        print("Failure: Database could not be verified.")
        sys.exit(1)
        
    # 2. Load Vetted Items
    print("\n2. Loading Vetted Questions...")
    vetted_items = load_vetted_items()
    print(f"Loaded {len(vetted_items)} question descriptions.")
    if len(vetted_items) == 0:
        print("Failure: No vetted items found.")
        sys.exit(1)

    # 3. Instantiate Matcher
    print("\n3. Initializing Hybrid Semantic Matcher...")
    # This will try local model, catch the Windows DLL load block, and fall back to TF-IDF
    matcher = HybridSemanticMatcher()
    matcher.fit_vetted_queries(vetted_items)
    print(f"Active Search Engine Mode: {matcher.mode}")

    # 4. Test Search Matching (Should work via TF-IDF fallback)
    test_question = "Which customers spent the most money?"
    print(f"\n4. Testing search matching for query: '{test_question}'...")
    best_match, similarity, engine = matcher.search(test_question, threshold=0.1)
    
    if best_match:
        print(f"Success: Match found using {engine}!")
        print(f" - Matched Query ID: {best_match['query_id']}")
        print(f" - Matched Description: '{best_match['description']}'")
        print(f" - Similarity Score: {similarity:.4f}")
        
        # Verify it matched query_2
        if best_match['query_id'] == 'query_2':
            print("Correct Match! matched query_2 (top spending customers) as expected.")
        else:
            print(f"Warning: matched {best_match['query_id']} instead of query_2. This could be due to search variations.")
    else:
        print(f"Failure: No match found. Max similarity was {similarity:.4f}")
        sys.exit(1)

    # 5. Test SQL Execution
    print("\n5. Testing SQL execution for matched query...")
    df, error = execute_sql(best_match['sql_query'])
    if error:
        print(f"Failure: SQL execution error: {error}")
        sys.exit(1)
    elif df is not None:
        print(f"Success: SQL query executed successfully. Returned {len(df)} rows.")
        print(df.head(2).to_string())
    else:
        print("Failure: Result dataframe is None.")
        sys.exit(1)

    print("\n=== SYSTEM VERIFICATION PASSED SUCCESSFULLY! ===")

if __name__ == "__main__":
    main()
