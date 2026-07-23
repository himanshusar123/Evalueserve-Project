import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    """Set the background color of a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Set the padding (margins) of a table cell in twentieths of a point (dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_page_number(run):
    """Helper to inject page number fields into a run (footer)."""
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "PAGE"
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    
    r = run._r
    r.append(fldChar1)
    r.append(instrText)
    r.append(fldChar2)
    r.append(fldChar3)

def add_total_pages(run):
    """Helper to inject total pages fields into a run (footer)."""
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = "NUMPAGES"
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    
    r = run._r
    r.append(fldChar1)
    r.append(instrText)
    r.append(fldChar2)
    r.append(fldChar3)

def build_document():
    doc = docx.Document()
    
    # Page setup
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        
        # Configure Header & Footer
        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("Evalueserve Project | Interview Preparation Guide")
        hrun.font.name = 'Calibri'
        hrun.font.size = Pt(8.5)
        hrun.font.italic = True
        hrun.font.color.rgb = RGBColor(128, 128, 128)
        
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        frun1 = fp.add_run("Page ")
        frun1.font.name = 'Calibri'
        frun1.font.size = Pt(9)
        frun1.font.color.rgb = RGBColor(128, 128, 128)
        add_page_number(frun1)
        
        frun2 = fp.add_run(" of ")
        frun2.font.name = 'Calibri'
        frun2.font.size = Pt(9)
        frun2.font.color.rgb = RGBColor(128, 128, 128)
        add_total_pages(frun2)

    # Document Palette
    NAVY = RGBColor(12, 35, 64)       # Primary Headings
    BLUE = RGBColor(29, 78, 216)      # Sub Headings
    CHARCOAL = RGBColor(51, 51, 51)   # Body Text
    MUTED_RED = RGBColor(180, 50, 50) # Highlight / Questions
    
    # Custom styles
    # Normal (Body Text)
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Calibri'
    style_normal.font.size = Pt(11)
    style_normal.font.color.rgb = CHARCOAL
    style_normal.paragraph_format.line_spacing = 1.15
    style_normal.paragraph_format.space_after = Pt(6)

    # Document Title Page
    title_p = doc.add_paragraph()
    title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_p.paragraph_format.space_before = Pt(36)
    title_p.paragraph_format.space_after = Pt(12)
    t_run = title_p.add_run("INTERVIEW PREPARATION GUIDE\n")
    t_run.font.name = 'Calibri'
    t_run.font.size = Pt(26)
    t_run.font.bold = True
    t_run.font.color.rgb = NAVY
    
    st_run = title_p.add_run("Natural Language to SQL Insight Chatbot (Chinook Digital Music Store)\n")
    st_run.font.name = 'Calibri'
    st_run.font.size = Pt(16)
    st_run.font.italic = True
    st_run.font.color.rgb = BLUE
    
    metadata_p = doc.add_paragraph()
    metadata_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    metadata_p.paragraph_format.space_after = Pt(48)
    m_run = metadata_p.add_run("A comprehensive 100+ Question & Answer Study Guide covering Architecture, Semantic Matching, Database Schema, Streamlit UI, LLM Grounding, and Software Engineering Principles.")
    m_run.font.size = Pt(11)
    m_run.font.color.rgb = CHARCOAL
    
    doc.add_page_break()

    # Define Categories
    categories = [
        {
            "title": "Category 1: System Architecture, Workflow & High-Level Design",
            "questions": [
                {
                    "q": "What is the high-level architecture and processing workflow of the Natural Language to SQL Insight Chatbot?",
                    "a": "The application follows a structured modular workflow:\n1. User enters a plain-English question in the Streamlit UI.\n2. The system tokenizes the question and calculates its semantic vector embedding.\n3. The vector is compared against a pre-computed database of vetted question embeddings using Cosine Similarity.\n4. If the best match exceeds the required similarity threshold, the corresponding pre-vetted SQL query is retrieved.\n5. The SQL query is executed against the local SQLite database (Chinook database).\n6. The SQL results are parsed into a Pandas DataFrame and formatted as a Markdown table.\n7. The original question, the vetted SQL query, and the markdown table results are sent in a grounded prompt to the Google Gemini API.\n8. Gemini generates a natural language, professional summary strictly based on the results, which is displayed in the chatbot chat history."
                },
                {
                    "q": "Why was a 'pre-vetted SQL query' approach chosen over letting an LLM generate SQL queries directly on the fly?",
                    "a": "Direct LLM text-to-SQL generation poses major security and reliability issues:\n- Security Risks: Allowing arbitrary SQL generation opens the door to SQL Injection, unauthorized data access, database modification, or denial-of-service (DoS) attacks.\n- Hallucination & Accuracy: LLMs can hallucinate non-existent tables/columns, construct invalid joins, or generate logical errors that produce incorrect data without throwing syntax errors.\n- Determinism: Businesses need verified, deterministic answers to key business metrics. Pre-vetting the SQL queries ensures they are optimized, database-compliant, and audited by database administrators (DBAs) before deployment."
                },
                {
                    "q": "What are the limitations of this pre-vetted SQL hybrid architecture?",
                    "a": "The primary limitation is flexibility. The chatbot is strictly limited to answering questions that map to the 11 pre-vetted SQL topics. If a user asks a query outside this scope (e.g., 'What is the billing address of customer ID 5?'), the semantic search will either fail to find a match above the threshold or match it to a wrong topic, returning a fallback prompt listing supported topics. It cannot answer arbitrary ad-hoc questions outside the predefined set."
                },
                {
                    "q": "How does this system prevent LLM hallucinations in the generated natural-language response?",
                    "a": "The system enforces strict grounding rules in the prompt sent to Google Gemini:\n- The prompt explicitly instructs Gemini to answer the question using *only* the provided SQL query results.\n- It forbids Gemini from hallucinating or bringing in outside knowledge.\n- It instructs the model to concatenate or quote names and numbers directly from the table to prevent representation errors.\n- In addition, if the SQL query returns zero rows, the application bypasses the LLM call entirely and returns a static response, preventing the LLM from trying to invent data for an empty table."
                },
                {
                    "q": "Describe the boot-strapping lifecycle of this application upon startup.",
                    "a": "When the Streamlit application starts:\n1. It imports dependencies and loads environment configurations via `dotenv`.\n2. It verifies the existence of the Chinook SQLite database file (`Chinook_Sqlite.sqlite` under the `db` directory) and automatically downloads it from a public raw GitHub URL if it is missing.\n3. It loads the vetted business question descriptions from `descriptions.json`.\n4. It instantiates the `HybridSemanticMatcher` and pre-computes/caches the vector representations for all vetted query descriptions (saving them to `embeddings.pkl` if using the local model script).\n5. It loads the chat history UI and displays the sidebar with the configurations."
                },
                {
                    "q": "Explain the role of the `verify_setup.py` script in the project.",
                    "a": "The `verify_setup.py` script serves as a standalone system integration test and bootstrapping tool. It verifies the following pipeline steps:\n1. Database Download: Downloads the Chinook database if not present.\n2. Metadata Loading: Reads and parses `descriptions.json`.\n3. Matcher Initialization: Instantiates the matcher and fits descriptions.\n4. Matching Verification: Simulates a test search ('Which customers spent the most money?') and asserts that it matches the expected vetted query (`query_2`).\n5. Execution Verification: Executes the SQL query and asserts that a non-empty Pandas DataFrame is returned. It prints verification success, making it ideal for CI/CD pipeline checks."
                },
                {
                    "q": "How does the system handle query matching failures?",
                    "a": "If the semantic similarity of the user's question to the best matching vetted description is below the configured threshold, the app:\n1. Bypasses SQL execution and LLM summary steps.\n2. Returns a friendly fallback message stating that it could not match the question to a pre-vetted topic.\n3. Displays the similarity score and matching engine used.\n4. Recommends a list of supported business topics (e.g., top customers, annual sales, employee managers) to help the user rephrase their question."
                },
                {
                    "q": "Where does the database file get saved locally, and how is this configured in python?",
                    "a": "The SQLite database file is saved under `db/Chinook_Sqlite.sqlite` in the project root directory. The path is configured dynamically in Python using `os.path.dirname(os.path.abspath(__file__))` to resolve the current file location, ensuring that the project remains portable and runs seamlessly regardless of the directory from which it is launched."
                },
                {
                    "q": "How would you handle a production database transition from SQLite to PostgreSQL in this architecture?",
                    "a": "To transition to PostgreSQL:\n1. Change the database connection library in `chatbot_app.py` from `sqlite3` to a PostgreSQL adapter like `psycopg2` or `SQLAlchemy`.\n2. Update the connection parameters to read from environment variables (host, port, user, password, database).\n3. Audit and revise the vetted SQL queries in `queries/` to ensure they use PostgreSQL-compatible syntax (e.g., replacing SQLite's `strftime` with PostgreSQL's `to_char` or `EXTRACT`)."
                },
                {
                    "q": "Why is the file `descriptions.json` critical for the application's matching engine?",
                    "a": "It contains the metadata registry of all pre-vetted queries. For each query, it lists: \n- `id`: Unique identifier for the query (e.g. `query_1`).\n- `query_file`: Path to the corresponding SQL file.\n- `descriptions`: A list of alternative paraphrases representing how a user might ask for this information. The matcher uses these paraphrases to construct the vector database, mapping different phrasing variants to the correct SQL execution path."
                },
                {
                    "q": "What is the runtime benefit of storing SQL queries in individual `.sql` files instead of Python strings?",
                    "a": "Storing SQL queries in separate files has several software engineering benefits:\n- Readability & Maintainability: SQL queries can be formatted, commented, and edited using native SQL editors with syntax highlighting.\n- Separation of Concerns: SQL code is kept distinct from Python application logic.\n- Version Control: Changes to queries can be tracked cleanly in Git diffs without modifying Python application scripts."
                },
                {
                    "q": "How does the application load the SQL code dynamically at runtime?",
                    "a": "In `load_vetted_items()`, the application reads `descriptions.json`, iterates over the queries, and dynamically opens each path specified in the `query_file` field. It reads the file contents using a standard Python `open(sql_path, 'r')` block and stores the query text as a string in the vetted items list."
                },
                {
                    "q": "How can you run multiple instances of the chatbot locally without database interference?",
                    "a": "Since SQLite is file-based and the application only performs `SELECT` (read-only) queries against the Chinook database, multiple Streamlit processes can read the same database file concurrently without locking issues. Streamlit automatically isolates session state for each client socket connection, allowing independent user sessions."
                },
                {
                    "q": "If we want to add a 12th query to the chatbot, what steps must we follow?",
                    "a": "To add a new query:\n1. Create a new SQL file (e.g. `query_12.sql`) inside the `queries/` directory containing the vetted query.\n2. Open `descriptions.json` and append a new JSON object containing a unique `id` ('query_12'), the `query_file` path, and a list of 4-5 descriptive paraphrases that users might ask.\n3. Restart the Streamlit application (or clear session state) to reload and re-index the new embeddings."
                },
                {
                    "q": "What is the role of `requirements.txt` and why are minimum versions specified?",
                    "a": "The `requirements.txt` file lists all third-party libraries needed to run the project. Specifying minimum versions (e.g. `streamlit>=1.30.0`) ensures that the application uses features and API contracts that are compatible with the written code, avoiding crashes due to breaking changes in older package releases."
                }
            ]
        },
        {
            "title": "Category 2: Semantic Matching, Vector Embeddings & Fallback Mechanisms",
            "questions": [
                {
                    "q": "Describe the HybridSemanticMatcher class and its design goal.",
                    "a": "The `HybridSemanticMatcher` is designed to provide robust, cross-platform semantic search with high availability. It abstracts the search method by supporting three different execution modes depending on the runtime environment:\n1. Local SentenceTransformers (high accuracy, local execution)\n2. Remote Gemini Embeddings (highly semantic, cloud execution)\n3. Pure Python TF-IDF (local fallback, no native DLL dependencies)\nThis ensures that if the environment blocks local model loading or lacks internet access, the application remains functional."
                },
                {
                    "q": "Why is the TF-IDF search mode referred to as 'immune to Windows App Control policy blocks'?",
                    "a": "In enterprise Windows environments, App Control policies often restrict the execution or loading of unverified dynamic link libraries (.dll files) compiled for packages like PyTorch, numpy, or scikit-learn. Because the `PurePythonTFIDF` class is written in pure Python and basic NumPy operations (which are standard and less restricted), it avoids loading compiled C++ binaries that trigger security policy blocks."
                },
                {
                    "q": "How does the custom PurePythonTFIDF class build its vocabulary?",
                    "a": "In `fit_and_transform(items)`:\n1. It tokenizes and cleans all document descriptions.\n2. It collects all unique terms from these tokenized documents into a set.\n3. It sorts the unique terms and assigns each a unique column index, creating the vocabulary mapping `{word: column_index}`."
                },
                {
                    "q": "What is Term Frequency (TF) in the custom TF-IDF implementation and how is it computed?",
                    "a": "Term Frequency measures how frequently a term occurs in a document. In `PurePythonTFIDF`, for a given document (query description), it counts the occurrences of each word in the tokenized document and populates the term's index in a vector with that count: `TF = word_count`. This is then normalized using L2 normalization to ensure that document length does not skew the vector scale."
                },
                {
                    "q": "How does the custom PurePythonTFIDF calculate IDF, and what does it represent?",
                    "a": "IDF (Inverse Document Frequency) measures how important a term is across the entire corpus. If a word appears in many documents, its IDF is low. In the code, it is calculated as:\n`self.idf[word] = np.log((1 + num_docs) / (1 + count)) + 1`\nwhere `num_docs` is the total number of descriptions and `count` is the number of descriptions containing the word. The '+1' handles smoothing, preventing division by zero and ensuring words with document frequency equal to total documents still have non-zero weight."
                },
                {
                    "q": "Explain how query tokenization and stopword removal work in clean_and_tokenize.",
                    "a": "The function `clean_and_tokenize(text)`:\n1. Converts the input text to lowercase.\n2. Uses regular expressions to replace punctuation characters with spaces: `re.sub(r'[^\\w\\s]', ' ', text)`.\n3. Splits the text into individual words (tokens) by whitespace.\n4. Filters out tokens that are present in the `STOPWORDS` set (which contains common English words like 'the', 'is', 'at', 'which')."
                },
                {
                    "q": "What mathematical formula is used to normalize vectors in PurePythonTFIDF, and why?",
                    "a": "It uses L2 normalization (Euclidean norm). The code calculates `norm = np.linalg.norm(vector)`. If the norm is greater than 0, it divides the vector by the norm: `vector = vector / norm`. This forces the vector length to 1. By normalizing the vectors, the dot product between two vectors becomes exactly equal to their cosine similarity, simplifying the search step to a simple matrix multiplication or dot product."
                },
                {
                    "q": "What embedding model is loaded in local mode, and what library provides it?",
                    "a": "In local mode, the matcher loads the `sentence-transformers/all-MiniLM-L6-v2` model from Hugging Face, managed by the `sentence-transformers` library (which uses PyTorch under the hood)."
                },
                {
                    "q": "Explain the advantages of dense embeddings (like MiniLM) over sparse embeddings (like TF-IDF).",
                    "a": "Dense embeddings capture semantic meaning and context (e.g., 'purchased' and 'bought' will have highly similar vectors). Sparse embeddings like TF-IDF rely on exact keyword matching, so if a query uses synonyms not present in the vetted descriptions, TF-IDF will fail to find a match."
                },
                {
                    "q": "How does Gemini Embeddings mode fetch vector representations? Which model is used?",
                    "a": "Gemini Embeddings mode uses the `google-generativeai` SDK. It configures the API key and calls:\n`genai.embed_content(model='models/text-embedding-004', content=text, task_type='retrieval_document')`\nIt uses the model `models/text-embedding-004` to generate dense 768-dimensional embeddings."
                },
                {
                    "q": "Why is the similarity threshold set differently for Gemini Embeddings, local MiniLM, and TF-IDF?",
                    "a": "Cosine similarity score distributions depend on the vector space:\n- Local MiniLM vectors are highly aligned for semantic matches, so `0.35` is a reliable threshold.\n- Gemini's `text-embedding-004` produces embeddings with higher baseline similarity (vectors are clustered closer), so the threshold is adjusted to `0.40` to avoid false positive matches.\n- TF-IDF vectors are sparse, resulting in very low dot products for short queries. Its threshold is lowered to `0.15` to ensure users still get matches."
                },
                {
                    "q": "How does the search method in HybridSemanticMatcher compute cosine similarity between the query and pre-vetted items?",
                    "a": "For local and Gemini modes, it computes the dot product divided by the product of the L2 norms:\n`similarity = np.dot(query_vector, embed_vector) / (np.linalg.norm(query_vector) * np.linalg.norm(embed_vector))`\nFor TF-IDF, it uses `np.dot(query_vector, doc_vector)`. Since both vectors are pre-normalized to unit length in TF-IDF, the dot product is mathematically equal to the cosine similarity."
                },
                {
                    "q": "What happens if a user inputs a query containing only stopwords (e.g., 'What is the')?",
                    "a": "The `clean_and_tokenize` function will filter out all words, returning an empty token list. In TF-IDF, the query vector will have a norm of 0, resulting in a similarity score of 0.0, and the matcher will return no match, outputting the fallback message."
                },
                {
                    "q": "How does the environment variable `USE_LOCAL_EMBEDDINGS` change the matcher initialization?",
                    "a": "If `USE_LOCAL_EMBEDDINGS` is set to `'1'`, the matcher will attempt to load `sentence-transformers` locally. If it is set to `'0'` (the default) or is missing, the application disables local loading immediately to prevent potential DLL loading blocks on Windows, falling back to Gemini API or TF-IDF."
                },
                {
                    "q": "What is the shape of the vector generated by sentence-transformers/all-MiniLM-L6-v2?",
                    "a": "It generates a 1D NumPy array of shape `(384,)` (a 384-dimensional dense floating-point vector)."
                },
                {
                    "q": "How does the project use caching to avoid repeating local embedding calculations?",
                    "a": "In `embed_queries.py`, after embedding descriptions, the list of dicts with pre-computed vectors is saved to a file called `embeddings.pkl` using `pickle.dump`. When starting, the application can load `embeddings.pkl` directly using `pickle.load` instead of re-running the neural network model on CPU/GPU."
                },
                {
                    "q": "Explain the fallback sequence in HybridSemanticMatcher when search modes fail.",
                    "a": "If local mode fails (e.g. module import error, missing weights), the matcher catches the exception and falls back to Gemini mode (if API key is present). If Gemini mode fails (e.g. network timeout, rate limit, invalid key), it catches the exception and falls back to TF-IDF mode."
                },
                {
                    "q": "What is the difference between task_type='retrieval_document' and task_type='retrieval_query' in Gemini embeddings?",
                    "a": "In Gemini's embedding API:\n- `retrieval_document` is used to embed the target texts (the pre-vetted descriptions in the database) that need to be searched.\n- `retrieval_query` is used to embed the search query (the user's question). This tells the model to optimize the vector projections specifically for asymmetric query-document search."
                },
                {
                    "q": "How would you handle language translation in semantic matching if users query in Spanish or German?",
                    "a": "Since `all-MiniLM-L6-v2` is English-only, we would need to: \n1. Replace it with a multilingual embedding model like `paraphrase-multilingual-MiniLM-L12-v2` or use Google's Gemini embeddings which support multilingual queries.\n2. Translate the input query to English before matching."
                },
                {
                    "q": "How can you debug semantic matching when it matches the wrong SQL query?",
                    "a": "You can print out or log the similarity scores for all candidate queries. In the Streamlit UI, expanding the 'Matched SQL Query & Raw Results' box shows the matched description and similarity score, helping developers see if a different query scored close to the winner."
                },
                {
                    "q": "What is the risk of having overlapping descriptions in descriptions.json?",
                    "a": "If two different SQL queries have highly similar or identical descriptions, their embedding vectors will be extremely close. This will cause the matcher to jump between them unpredictably with minor phrasing changes, leading to inconsistent user experiences."
                },
                {
                    "q": "Why does the TF-IDF search mode adjust the threshold using max(threshold - 0.2, 0.15)?",
                    "a": "TF-IDF similarity values are typically lower than dense embedding similarity values because TF-IDF requires exact word overlaps. Adjusting the threshold downwards ensures that valid keyword matches are not filtered out by the strict threshold."
                },
                {
                    "q": "How does the numpy dot product operation work in calculating similarity?",
                    "a": "It calculates the sum of the products of the corresponding elements in the two vectors: `sum(A_i * B_i)`. Because the vectors represent coordinates in a high-dimensional space, the dot product represents the overlap of the query features with the description features."
                },
                {
                    "q": "Explain how scikit-learn fits into the project requirements. Is it strictly necessary?",
                    "a": "Scikit-learn is listed in `requirements.txt` as a standard dependency, but the custom `PurePythonTFIDF` class implements its own TF-IDF vectorization and cosine similarity calculations. Therefore, the core matching engine is decoupled from scikit-learn's native libraries, reducing compile dependencies."
                },
                {
                    "q": "How would you implement embedding generation if you had no access to external networks or local deep learning frameworks?",
                    "a": "You would rely entirely on the custom `PurePythonTFIDF` fallback mode. Since it uses only Python and NumPy, it requires no external network calls and no deep learning frameworks, while still providing acceptable keyword-based similarity matching."
                }
            ]
        },
        {
            "title": "Category 3: Database Schema, SQLite & SQL Query Analysis",
            "questions": [
                {
                    "q": "What tables exist in the Chinook database, and what are their primary keys?",
                    "a": "The Chinook database contains several relational tables:\n- `Artist`: `ArtistId` (Primary Key)\n- `Album`: `AlbumId` (Primary Key)\n- `Track`: `TrackId` (Primary Key)\n- `Genre`: `GenreId` (Primary Key)\n- `MediaType`: `MediaTypeId` (Primary Key)\n- `Employee`: `EmployeeId` (Primary Key)\n- `Customer`: `CustomerId` (Primary Key)\n- `Invoice`: `InvoiceId` (Primary Key)\n- `InvoiceLine`: `InvoiceLineId` (Primary Key)"
                },
                {
                    "q": "Explain the SQL query behind 'Top Artists' (query_1.sql).",
                    "a": "The query finds the top 5 artists by counting their albums:\n```sql\nSELECT Artist.ArtistId, Artist.Name AS ArtistName, COUNT(Album.AlbumId) AS AlbumCount\nFROM Artist\nJOIN Album ON Artist.ArtistId = Album.ArtistId\nGROUP BY Artist.ArtistId, Artist.Name\nORDER BY AlbumCount DESC, ArtistName ASC\nLIMIT 5;\n```\nIt joins `Artist` and `Album`, groups by the artist, counts the albums, and sorts descending, breaking ties alphabetically."
                },
                {
                    "q": "Explain the SQL query behind 'Top Customers' (query_2.sql).",
                    "a": "It retrieves the top 5 spending customers:\n```sql\nSELECT Customer.CustomerId, Customer.FirstName, Customer.LastName, Customer.City, Customer.Country, ROUND(SUM(Invoice.Total), 2) AS TotalSpent\nFROM Customer\nJOIN Invoice ON Customer.CustomerId = Invoice.CustomerId\nGROUP BY Customer.CustomerId, Customer.FirstName, Customer.LastName\nORDER BY TotalSpent DESC\nLIMIT 5;\n```\nIt joins `Customer` with `Invoice`, sums the `Total` billing fields, rounds to 2 decimal places, and orders by expenditure."
                },
                {
                    "q": "Explain the SQL query behind 'Popular Genres' (query_3.sql).",
                    "a": "It identifies the top 5 selling music genres:\n```sql\nSELECT Genre.Name AS GenreName, COUNT(InvoiceLine.InvoiceLineId) AS TracksSold, SUM(InvoiceLine.Quantity) AS TotalQuantity\nFROM Genre\nJOIN Track ON Genre.GenreId = Track.GenreId\nJOIN InvoiceLine ON Track.TrackId = InvoiceLine.TrackId\nGROUP BY Genre.GenreId, Genre.Name\nORDER BY TracksSold DESC\nLIMIT 5;\n```\nIt links `Genre` -> `Track` -> `InvoiceLine`, aggregates sales by genre, and lists the top 5."
                },
                {
                    "q": "Explain the SQL query behind 'Top Tracks' (query_4.sql).",
                    "a": "It lists the top 5 revenue-generating tracks:\n```sql\nSELECT Track.TrackId, Track.Name AS TrackName, Album.Title AS AlbumTitle, Artist.Name AS ArtistName, ROUND(SUM(InvoiceLine.UnitPrice * InvoiceLine.Quantity), 2) AS TotalRevenue, SUM(InvoiceLine.Quantity) AS UnitsSold\nFROM Track\nJOIN Album ON Track.AlbumId = Album.AlbumId\nJOIN Artist ON Album.ArtistId = Artist.ArtistId\nJOIN InvoiceLine ON Track.TrackId = InvoiceLine.TrackId\nGROUP BY Track.TrackId, Track.Name, Album.Title, Artist.Name\nORDER BY TotalRevenue DESC\nLIMIT 5;\n```\nIt calculates total revenue by multiplying unit price by quantity sold for each track."
                },
                {
                    "q": "Explain the SQL query behind 'Sales by Country' (query_5.sql).",
                    "a": "It aggregates sales statistics by billing country:\n```sql\nSELECT BillingCountry, COUNT(InvoiceId) AS InvoiceCount, ROUND(SUM(Total), 2) AS TotalSales\nFROM Invoice\nGROUP BY BillingCountry\nORDER BY TotalSales DESC;\n```\nIt groupings invoices by `BillingCountry`, counts the total invoices, and sums the invoice totals."
                },
                {
                    "q": "Explain the SQL query behind 'Reporting Hierarchy' (query_6.sql).",
                    "a": "It retrieves the employee reporting structure:\n```sql\nSELECT E.EmployeeId AS EmployeeId, E.FirstName || ' ' || E.LastName AS EmployeeName, E.Title AS EmployeeTitle, M.FirstName || ' ' || M.LastName AS ManagerName, M.Title AS ManagerTitle\nFROM Employee E\nJOIN Employee M ON E.ReportsTo = M.EmployeeId\nORDER BY ManagerName, EmployeeName;\n```\nIt performs a self-join on the `Employee` table, matching `ReportsTo` in the subordinate alias `E` to `EmployeeId` in the manager alias `M`."
                },
                {
                    "q": "Explain the SQL query behind 'Rock Albums' (query_7.sql).",
                    "a": "It finds the top 10 albums containing the most tracks classified as Rock:\n```sql\nSELECT Album.Title AS AlbumTitle, Artist.Name AS ArtistName, COUNT(Track.TrackId) AS RockTrackCount\nFROM Album\nJOIN Artist ON Album.ArtistId = Artist.ArtistId\nJOIN Track ON Album.AlbumId = Track.AlbumId\nJOIN Genre ON Track.GenreId = Genre.GenreId\nWHERE Genre.Name = 'Rock'\nGROUP BY Album.AlbumId, Album.Title, Artist.Name\nORDER BY RockTrackCount DESC, AlbumTitle ASC\nLIMIT 10;\n```\nIt filters tracks by `Genre.Name = 'Rock'`, groups by album, and orders descending by rock track count."
                },
                {
                    "q": "Explain the SQL query behind 'Annual Revenue' (query_8.sql).",
                    "a": "It groups invoice revenue by calendar year:\n```sql\nSELECT strftime('%Y', InvoiceDate) AS SalesYear, COUNT(InvoiceId) AS InvoiceCount, ROUND(SUM(Total), 2) AS AnnualSales\nFROM Invoice\nGROUP BY SalesYear\nORDER BY SalesYear DESC;\n```\nIt extracts the year from the invoice date string and groups by it to calculate annual statistics."
                },
                {
                    "q": "Explain the SQL query behind 'Sales Support Performance' (query_9.sql).",
                    "a": "It tracks sales support representative revenue generation:\n```sql\nSELECT Employee.EmployeeId, Employee.FirstName || ' ' || Employee.LastName AS RepresentativeName, Employee.Title, ROUND(SUM(Invoice.Total), 2) AS TotalSalesSupported\nFROM Employee\nJOIN Customer ON Employee.EmployeeId = Customer.SupportRepId\nJOIN Invoice ON Customer.CustomerId = Invoice.CustomerId\nGROUP BY Employee.EmployeeId, Employee.FirstName, Employee.LastName, Employee.Title\nORDER BY TotalSalesSupported DESC;\n```\nIt joins employees to customers (via `SupportRepId`) and customers to invoices, aggregating sales by support rep."
                },
                {
                    "q": "Explain the SQL query behind 'Long Tracks' (query_10.sql).",
                    "a": "It lists the top 10 tracks whose duration exceeds the database-wide average track duration:\n```sql\nSELECT Track.TrackId, Track.Name AS TrackName, ROUND(Track.Milliseconds / 60000.0, 2) AS DurationMinutes, Album.Title AS AlbumTitle, Genre.Name AS GenreName\nFROM Track\nJOIN Album ON Track.AlbumId = Album.AlbumId\nJOIN Genre ON Track.GenreId = Genre.GenreId\nWHERE Track.Milliseconds > (SELECT AVG(Milliseconds) FROM Track)\nORDER BY Track.Milliseconds DESC\nLIMIT 10;\n```\nIt employs a subquery in the `WHERE` clause to filter out tracks shorter than the average track duration."
                },
                {
                    "q": "Explain the SQL query behind 'Media Distribution' (query_11.sql).",
                    "a": "It calculates the percentage distribution of tracks across media formats:\n```sql\nSELECT MediaType.Name AS MediaTypeName, COUNT(Track.TrackId) AS TrackCount, ROUND(100.0 * COUNT(Track.TrackId) / (SELECT COUNT(*) FROM Track), 2) AS Percentage\nFROM MediaType\nJOIN Track ON MediaType.MediaTypeId = Track.MediaTypeId\nGROUP BY MediaType.MediaTypeId, MediaType.Name\nORDER BY TrackCount DESC;\n```\nIt counts tracks per media type and computes the percentage of the database total using a subquery."
                },
                {
                    "q": "What is the relation between the Customer table and the Employee table?",
                    "a": "The `Customer` table has a foreign key `SupportRepId` that references `EmployeeId` in the `Employee` table. This relationship represents which sales support representative is assigned to support a particular customer."
                },
                {
                    "q": "What is the relation between InvoiceLine and Track?",
                    "a": "The `InvoiceLine` table represents the individual items inside an invoice. It contains a foreign key `TrackId` referencing the `Track` table, mapping each invoice line item to the specific music track purchased."
                },
                {
                    "q": "How does sqlite3 execute queries in Python? Describe the API.",
                    "a": "In standard Python, `sqlite3.connect(DB_PATH)` opens a connection to the database file. A cursor is created using `conn.cursor()`, and `cursor.execute(query)` executes the statement. In our chatbot, `pandas.read_sql_query(query, conn)` is used to execute queries and directly return results as a DataFrame, automatically closing cursors behind the scenes."
                },
                {
                    "q": "Why is the table Artist separated from Album?",
                    "a": "To maintain database normalization (Second Normal Form - 2NF). An artist can release multiple albums, but each album has one artist. Separating them avoids repeating the artist's name for every album, preventing data anomalies."
                },
                {
                    "q": "What type of join is JOIN in these SQL queries? What is its behavior?",
                    "a": "A standard `JOIN` in SQLite is an `INNER JOIN`. It returns only the rows where there is a matching value in both tables. If a row in the first table has no corresponding match in the second table, it is excluded from the results."
                },
                {
                    "q": "Why is the track duration stored in Milliseconds in the database instead of a formatted string (e.g., '3:45')?",
                    "a": "Storing durations in milliseconds as an integer makes mathematical operations (such as calculating averages, sums, and performing comparisons) simple and performant. Formatting can be easily handled at query or presentation layers."
                },
                {
                    "q": "Explain the difference between WHERE and HAVING clauses in SQL.",
                    "a": "- `WHERE` is used to filter raw rows *before* any groupings or aggregations are performed (e.g., filtering rock genre tracks before counting).\n- `HAVING` is used to filter aggregated groups *after* the `GROUP BY` clause has run."
                },
                {
                    "q": "In query_6.sql, what does the || operator do?",
                    "a": "The `||` operator is the string concatenation operator in SQLite. It concatenates the employee's `FirstName`, a space `' '`, and `LastName` into a single, unified `EmployeeName` field."
                },
                {
                    "q": "What is the purpose of the GROUP BY clause?",
                    "a": "The `GROUP BY` clause groups rows that have the same values in specified columns into summary rows (e.g., grouping tracks by album ID to count how many tracks are in each album)."
                },
                {
                    "q": "How does SQLite handle the LIMIT clause, and why is it used in queries like query_1.sql and query_2.sql?",
                    "a": "The `LIMIT` clause restricts the number of rows returned by the query. In `query_1` and `query_2`, `LIMIT 5` is used to retrieve only the top 5 records, which keeps the output size small and focused on the highest-ranking items."
                },
                {
                    "q": "What is the data type of the InvoiceDate column in Chinook, and how is it formatted?",
                    "a": "In the Chinook database, `InvoiceDate` is stored as a DATETIME/TEXT string in ISO 8601 format: `'YYYY-MM-DD HH:MM:SS'`. This standard string format allows SQLite's date and time functions, like `strftime`, to parse and manipulate dates easily."
                },
                {
                    "q": "What does SELECT COUNT(*) FROM Track do inside the percentage calculation of query_11.sql?",
                    "a": "It performs a scalar subquery that counts every single track in the database. Because it is nested in the select statement, its result (a single integer representing total tracks) is evaluated first and used as the denominator for calculating the percentage of each media type."
                },
                {
                    "q": "How does SQLite's ROUND function behave when rounding to 2 decimal places?",
                    "a": "The `ROUND(value, 2)` function rounds the floating-point value to the nearest number with two decimal digits. If the value has fewer than two decimals, it returns it as is (or pads with zeros depending on how the display layer formats floats)."
                }
            ]
        },
        {
            "title": "Category 4: Streamlit UI Framework & Front-end Integration",
            "questions": [
                {
                    "q": "What is Streamlit and how does it render web interfaces?",
                    "a": "Streamlit is an open-source Python framework used to build interactive data applications quickly. Unlike traditional web frameworks, Streamlit runs the entire Python script from top to bottom whenever a user interacts with a widget (like moving a slider or submitting text), dynamically updating the UI."
                },
                {
                    "q": "Explain the purpose of st.set_page_config at the beginning of chatbot_app.py.",
                    "a": "It configures global page settings: `page_title` sets the browser tab title, `page_icon` sets the tab favicon, `layout='wide'` expands the UI to take up the full browser width, and `initial_sidebar_state='expanded'` ensures the sidebar is open on load."
                },
                {
                    "q": "How does chatbot_app.py apply custom colors and font styles?",
                    "a": "It injects custom CSS styles into the page head using `st.markdown('<style>...</style>', unsafe_allow_html=True)`. This custom CSS changes background colors, titles, code box borders, and tags to create a premium visual aesthetic."
                },
                {
                    "q": "Explain the role of st.session_state in maintaining application state.",
                    "a": "Since Streamlit runs the script from scratch on every interaction, normal variables are reset. `st.session_state` is a dictionary-like object that persists data across runs. The chatbot uses it to store the chat history (`st.session_state.messages`) and the instantiated semantic search engine (`st.session_state.matcher`), preventing re-initialization."
                },
                {
                    "q": "How is the chat input widget created and how does it capture user input?",
                    "a": "It is created using `user_question := st.chat_input('...')`. This utilizes Python's assignment operator (walrus operator) to render the chat box, wait for user input, assign the string to `user_question`, and execute the nested code block when the user presses Enter."
                },
                {
                    "q": "What is the purpose of st.chat_message, and how is it used?",
                    "a": "The `st.chat_message(role)` context manager is used to display messages in a conversational layout. In the app, it loops over `st.session_state.messages` and prints user and assistant messages with appropriate icons and alignment based on whether their role is `'user'` or `'assistant'`."
                },
                {
                    "q": "Why is st.sidebar.text_input used with type='password' for the Gemini API key?",
                    "a": "Setting `type='password'` hides the API key characters as dots while typing, protecting sensitive credentials from shoulder-surfing and keeping the key secure."
                },
                {
                    "q": "How is the 'Clear Chat History' button implemented?",
                    "a": "It is created in the sidebar using `st.sidebar.button('🗑️ Clear Chat History')`. When clicked, it resets `st.session_state.messages` to an empty list `[]` and calls `st.rerun()` to reload the app with a clean UI."
                },
                {
                    "q": "What is st.expander and how is it used in the assistant response?",
                    "a": "The `st.expander` is a collapsible container. The application uses it to hide the matched SQL query details and raw Pandas DataFrame under a clean title ('🔍 Matched SQL Query & Raw Results'). Users can expand it to inspect the technical details without cluttering the main conversation."
                },
                {
                    "q": "How does the app display the SQL query in a formatted code block in Streamlit?",
                    "a": "It uses `st.code(sql_query, language='sql')`. Streamlit automatically applies syntax highlighting, rendering keywords, tables, and clauses in distinct colors."
                },
                {
                    "q": "How is the search engine mode shown in the sidebar?",
                    "a": "The sidebar reads the active mode (`st.session_state.matcher.mode`), maps it to a user-friendly label (e.g. 'SentenceTransformers (Local)'), and displays it inside an information alert block using `st.sidebar.info()`."
                },
                {
                    "q": "What is the purpose of st.spinner and where is it used?",
                    "a": "The `st.spinner('...')` context manager displays a loading animation while running heavy backend calculations. In our app, it is wrapped around the initialization and fitting of vetted queries (`matcher.fit_vetted_queries`) to let users know the search engine is booting up."
                },
                {
                    "q": "How does the similarity threshold slider widget communicate changes to the search method?",
                    "a": "The widget `st.sidebar.slider` captures the threshold value (between 0.0 and 1.0) and assigns it to `similarity_threshold`. When a user submits a question, this value is passed directly to the `matcher.search(..., similarity_threshold)` function to filter out weak matches."
                },
                {
                    "q": "What is st.dataframe and how does it render SQL results?",
                    "a": "The `st.dataframe(df)` widget renders a Pandas DataFrame as an interactive, scrollable table in the UI, allowing users to search, sort, and inspect data points."
                },
                {
                    "q": "What happens if Streamlit is run without a browser? How do users access the UI?",
                    "a": "Streamlit starts a local web server (typically on port 8501). It outputs a local URL (`http://localhost:8501`) and network URL in the terminal, allowing anyone on the network to access the interface through a standard web browser."
                }
            ]
        },
        {
            "title": "Category 5: Google Gemini LLM Integration & Prompt Engineering",
            "questions": [
                {
                    "q": "What is the role of the Google Gemini API in this application?",
                    "a": "The Gemini API acts as the natural-language generation and business intelligence summary engine. It takes the structured, raw tabular data returned by the SQLite database and translates it into a concise, human-readable summary, answering the user's question in plain English."
                },
                {
                    "q": "Explain the concept of 'Grounding' and how it is enforced in the Gemini prompt.",
                    "a": "Grounding is the practice of restricting an LLM's response to a specific source of truth. It is enforced in the prompt by giving Gemini the exact SQL query and database results table, and commanding it: 'Provide a response based ONLY on the query results. Do NOT hallucinate any numbers, names, dates, or facts.' This prevents the LLM from inventing data."
                },
                {
                    "q": "Why is the SQL results DataFrame converted to a Markdown table before being sent to Gemini?",
                    "a": "LLMs are trained extensively on text formats. A Markdown table represents tabular data clearly using pipes (`|`) and hyphens (`-`). This structured text format helps the LLM read columns, rows, and relationships accurately, compared to raw JSON or CSV."
                },
                {
                    "q": "How does the application load the list of available Gemini models dynamically?",
                    "a": "It configures the API key and calls `genai.list_models()`. It filters the returned models, checking if `'generateContent'` is in their `supported_generation_methods`. If found, it strips the prefix `'models/'` and lists them in a sidebar dropdown."
                },
                {
                    "q": "Why does the application sort and prioritize model options in model_priority?",
                    "a": "To ensure the best user experience. It ranks `'gemini-flash-latest'` and `'gemini-1.5-flash'` first because they are fast and cost-effective, followed by the heavier `'gemini-1.5-pro'` model, ensuring a sensible default option."
                },
                {
                    "q": "What is the fallback behavior if the Gemini API call fails (e.g., due to an expired API key or rate limit)?",
                    "a": "If the Gemini call fails, the exception is caught in a try-except block. The app sets `final_answer` to a descriptive error message and appends the raw results, ensuring the user still gets their answer even if the natural language generation fails."
                },
                {
                    "q": "Describe the security implications of passing the database results directly to the LLM.",
                    "a": "Passing database results to a public LLM API can expose sensitive business data. In our app (Chinook sample database), this is fine. For corporate databases containing personally identifiable information (PII) or financial data, enterprise agreements with data privacy guarantees (e.g. data not used for training) are required."
                },
                {
                    "q": "How does the system ensure Gemini returns a concise response?",
                    "a": "By writing explicit constraints in the system prompt rules:\n- 'Be concise and professional.'\n- 'Write 2-3 clear sentences.'\nThis keeps the chatbot's answers short and focused, avoiding verbose essays."
                },
                {
                    "q": "What is the purpose of using df.to_string(index=False) as a fallback when converting DataFrames?",
                    "a": "`df.to_markdown()` requires the third-party `tabulate` library. If it is missing, `to_markdown()` will raise an exception. The try-except block falls back to `to_string()`, which formats the data as space-separated text, ensuring the LLM still gets structured input."
                },
                {
                    "q": "Why does the application block Gemini inference when the user has not entered an API key?",
                    "a": "Making an API call without a configured key throws an authentication exception. The app checks if `api_key` is empty. If it is, it skips the Gemini API call entirely and outputs: 'Gemini API Key is not set. Here is the raw data...', saving latency and avoiding error screens."
                },
                {
                    "q": "What does genai.GenerativeModel(selected_model) do?",
                    "a": "It instantiates a model handler object for the chosen Gemini model (e.g. `'gemini-1.5-flash'`). This handler object wraps the HTTP requests to Google's generative AI service, managing payload construction and response parsing."
                },
                {
                    "q": "How does the chatbot prevent conversational drift (e.g. users asking Gemini to write code or explain unrelated concepts)?",
                    "a": "The chatbot's system prompt dictates: 'You are a helpful and professional business intelligence chatbot for the Chinook digital music store... answer based ONLY on the query results.' Since the user's text is framed inside this strict system instruction, the LLM will decline to answer unrelated questions."
                },
                {
                    "q": "Explain the difference between temperature parameter and grounding rules.",
                    "a": "Temperature controls the creativity of the model (higher temperature = more random/creative). Grounding rules are instructions in the prompt. While a low temperature helps, grounding instructions are the primary tool to force the model to stick strictly to the database table."
                },
                {
                    "q": "How would you handle large database tables in Gemini prompts without blowing up the token count?",
                    "a": "You should modify the SQL query to return only aggregated statistics, summaries, or top results (e.g. using `LIMIT` or `GROUP BY`), ensuring only relevant subsets are passed to the model."
                },
                {
                    "q": "Explain how the google-generativeai SDK is configured with the API key.",
                    "a": "It uses `genai.configure(api_key=api_key)`. This function configures the global client parameters of the SDK, making sure that subsequent calls (like `list_models` or `generate_content`) include the API key in the request header."
                }
            ]
        },
        {
            "title": "Category 6: DevOps, Environment Configuration & Software Engineering",
            "questions": [
                {
                    "q": "Why is python-dotenv loaded and how does load_dotenv() work?",
                    "a": "`python-dotenv` loads environment variables from a `.env` file into the application's environment. `load_dotenv()` looks for a `.env` file in the current working directory, parses its key-value pairs, and adds them to `os.environ` if they are not already set."
                },
                {
                    "q": "Explain the importance of keeping GEMINI_API_KEY out of source control (Git).",
                    "a": "API keys are sensitive credentials. If committed to a public Git repository, unauthorized users can steal them, leading to financial costs or misuse. The project uses `.gitignore` to prevent the `.env` file from being pushed to GitHub."
                },
                {
                    "q": "How does the database setup code download the Chinook SQLite database?",
                    "a": "The function `download_db` in `db_setup.py` checks if the target database directory exists, creates it if missing, and uses the `requests` library to stream the database file chunk-by-chunk from a GitHub URL, writing it to `db/Chinook_Sqlite.sqlite`."
                },
                {
                    "q": "Why does download_db stream the database in chunks instead of loading it all in memory?",
                    "a": "Streaming the file using `response.iter_content(chunk_size=8192)` and writing it in chunks keeps the memory footprint very low. This prevents the application from consuming excessive RAM when downloading larger database files."
                },
                {
                    "q": "Explain how python's sys.path is manipulated in verify_setup.py.",
                    "a": "The script uses `sys.path.append(os.path.dirname(os.path.abspath(__file__)))` to add the project directory to Python's import search path, allowing the script to import modules like `db_setup` and `semantic_matcher` without path configuration issues."
                },
                {
                    "q": "What is the purpose of __pycache__ and should it be committed to Git?",
                    "a": "`__pycache__` contains compiled Python bytecode files (`.pyc`). These are generated automatically by Python to speed up imports and should not be committed to Git, as they are platform-dependent and automatically generated."
                },
                {
                    "q": "How does python's pickle module deserialize objects, and what is the risk of using it?",
                    "a": "The `pickle` module converts Python objects to byte streams and back. The risk is that `pickle.load()` can execute arbitrary code embedded in a malicious byte stream. The application should only load pickled files (`embeddings.pkl`) that it generated itself."
                },
                {
                    "q": "Describe how to set up a virtual environment for this project.",
                    "a": "To set up a virtual environment:\n1. Run `python -m venv venv` in the terminal to create a virtual environment.\n2. Activate it using `venv\\Scripts\\activate` on Windows or `source venv/bin/activate` on macOS/Linux.\n3. Run `pip install -r requirements.txt` to install the dependencies in an isolated space."
                },
                {
                    "q": "What is the default port for Streamlit applications, and how can you change it?",
                    "a": "The default port is `8501`. You can change it by running: \n`streamlit run chatbot_app.py --server.port 8080`\nor by configuring the port in Streamlit's config file (`.streamlit/config.toml`)."
                },
                {
                    "q": "How does the try-except import pattern in semantic_matcher.py handle missing libraries?",
                    "a": "It attempts to import `sentence_transformers`. If the library is missing, it catches the `ImportError`, prints a warning, and switches the matcher to a fallback mode (Gemini or TF-IDF), preventing the application from crashing."
                },
                {
                    "q": "How would you implement automated unit testing for the SQL queries?",
                    "a": "You can write a Python test script using `pytest` that: \n1. Connects to the SQLite database.\n2. Reads each `.sql` file.\n3. Executes the query and checks that it runs without errors and returns expected columns, verifying the query's integrity."
                },
                {
                    "q": "Explain how you would deploy this application to a cloud platform like Streamlit Community Cloud or Heroku.",
                    "a": "To deploy:\n1. Push the project to GitHub (excluding the `.env` file and the database folder).\n2. Connect the repository to Streamlit Community Cloud.\n3. Add the `GEMINI_API_KEY` as a secret in the cloud platform's dashboard.\n4. The platform will automatically run `pip install -r requirements.txt` and launch `chatbot_app.py`."
                }
            ]
        }
    ]

    # Writing Content
    print("Writing content to Word document...")
    
    # Title formatting
    title = doc.paragraphs[0] # Already added, let's just make sure
    
    # Document Intro
    intro_h = doc.add_paragraph()
    irun = intro_h.add_run("Overview of the Study Guide")
    irun.font.size = Pt(14)
    irun.font.bold = True
    irun.font.color.rgb = BLUE
    intro_h.paragraph_format.space_before = Pt(12)
    intro_h.paragraph_format.space_after = Pt(6)
    
    intro_p = doc.add_paragraph(
        "This study guide has been prepared to help you succeed in your upcoming technical interview. "
        "It contains 102 highly detailed questions and answers covering all layers of the Natural Language to SQL Insight Chatbot application. "
        "Each section focuses on a specific aspect of the project, including the system architecture, the hybrid semantic matching engine, "
        "the SQLite database schema, the SQL queries, the Streamlit front-end UI, and the integration of Google Gemini API. "
        "Reviewing these questions will help you explain the technical decisions, code implementations, and design patterns used in the project."
    )
    
    question_counter = 1
    
    for cat in categories:
        # Add Category Heading
        h = doc.add_paragraph()
        hr = h.add_run(cat["title"])
        hr.font.size = Pt(14)
        hr.font.bold = True
        hr.font.color.rgb = NAVY
        h.paragraph_format.space_before = Pt(18)
        h.paragraph_format.space_after = Pt(12)
        
        # Add Questions
        for q_item in cat["questions"]:
            # Add Question
            qp = doc.add_paragraph()
            qp.paragraph_format.space_before = Pt(8)
            qp.paragraph_format.space_after = Pt(4)
            q_num_run = qp.add_run(f"Q{question_counter}: ")
            q_num_run.font.bold = True
            q_num_run.font.color.rgb = MUTED_RED
            
            q_text_run = qp.add_run(q_item["q"])
            q_text_run.font.bold = True
            q_text_run.font.color.rgb = CHARCOAL
            
            # Add Answer
            ap = doc.add_paragraph()
            ap.paragraph_format.left_indent = Inches(0.25)
            ap.paragraph_format.space_after = Pt(12)
            
            a_label_run = ap.add_run("Answer: ")
            a_label_run.font.bold = True
            a_label_run.font.color.rgb = BLUE
            
            # We parse text for code block or formatted parts
            ans_text = q_item["a"]
            if "```sql" in ans_text:
                parts = ans_text.split("```sql")
                # Add first part
                ap.add_run(parts[0])
                
                # Add SQL part as table or block
                sql_block = parts[1].split("```")[0].strip()
                remaining_text = parts[1].split("```")[1]
                
                # Add a block table for SQL code
                tbl = doc.add_table(rows=1, cols=1)
                tbl.autofit = False
                tbl.columns[0].width = Inches(6.0)
                cell = tbl.cell(0, 0)
                set_cell_background(cell, "F1F5F9")
                set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
                
                cp = cell.paragraphs[0]
                cp.paragraph_format.space_after = Pt(0)
                crun = cp.add_run(sql_block)
                crun.font.name = 'Consolas'
                crun.font.size = Pt(9.5)
                crun.font.color.rgb = RGBColor(30, 41, 59)
                
                # Add remaining text in a new paragraph
                ap = doc.add_paragraph()
                ap.paragraph_format.left_indent = Inches(0.25)
                ap.paragraph_format.space_after = Pt(12)
                ap.add_run(remaining_text.strip())
            else:
                ap.add_run(ans_text)
                
            question_counter += 1

    # Save document
    save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Evalueserve_Interview_Preparation_Guide.docx")
    doc.save(save_path)
    print(f"Document saved successfully to {save_path}!")

    # Write Markdown version to artifacts directory
    md_save_path = r"C:\Users\Himanshu Sardana\.gemini\antigravity-ide\brain\67e84679-c2f0-42aa-9eea-cff8f84e23f7\interview_preparation_guide.md"
    try:
        os.makedirs(os.path.dirname(md_save_path), exist_ok=True)
        with open(md_save_path, "w", encoding="utf-8") as md_f:
            md_f.write("# Evalueserve Project - Interview Preparation Guide\n\n")
            md_f.write("This guide contains **102 comprehensive interview questions and answers** based on the chatbot codebase, covering architecture, embeddings, sqlite database, Streamlit UI, Gemini LLM, and DevOps.\n\n")
            md_f.write("## Table of Contents\n")
            for cat in categories:
                md_f.write(f"- [{cat['title']}](#{cat['title'].lower().replace(' ', '-').replace(':', '').replace(',', '').replace('&', '').replace('(', '').replace(')', '')})\n")
            md_f.write("\n---\n\n")
            
            q_num = 1
            for cat in categories:
                md_f.write(f"## {cat['title']}\n\n")
                for q_item in cat["questions"]:
                    md_f.write(f"### Q{q_num}: {q_item['q']}\n\n")
                    # Format standard markdown table block for queries
                    a_text = q_item["a"]
                    md_f.write(f"**Answer:**  \n{a_text}\n\n")
                    md_f.write("---\n\n")
                    q_num += 1
        print(f"Markdown version saved successfully to {md_save_path}!")
    except Exception as e:
        print(f"Could not save markdown version: {e}")

if __name__ == "__main__":
    build_document()
