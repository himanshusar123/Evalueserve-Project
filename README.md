# Natural Language to SQL Insight Chatbot 🎵

An interactive, semantic-search-powered chatbot that allows business users to query the **Chinook Digital Music Store** database using plain English. 

Instead of letting an LLM freely generate SQL queries (which poses security risks and reliability issues), this application implements a robust, controlled pattern:
1. Matches the user's question to the closest pre-vetted SQL query using semantic search (Cosine Similarity via local `sentence-transformers/all-MiniLM-L6-v2` embeddings).
2. Executes the matched SQL query on a real SQLite database.
3. Sends the question + structured query results to the Google Gemini API to phrase a natural language answer, strictly grounded in the database data to eliminate hallucination risk.

---

## 🛠️ Tool Stack
- **Chatbot UI**: [Streamlit](https://streamlit.io/) (Interactive web interface)
- **Database**: SQLite ([Chinook Database](https://github.com/lerocha/chinook-database) - digital music store containing albums, tracks, customers, invoices, and employees)
- **Embedding Model**: Local open-source `sentence-transformers/all-MiniLM-L6-v2` (via Hugging Face)
- **Vector Search**: Cosine similarity calculations using `numpy`
- **LLM**: Google Gemini API via `google-generativeai` SDK
- **Language**: Python 3.11

---

## 📐 Architecture Workflow

```mermaid
graph TD
    A[User Question] --> B[Embed Question via all-MiniLM-L6-v2]
    B --> C[Cosine Similarity Search against Pre-computed Embeddings]
    C -->|Best Match > Threshold| D[Retrieve Vetted SQL Query]
    C -->|No Match| E[Return Friendly Hint & List of Supported Topics]
    D --> F[Execute SQL Query on Chinook SQLite DB]
    F --> G[Parse Results to Pandas DataFrame]
    G --> H[Format Question + SQL Code + Markdown Table]
    H --> I[Send to Google Gemini API]
    I --> J[Display Grounded Natural-Language Response in Chatbot UI]
```

---

## 🚀 Setup & Execution

### Prerequisite
Make sure you have Python 3.11+ installed.

### 1. Install Dependencies
You can use `pip` to install the requirements:
```bash
pip install -r requirements.txt
```
*(Note: Installing `sentence-transformers` will download PyTorch to perform local embeddings. This might take a few moments.)*

### 2. Configure Gemini API Key
You can configure your Google Gemini API key in two ways:
1. **Environment / `.env` File**: Create a `.env` file in the root folder and add:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
2. **UI Sidebar**: Paste the API key directly into the **Google Gemini API Key** input box in the Streamlit sidebar.

### 3. Bootstrap the System (Auto-done on app startup)
You can download the database and pre-calculate query embeddings by running the verify script, or simply launch the Streamlit app which does it automatically:
```bash
python verify_setup.py
```
This runs a program to:
- Download the `Chinook_Sqlite.sqlite` file if not present.
- Create embeddings for all pre-vetted queries and save them to `embeddings.pkl`.
- Perform semantic search and query execution sanity checks.

### 4. Run the Streamlit Chatbot
Launch the Streamlit dashboard:
```bash
streamlit run chatbot_app.py
```

---

## 📊 Vetted Business Questions Covered
The chatbot matches your input semantically to any of the following 11 business topics:
1. **Top Artists**: Finding the top 5 artists by release count.
2. **Top Customers**: Identifying the highest-spending customers.
3. **Popular Genres**: The top 5 selling genres based on tracks sold.
4. **Top Tracks**: Finding the highest revenue-generating songs.
5. **Sales by Country**: Aggregating sales numbers by billing country.
6. **Reporting Hierarchy**: Revealing who reports to whom (employee-manager relationship).
7. **Rock Albums**: Finding albums with the most Rock tracks.
8. **Annual Revenue**: Total invoice counts and sales per year.
9. **Sales Support Performance**: Best-performing sales agents by revenue supported.
10. **Long Tracks**: Identifying tracks longer than the store's average song duration.
11. **Media Distribution**: Breakdown of tracks count and percentage per media type.

---

## 💬 Example Questions to Try
- *"Who spent the most money in our store?"* (Matches Customer Purchases)
- *"Show me who the top artists are by the number of albums."* (Matches Artist Releases)
- *"Which countries bought the most music?"* (Matches Sales by Country)
- *"What is the structure of reporting in the company?"* (Matches Employees self-join)
- *"Which years did we make the most revenue?"* (Matches Annual Revenue)
