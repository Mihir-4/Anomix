# Setup

## Database

```powershell
docker compose up -d postgres
```

## Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API no longer auto-creates tables on startup. Apply migrations first.

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

## Train the Model

```powershell
cd backend
python -m ml.generate_dataset --rows 15000
python -m ml.train_model --dataset ml\data\synthetic_transactions.csv
```

After training completes, restart the backend server.

The latest model metadata now records the user-based evaluation split and threshold report.
