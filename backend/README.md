# MedSight API

FastAPI service for local NIfTI ingestion, metadata inspection, orthogonal slice retrieval, and volume deletion.

Run from repository root:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e "backend[dev]"
uvicorn medsight.main:app --app-dir backend\src --reload --port 8000
```
See root README and docs/ for configuration, provenance, and safety boundaries.
