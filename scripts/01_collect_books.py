"""Collect book metadata from Open Library and save to CSV.

Uses parallel requests (ThreadPoolExecutor) for faster fetching.
Usage: python scripts/01_collect_books.py
"""

import requests
import pandas as pd
from tqdm import tqdm
from time import sleep
from typing import List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed


def _authors(work: dict) -> str:
  """Return comma-separated authors for a work."""
  return ", ".join(a.get("name", "") for a in work.get("authors", []))


def _fetch_page(url: str, timeout: int = 10) -> Dict:
  """Fetch a single page and return works or error."""
  try:
    res = requests.get(url, timeout=timeout)
    res.raise_for_status()
    return {"works": res.json().get("works", []), "error": None}
  except requests.RequestException as e:
    return {"works": [], "error": str(e)}


def collect_books(subjects: List[str], pages: int = 39, timeout: int = 10, 
                  out_path: str = "data/books_raw.csv", workers: int = 8) -> pd.DataFrame:
  """Fetch subjects/pages in parallel and write deduplicated CSV.

  Parameters:
  - workers: number of concurrent threads (default 8)
  
  Returns the collected DataFrame.
  """

  books = []
  urls = []

  # Build task queue: all URLs for all subjects/pages
  for subject in subjects:
    for page in range(1, pages + 1):
      offset = (page - 1) * 50
      urls.append(f"https://openlibrary.org/subjects/{subject}.json?limit=50&offset={offset}")

  # Fetch in parallel with progress bar
  try:
    with ThreadPoolExecutor(max_workers=workers) as ex:
      futures = {ex.submit(_fetch_page, url, timeout): url for url in urls}
      
      for fut in tqdm(as_completed(futures), total=len(urls), desc="Fetching"):
        url = futures[fut]
        result = fut.result()
        
        if result["error"]:
          print(f"Failed: {url} -- {result['error']}")
          sleep(0.1)
          continue

        for w in result["works"]:
          books.append({
            "book_id": w.get("key"),
            "title": w.get("title"),
            "authors": _authors(w),
            "year": w.get("first_publish_year"),
            "subjects": ", ".join(w.get("subject", [])[:5]),
          })
  except KeyboardInterrupt:
    print("Interrupted. Saving progress...")

  df = pd.DataFrame(books).drop_duplicates("book_id")
  df.to_csv(out_path, index=False)
  print("Collected:", len(df))
  return df


if __name__ == "__main__":
  subjects = [
    "fantasy",
    "science_fiction",
    "romance",
    "mystery",
    "thriller",
    "historical_fiction",
    "horror",
    "young_adult",
    "philosophy",
    "psychology",
  ]

  collect_books(subjects)