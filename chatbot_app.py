import os
import json
import sqlite3
import pandas as pd
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv
from semantic_matcher import HybridSemanticMatcher

# Load environment variables
load_dotenv()

# App configuration and styling
st.set_page_config(
    page_title="NL to SQL Chinook Chatbot",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom premium styling via markdown
st.markdown("""
<style>
    .reportview-container {
        background: #0e1117;
    }
    .main-title {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(90deg, #FF4B4B, #FF8E53);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-title {
        font-size: 1.2rem;
        color: #a0aec0;
        margin-bottom: 2rem;
    }
    .sql-code {
        background-color: #1e293b !important;
        border-radius: 8px;
        padding: 10px;
    }
    .info-tag {
        background-color: #2d3748;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.85rem;
        font-weight: bold;
        color: #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

# Define paths
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(CURRENT_DIR, "db", "Chinook_Sqlite.sqlite")
DESCRIPTIONS_PATH = os.path.join(CURRENT_DIR, "descriptions.json")

# Database setup check helper
def check_db():
    if not os.path.exists(DB_PATH):
        st.sidebar.warning("Database not found! Downloading...")
        try:
            from db_setup import download_db
            download_db()
            st.sidebar.success("Database downloaded successfully!")
        except Exception as e:
            st.sidebar.error(f"Error downloading database: {e}")
            return False
    return True

# Load and flatten descriptions with SQL contents
def load_vetted_items():
    if not os.path.exists(DESCRIPTIONS_PATH):
        return []
        
    with open(DESCRIPTIONS_PATH, "r") as f:
        queries_data = json.load(f)
        
    vetted_items = []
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
            
        for desc in descriptions:
            vetted_items.append({
                "query_id": query_id,
                "query_file": query_file,
                "sql_query": sql_query,
                "description": desc
            })
    return vetted_items

# Execute SQL query on SQLite
def execute_sql(query):
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df, None
    except Exception as e:
        return None, str(e)

# Sidebar construction
st.sidebar.image("https://img.icons8.com/clouds/100/database.png", width=70)
st.sidebar.title("Configuration")

# 1. API Key Config
env_api_key = os.environ.get("GEMINI_API_KEY", "")
if env_api_key == "YOUR_GEMINI_API_KEY":
    env_api_key = ""

api_key = st.sidebar.text_input(
    "Google Gemini API Key", 
    type="password", 
    value=env_api_key,
    help="Get a free key from Google AI Studio. The app also reads the GEMINI_API_KEY environment variable."
)

if api_key == "YOUR_GEMINI_API_KEY":
    api_key = ""


# 2. Setup Status
st.sidebar.subheader("System Status")
db_ok = check_db()

# Load vetted items
vetted_items = load_vetted_items()

# Initialize Hybrid Semantic Matcher in session state
if "matcher" not in st.session_state:
    with st.spinner("Initializing search engine..."):
        st.session_state.matcher = HybridSemanticMatcher(api_key if api_key else None)
        st.session_state.matcher.fit_vetted_queries(vetted_items)

# Update API key if changed
if api_key:
    st.session_state.matcher.set_api_key(api_key)

# 2.5 Dynamic Model Selection
available_models = ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]
if api_key:
    try:
        genai.configure(api_key=api_key)
        # Fetch models that support text generation
        fetched_models = [
            m.name.replace("models/", "") 
            for m in genai.list_models() 
            if "generateContent" in m.supported_generation_methods
        ]
        if fetched_models:
            # Prioritize gemini-flash-latest first, then gemini-1.5-flash, then gemini-1.5-pro, then others
            def model_priority(m_name):
                if m_name == "gemini-flash-latest":
                    return 0
                elif "1.5-flash" in m_name:
                    return 1
                elif "1.5-pro" in m_name:
                    return 2
                return 3
            available_models = sorted(fetched_models, key=model_priority)

    except Exception as e:
        # Silently fall back to standard list if list_models fails (e.g. rate limit / restrictions)
        pass

selected_model = st.sidebar.selectbox(
    "Google Gemini Model",
    options=available_models,
    index=0,
    help="Select the LLM model to use for answer generation. List is populated dynamically based on your API key permissions."
)

# Show current matching mode
mode_display = {
    "local": "SentenceTransformers (Local)",
    "gemini": "Gemini API Embeddings (Remote)",
    "tf-idf": "Pure Python TF-IDF (Local Fallback)"
}
st.sidebar.info(f"**Search Engine Mode:** {mode_display.get(st.session_state.matcher.mode, st.session_state.matcher.mode)}")


# 3. Parameters
st.sidebar.subheader("Parameters")
similarity_threshold = st.sidebar.slider(
    "Similarity Threshold", 
    min_value=0.0, 
    max_value=1.0, 
    value=0.35, 
    step=0.05,
    help="Minimum cosine similarity required to match your question to a vetted SQL query."
)

# 3.5 Clear Chat
if st.sidebar.button("🗑️ Clear Chat History"):
    st.session_state.messages = []
    st.rerun()


# 4. Reference list of queries
st.sidebar.subheader("Vetted Business Questions")
with st.sidebar.expander("View supported topics"):
    if os.path.exists(DESCRIPTIONS_PATH):
        with open(DESCRIPTIONS_PATH, "r") as f:
            vetted_list = json.load(f)
        for idx, item in enumerate(vetted_list):
            st.markdown(f"**Topic {idx+1}:** {item['descriptions'][0]}")
    else:
        st.text("No query metadata found.")

# Main Page UI
st.markdown("<div class='main-title'>🎵 SQL Insight Chatbot</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-title'>Ask business questions about the Chinook Music Store database in plain English</div>", unsafe_allow_html=True)

# Warn if API Key is missing
if not api_key:
    st.warning("⚠️ Google Gemini API key is missing. Please enter your API key in the sidebar to generate natural language answers.")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        # If there is SQL query metadata, display it
        if "sql_details" in message:
            details = message["sql_details"]
            with st.expander("🔍 Matched SQL Query & Raw Results"):
                st.markdown(f"<span class='info-tag'>Method: {details['engine_name']}</span> &nbsp; <span class='info-tag'>Similarity Score: {details['similarity']:.2f}</span>", unsafe_allow_html=True)
                st.markdown(f"**Matched Question Description:** *\"{details['description']}\"*")
                st.code(details["sql_query"], language="sql")
                st.markdown("**Query Results:**")
                st.dataframe(details["dataframe"])

# User Input Loop
if user_question := st.chat_input("What were the top 5 most popular genres?"):
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_question)
    st.session_state.messages.append({"role": "user", "content": user_question})

    with st.chat_message("assistant"):
        # Placeholder for chatbot status indicators
        status_placeholder = st.empty()
        
        # 1. Semantic Retrieval
        status_placeholder.text("🧠 Performing semantic search...")
        best_match, similarity, engine_name = st.session_state.matcher.search(user_question, similarity_threshold)
        
        if not best_match:
            status_placeholder.empty()
            error_response = f"I'm sorry, I couldn't find a pre-vetted SQL query that matches your question (highest similarity score was `{similarity:.2f}` using `{engine_name}`, which is below the threshold of `{similarity_threshold:.2f}`).\n\nPlease try asking about topics such as top customers, top artists, sales by country, popular genres, employee managers, annual sales, or track lengths."
            st.markdown(error_response)
            st.session_state.messages.append({"role": "assistant", "content": error_response})
        else:
            sql_query = best_match["sql_query"]
            match_description = best_match["description"]
            
            # 2. Execute SQL Query
            status_placeholder.text("⚡ Executing SQL query against Chinook DB...")
            df, error = execute_sql(sql_query)
            
            if error:
                status_placeholder.empty()
                err_response = f"Error executing query: `{error}`"
                st.error(err_response)
                st.session_state.messages.append({"role": "assistant", "content": err_response})
            elif df is None or df.empty:
                status_placeholder.empty()
                empty_response = f"The query was executed successfully but returned zero results."
                st.markdown(empty_response)
                st.session_state.messages.append({"role": "assistant", "content": empty_response})
            else:
                # 3. Use Gemini to generate final natural-language response
                status_placeholder.text("🤖 Generating natural language response...")
                
                # Format markdown table representation for LLM
                try:
                    table_str = df.to_markdown(index=False)
                except Exception:
                    table_str = df.to_string(index=False)
                
                # Setup Gemini Model Prompt
                prompt = f"""
You are a helpful and professional business intelligence chatbot for the Chinook digital music store.
The user asked: "{user_question}"

To answer this question, we ran the following pre-vetted SQL query on our SQLite database:
```sql
{sql_query}
```

The execution of this query returned these raw results:
{table_str}

Task:
Provide a clear, natural-language, conversational response answering the user's question based ONLY on the query results.

Rules:
1. Ground your answer STRICTLY in the query results provided above. Do NOT hallucinate any numbers, names, dates, or facts.
2. Concatenate or directly quote numbers and names from the result table to avoid formatting discrepancies.
3. Be concise and professional. Write 2-3 clear sentences.
4. Keep the numbers exactly as they appear in the query results.
5. If the query result doesn't contain enough information to answer the question, say so and explain what is in the table.
"""
                
                # Call LLM
                final_answer = ""
                if api_key:
                    try:
                        genai.configure(api_key=api_key)
                        gemini_model = genai.GenerativeModel(selected_model)
                        response = gemini_model.generate_content(prompt)
                        final_answer = response.text.strip()
                    except Exception as e:
                        final_answer = f"Error generating answer with Gemini ({selected_model}): {e}\n\nHere are the raw results:"

                else:
                    final_answer = "Gemini API Key is not set. Here is the raw data matched from your question:"

                # Remove status indicator
                status_placeholder.empty()
                
                # Display output
                st.markdown(final_answer)
                
                # Display SQL Details Accordion
                sql_details = {
                    "description": match_description,
                    "similarity": similarity,
                    "sql_query": sql_query,
                    "dataframe": df,
                    "engine_name": engine_name
                }
                
                with st.expander("🔍 Matched SQL Query & Raw Results"):
                    st.markdown(f"<span class='info-tag'>Method: {engine_name}</span> &nbsp; <span class='info-tag'>Similarity Score: {similarity:.2f}</span>", unsafe_allow_html=True)
                    st.markdown(f"**Matched Question Description:** *\"{match_description}\"*")
                    st.code(sql_query, language="sql")
                    st.markdown("**Query Results:**")
                    st.dataframe(df)
                
                # Append to session state history
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": final_answer,
                    "sql_details": sql_details
                })
