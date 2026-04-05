# Fashion Inspiration App

AI-powered web app for fashion designers to upload, classify, search, and annotate garment inspiration images.

## Stack

| Layer | Tech |
|---|---|
| Backend | Python 3.11+, FastAPI, SQLAlchemy, SQLite |
| AI | OpenAI GPT-4o Vision |
| Frontend | React 18, Vite |
| Tests | pytest, FastAPI TestClient |

## Project Structure

```
fashion-inspiration-app/
├── app/
│   ├── backend/
│   │   ├── main.py                  # FastAPI app entry point
│   │   ├── database.py              # SQLAlchemy engine & session
│   │   ├── models.py                # GarmentImage ORM model
│   │   ├── schemas.py               # Pydantic request/response schemas
│   │   ├── requirements.txt
│   │   ├── .env.example
│   │   ├── routers/
│   │   │   ├── images.py            # Upload, list, delete endpoints
│   │   │   ├── annotations.py       # PATCH annotations endpoint
│   │   │   ├── filters.py           # Dynamic filter options
│   │   │   └── search.py            # Full-text search
│   │   └── services/
│   │       └── ai_classifier.py     # GPT-4o Vision classification
│   └── frontend/
│       ├── src/
│       │   ├── App.jsx              # Main app shell
│       │   ├── api.js               # API client
│       │   └── components/
│       │       ├── UploadPanel.jsx  # Upload form
│       │       ├── FilterBar.jsx    # Dynamic filter dropdowns
│       │       └── ImageCard.jsx    # Card + detail modal + annotations
│       ├── vite.config.js
│       └── package.json
├── eval/
│   ├── evaluate.py                  # Per-attribute accuracy evaluation script
│   ├── labels.json                  # Hand-labeled test set (add your images here)
│   └── test_images/                 # Place test images here
└── tests/
    ├── conftest.py
    ├── test_unit_parser.py          # Unit: parse_classification_response
    ├── test_integration_filters.py  # Integration: filter & search endpoints
    └── test_e2e_workflow.py         # E2E: upload → classify → annotate → filter
```

## Setup

### 1. Clone and configure environment

```bash
cd fashion-inspiration-app/app/backend
cp .env.example .env
# Edit .env and set your OPENAI_API_KEY
```

### 2. Backend

```bash
cd app/backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Backend runs at http://localhost:8000  
Interactive API docs: http://localhost:8000/docs

### 3. Frontend

```bash
cd app/frontend
npm install
npm run dev
```

Frontend runs at http://localhost:5173

## Running Tests

```bash
cd fashion-inspiration-app
pip install -r app/backend/requirements.txt  # if not already installed
pytest tests/ -v
```

## Model Evaluation

Place 50–100 test images in `eval/test_images/` and fill `eval/labels.json` with expected attributes (see the example format inside the file). Then run:

```bash
cd fashion-inspiration-app
python eval/evaluate.py \
  --images-dir eval/test_images \
  --labels eval/labels.json
```

The script reports per-attribute accuracy for: `garment_type`, `style`, `material`, `pattern`, `occasion`, `continent`.

## Key Architectural Decisions

- **SQLite** — Chosen for simplicity and zero-config local setup. Swap the `SQLALCHEMY_DATABASE_URL` in `database.py` for PostgreSQL in production.
- **GPT-4o Vision** — Single model call returns both a rich description and structured JSON attributes, avoiding the need for a fine-tuned classifier.
- **Dynamic filters** — Filter options (`/api/filters`) are derived directly from distinct DB values, so adding new images automatically expands available filters with no code changes.
- **Annotations vs AI output** — Designer annotations (`user_tags`, `user_notes`, `user_observations`) are stored in dedicated columns and clearly distinguished in the UI from AI-generated attributes.
- **Vite proxy** — The frontend proxies `/api` and `/uploads` to the backend, so no CORS configuration is needed for local development beyond the allow-list in `main.py`.

## Known Limitations & Next Steps

- **Location inference** — GPT-4o infers location from visual cues (storefronts, architecture, street signs). Accuracy is low for ambiguous shots; adding GPS EXIF extraction would improve this significantly.
- **Color search** — Color palette is stored as a JSON array; substring matching works for search but faceted color filtering would benefit from a proper color normalization step.
- **No auth** — The app has no authentication. For a production deployment, add OAuth or API-key-based auth.
- **Batch upload** — Currently supports one image at a time; background task queue (e.g., Celery or FastAPI BackgroundTasks) would improve throughput for bulk ingestion.
# FI_App
# FI_App
