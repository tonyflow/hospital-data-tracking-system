# Hospital Data Tracking System

This project contains:

- `frontend/`: Angular drag-and-drop UI for categorizing patients.
- `backend/`: FastAPI service with SQLite persistence for patient classifications.

## Backend (FastAPI)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.app.main:app --reload
```

Backend runs at `http://localhost:8000`.

## Frontend (Angular)

```bash
cd frontend
npm install
npm start
```

Frontend runs at `http://localhost:4200`.

## API Endpoints

- `GET /patients`: returns all patients and their current category (if any).
- `POST /patients/import-csv`: imports patients from CSV with columns `name`, `surname`, and `surigical operation` (also accepts `surgical operation`).
- `POST /categorizations`: saves patient category assignments.

Request body for save:

```json
{
  "assignments": [
    { "patient_id": 1, "category": "expected_good" },
    { "patient_id": 2, "category": "unexpected_bad" }
  ]
}
```
