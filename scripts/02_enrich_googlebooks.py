import requests
import pandas as pd
from tqdm import tqdm
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Resolve paths relative to the project root (one level up from scripts/)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_CSV = PROJECT_ROOT / "data" / "books_raw.csv"
OUTPUT_CSV = PROJECT_ROOT / "data" / "book_metadata.csv"

books = pd.read_csv(INPUT_CSV)

# Load existing results if available to avoid re-fetching
if OUTPUT_CSV.exists():
    existing = pd.read_csv(OUTPUT_CSV)
    fetched_ids = set(existing["book_id"])
    books_to_fetch = books[~books["book_id"].isin(fetched_ids)].copy()
    logger.info(f"Found {len(fetched_ids)} existing records. Processing {len(books_to_fetch)} new books.")
    descriptions = existing.to_dict('records')
else:
    books_to_fetch = books.copy()
    descriptions = []
    logger.info(f"Processing {len(books_to_fetch)} books from scratch.")


def fetch_book_data(row):
    """Fetch book metadata from Google Books API."""
    try:
        query = row["title"]
        url = f"https://www.googleapis.com/books/v1/volumes?q=intitle:{query}&maxResults=1"
        
        r = requests.get(url, timeout=5)
        r.raise_for_status()
        data = r.json()
        
        item = data.get("items", [])[0]["volumeInfo"]
        
        return {
            "book_id": row["book_id"],
            "description": item.get("description", ""),
            "categories": ", ".join(item.get("categories", [])),
            "page_count": item.get("pageCount", None),
            "rating_count": item.get("ratingsCount", 0),
            "avg_rating": item.get("averageRating", None)
        }
    except Exception as e:
        logger.debug(f"Error fetching {row.get('title', 'Unknown')}: {e}")
        return None


# Use ThreadPoolExecutor for parallel requests (10 workers)
if len(books_to_fetch) > 0:
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(fetch_book_data, row): idx 
                   for idx, row in books_to_fetch.iterrows()}
        
        for future in tqdm(as_completed(futures), total=len(futures), desc="Fetching book data"):
            result = future.result()
            if result:
                descriptions.append(result)

# Save results
result_df = pd.DataFrame(descriptions)
result_df.to_csv(OUTPUT_CSV, index=False)
logger.info(f"Saved {len(result_df)} book records to {OUTPUT_CSV}")
