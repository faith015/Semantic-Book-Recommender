# Semantic Book Recommender System (Beginner Project)

A beginner-friendly semantic book recommender built in **Python + Jupyter + VS Code** using:
- `sentence-transformers` for semantic embeddings
- `FAISS` for fast similarity search
- `Gradio` for a simple interactive UI

This project recommends books based on:
1. A free-text preference query (for example: "dark fantasy with political intrigue")
2. A seed book title (find similar books)

---

## Project Goal
Build a content-based semantic recommender that understands book meaning (title + author + category + description), not just keyword overlap.

---

## Dataset
Source dataset (KaggleHub local cache):

`/Users/aasthagupta/.cache/kagglehub/datasets/mihikaajayjadhav/books-dataset-15k-books-across-100-categories/versions/1/books.csv`

The notebook performs:
- column selection
- missing value handling
- text cleaning
- de-duplication by `title + authors`
- semantic text construction (`combined_text`)

Current project data file:

`/Users/aasthagupta/Documents/Programming/PythonProjects/book-recommender/data/books.csv`

---

## Repository Structure
- `notebooks/book-recommender-system.ipynb` -> main notebook workflow
- `notebooks/books_faiss.index` -> saved FAISS vector index
- `notebooks/books_meta.pkl` -> cleaned metadata dataframe
- `data/books.csv` -> project dataset copy
- `README.md` -> project documentation

---

## Tech Stack
- Python
- Pandas
- NumPy
- Sentence Transformers (`all-MiniLM-L6-v2`)
- FAISS (CPU)
- Gradio

No paid API is required.

---

## How It Works

### 1) Data Preparation
The notebook loads CSV and keeps core fields:
- `book_id`, `title`, `authors`, `description`, `categories`, `average_rating`, `ratings_count`, `language`, `published_date`

Then it:
- fills missing values
- keeps English rows
- removes empty titles
- removes duplicates (`title + authors`)

### 2) Semantic Text Creation
Each book is transformed into one text block:
- `Title + Authors + Categories + Description`

This text is used as input to the embedding model.

### 3) Embedding Generation
Model used:
- `sentence-transformers/all-MiniLM-L6-v2`

Output:
- one dense vector per book

### 4) Vector Indexing
Vectors are added to a FAISS index (`IndexFlatIP`) for fast nearest-neighbor search.

### 5) Recommendation
Two user flows:
1. **By Preference**: embed user query -> nearest books
2. **By Title**: find seed book -> embed seed text -> nearest books (excluding same title)

### 6) UI
Gradio app with two tabs:
- By Preference
- By Title

Results shown in table columns:
- `title`, `authors`, `categories`, `similarity`

---

## Setup Instructions

### 1) Create environment
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

Or with absolute path:
```bash
pip install -r /Users/aasthagupta/Documents/Programming/PythonProjects/book-recommender/requirements.txt
```

### 3) Register kernel
```bash
python -m ipykernel install --user --name bookrec --display-name "Python (bookrec)"
```

### 4) Open notebook
Open in VS Code:

`notebooks/book-recommender-system.ipynb`

Select kernel:
- `Python (bookrec)`

Run cells from top to bottom.

---

## Running the Recommender
In notebook, after index creation and function definitions:
- test query recommendations
- test title recommendations
- launch Gradio UI from notebook cell (`demo.launch()`)

---

## Output Files
Generated artifacts:
- `notebooks/books_faiss.index`
- `notebooks/books_meta.pkl`

These let you skip rebuilding embeddings on every run.

---

## Current Features
- semantic retrieval using embeddings
- title-based similar-book lookup
- query-based recommendation
- duplicate removal
- interactive Gradio interface

---

## Known Limitations (Expected for Beginner Version)
1. Title search can fail for books not present in dataset.
2. Metadata quality varies across books.
3. No hybrid ranking yet (semantic + popularity blending is basic).
4. No user history/collaborative filtering.

---

## Future Improvements
1. Add popularity-aware reranking (`average_rating`, `ratings_count`)
2. Add filters (year, category, language)
3. Add fuzzy title suggestions/autocomplete
4. Add evaluation metrics (Precision@K, Recall@K)
5. Deploy as standalone Gradio app/script

---

## Resume-Friendly Project Summary
Built an end-to-end semantic recommendation system for ~15k books using transformer embeddings and FAISS vector search, with an interactive Gradio interface for query-based and title-based recommendations.

