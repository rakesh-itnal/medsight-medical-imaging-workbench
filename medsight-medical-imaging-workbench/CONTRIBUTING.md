# Contributing

1. Open an issue describing the problem, expected behaviour, and a reproducible example using synthetic data.
2. Create a focused branch from `main`.
3. Add or update tests for every behaviour change. Do not add patient scans or model weights.
4. Run `pytest backend/tests -q`, `ruff check backend scripts`, `mypy backend/src`, and the frontend typecheck/build.
5. Update documentation, configuration examples, and the model/data card when relevant.
6. Submit a pull request with test output and a concise description of risks.

Never include patient identifiers, screenshots of real records, API tokens, or copyrighted datasets in issues and pull requests. Use synthetic fixtures.
