# Timescale Gemini FAQ RAG

A small retrieval-augmented generation (RAG) example for an e-commerce FAQ dataset.
The project uses Gemini to create embeddings and synthesize answers, while
TimescaleDB with `pgvector` and `timescale-vector` stores and searches the FAQ
vectors.

## What It Demonstrates

- Converting FAQ questions and answers into vector embeddings
- Storing embeddings and metadata in TimescaleDB
- Similarity search with a natural-language question
- Answer generation from retrieved context only
- Metadata, predicate, and time-based search filters
- A StreamingDiskANN index for vector search

## Architecture

1. `data/faq_dataset.csv` contains the source FAQ records.
2. `app/insert_vectors.py` embeds each record and upserts it into TimescaleDB.
3. `app/similarity_search.py` retrieves relevant records and sends them to Gemini.
4. `app/services/synthesizer.py` generates a structured answer from the retrieved context.

## Requirements

- Python 3.10 or newer
- Docker Desktop
- A Google Gemini API key

## Setup

From the repository root, create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Start the local TimescaleDB instance:

```powershell
docker compose -f docker/docker-compose.yml up -d
```

Create the local environment file:

```powershell
Copy-Item app/example.env app/.env
```

Open `app/.env` and set `GEMINI_API_KEY` to your API key. The default database
URL matches the Docker Compose configuration:

```dotenv
GEMINI_API_KEY=your-gemini-api-key
TIMESCALE_SERVICE_URL=postgres://postgres:password@localhost:5432/postgres
```

Never commit `app/.env` or expose your API key. It is excluded by `.gitignore`.

## Index the FAQ Dataset

Run this from the `app` directory because the scripts use relative imports and
paths:

```powershell
Set-Location app
python insert_vectors.py
```

This creates the embeddings table, creates the vector index, and inserts the
records from `data/faq_dataset.csv`.

## Run the Search Example

After indexing the dataset:

```powershell
python similarity_search.py
```

The example runs a relevant shipping question, an unrelated question, and
examples using metadata, predicate, and time-range filters.

## Project Layout

```text
.
├── app/
│   ├── config/settings.py       # Environment and application settings
│   ├── database/vector_store.py # Embedding, storage, and search operations
│   ├── services/llm_factory.py  # Gemini completion client
│   ├── services/synthesizer.py  # Context-grounded answer generation
│   ├── insert_vectors.py        # Index the CSV dataset
│   ├── similarity_search.py     # Run search and synthesis examples
│   └── example.env              # Environment variable template
├── data/faq_dataset.csv         # Example e-commerce FAQ data
├── docker/docker-compose.yml    # Local TimescaleDB service
└── requirements.txt             # Python dependencies
```

## Useful Commands

Stop the database container while keeping its data:

```powershell
docker compose -f docker/docker-compose.yml stop
```

Start it again:

```powershell
docker compose -f docker/docker-compose.yml start
```

Remove the container and its stored database volume:

```powershell
docker compose -f docker/docker-compose.yml down -v
```

Use the last command only when you want to rebuild the database from scratch.

## Configuration

The application currently uses these defaults:

- Embedding model: `gemini-embedding-001`
- Embedding dimensions: `1536`
- Vector table: `embeddings`
- Default text model: `gemini-3.6-flash`
- Vector time partitions: seven days

These settings are defined in `app/config/settings.py`.
