import os
import requests

DB_URL = "https://github.com/lerocha/chinook-database/raw/master/ChinookDatabase/DataSources/Chinook_Sqlite.sqlite"
DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db")
DB_PATH = os.path.join(DB_DIR, "Chinook_Sqlite.sqlite")

def download_db():
    if not os.path.exists(DB_DIR):
        os.makedirs(DB_DIR)
        print(f"Created directory: {DB_DIR}")

    if os.path.exists(DB_PATH):
        print(f"Chinook database already exists at {DB_PATH}")
        return DB_PATH

    print(f"Downloading Chinook database from {DB_URL}...")
    try:
        response = requests.get(DB_URL, stream=True)
        response.raise_for_status()
        with open(DB_PATH, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        print(f"Database downloaded successfully to {DB_PATH}")
        return DB_PATH
    except Exception as e:
        print(f"Error downloading database: {e}")
        # Try a fallback download or raise
        raise

if __name__ == "__main__":
    download_db()
