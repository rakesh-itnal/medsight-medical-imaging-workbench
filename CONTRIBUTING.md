# Contributing

Thanks for contributing to MedSight.

- Python 3.11+ for the API and tests; Node.js 22+ for the viewer.
- Install backend development dependencies with `pip install -e "backend[dev]"`.
- Install frontend dependencies with `npm install` from `frontend/`.
- Keep paths, upload bounds, CORS origins, and model settings configurable.
- Add tests for new validation, storage, API, and imaging behaviour.
- Never commit patient scans, credentials, environment files, or model checkpoints.
- Describe outputs as experimental, not clinical diagnoses or validated results.
- Document data provenance and licensing changes.

Before submitting, run backend pytest, Ruff, mypy, frontend typecheck, and frontend production build. State checks that were not run.
