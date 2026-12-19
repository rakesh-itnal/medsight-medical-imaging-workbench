.PHONY: install test lint typecheck frontend-build demo api
install:
	python -m pip install -e "backend[dev]"

test:
	pytest backend/tests -q

lint:
	ruff check --config backend/pyproject.toml backend scripts

typecheck:
	cd frontend && npm run typecheck

frontend-build:
	cd frontend && npm run build

demo:
	python scripts/create_demo_volume.py

api:
	uvicorn medsight.main:app --app-dir backend/src --reload --host 127.0.0.1 --port 8000
