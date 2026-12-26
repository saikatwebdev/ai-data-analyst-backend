# AI Data Analyst – Backend

FastAPI backend for the AI Data Analyst and Business Intelligence agent. Upload a
CSV or Excel file, get an automatic analysis (profile, statistics, outliers,
correlations, categories), then ask questions about it in plain English. A
Gemini agent answers by calling pandas tools on your data, and it can also look
up rules in the company's business documents (RAG over the files in `data/`).

The frontend lives in the
[ai-data-analyst-frontend](https://github.com/saikatwebdev/ai-data-analyst-frontend) repo.

## Stack

- FastAPI + Uvicorn
- pandas for the analysis
- LangChain + LangGraph agent on Google Gemini (`gemini-3.5-flash`)
- FAISS + Gemini embeddings for the business knowledge base

## Run it

You need Python 3.13+, [uv](https://docs.astral.sh/uv/) and a Google AI API key.

```bash
# 1. Install dependencies
uv sync

# 2. Add your API key
cp .env.example .env
# then edit .env and set GOOGLE_API_KEY

# 3. Start the API on http://localhost:8000
uv run uvicorn app.main:app --reload
```

Open http://localhost:8000/docs to try the endpoints in the browser.

## API

| Method | Path | What it does |
| --- | --- | --- |
| `GET` | `/` | Health check |
| `POST` | `/datasets/upload` | Upload a `.csv`, `.xlsx` or `.xls` file (form field `file`). Returns `dataset_id`, `filename` and the full `analysis`. |
| `GET` | `/datasets/{dataset_id}` | Reopen a saved dataset and get its analysis again. |
| `POST` | `/chat/` | Ask a question. Body: `{"dataset_id": "...", "message": "...", "history": [{"role": "user", "content": "..."}]}`. Returns `answer`. |

## How it works

- **Upload and analysis:** `app/api/datasets.py` reads the file with pandas and
  runs `app/analysis/eda.py`.
- **Storage:** uploads are saved in `storage/datasets/` (ignored by git), so they
  are still there after a restart.
- **Chat:** `app/graph/` is a small LangGraph flow. Greetings get a short reply;
  every other question goes to the data agent in `app/agents/`, which uses the
  tools in `app/agents/tools.py` (column stats, missing values, duplicates,
  outliers, correlations, group-by aggregation, business knowledge search).
- **Business knowledge (RAG):** every `.txt` file in `data/` (for example
  `sales_policy.txt`) is indexed with FAISS the first time the agent searches
  it. Add your own policy files there.

## Settings

Set these in `.env`:

- `GOOGLE_API_KEY` (required): your Gemini API key.
- `FRONTEND_ORIGINS` (optional): comma-separated URLs allowed to call the API.
  Defaults to `http://localhost:5173,http://127.0.0.1:5173`.
