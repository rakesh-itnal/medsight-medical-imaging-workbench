# MedSight — Medical Imaging Research Workbench

MedSight is a local-first research prototype for exploring 3D medical imaging volumes and experimenting with segmentation models. It provides a FastAPI service for NIfTI volume ingestion and slice retrieval, a React/TypeScript viewer, and a separate MONAI/PyTorch training workflow for the Medical Segmentation Decathlon (MSD) BrainTumour task.

> **Research-only software.** MedSight is not a medical device, does not provide diagnoses or treatment recommendations, and must not be used to make clinical decisions. The included generated phantom is synthetic and is not patient data. Model outputs are experimental and require independent validation.

## Features
- Upload .nii and .nii.gz files through a size-limited API.
- Inspect volume shape, spacing, orientation, intensity range, and channels.
- Browse axial, coronal, and sagittal slices.
- Store volumes under generated IDs rather than trusting upload filenames.
- Generate a synthetic NIfTI phantom for smoke testing.
- Optional MONAI 3D U-Net workflow for MSD BrainTumour, with configured train/validation split and metrics.
- Tests, static checks, Docker, CI, and security scanning.

## Quick start — Windows PowerShell
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e "backend[dev]"
Copy-Item .env.example .env
python scripts\create_demo_volume.py
uvicorn medsight.main:app --app-dir backend\src --reload --host 127.0.0.1 --port 8000
```
Second terminal:
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
API docs: http://127.0.0.1:8000/docs. Vite normally runs at http://localhost:5173.

## Quality checks
```powershell
pytest backend\tests -q
ruff check --config backend/pyproject.toml backend scripts
mypy --config-file backend/pyproject.toml backend\src
cd frontend
npm run typecheck
npm run build
```

## Optional training
Get MSD Task01_BrainTumour from an official or recognised distribution and review its separate CC-BY-SA 4.0 terms. Set MEDSIGHT_MSD_ROOT to its extracted directory containing dataset.json, imagesTr, and labelsTr:
```powershell
pip install -e "backend[training]"
$env:MEDSIGHT_MSD_ROOT = "D:\datasets\Task01_BrainTumour"
python -m medsight.ml.train --config configs\training.yaml
```
Training can be compute-intensive and is not run in CI.

## Safety and data
This is a software engineering research prototype, not a clinical application. It must not be used for diagnosis, screening, triage, treatment choice, or clinical decisions. Use synthetic data for demos and only authorised, de-identified data in controlled research. Pixel data may contain burned-in identifiers; limited API metadata is not equivalent to de-identification. Do not commit patient data, environment files, credentials, external datasets, or trained model weights.

## Architecture and layout
React/TypeScript viewer -> FastAPI -> nibabel NIfTI validation -> local NumPy volume store -> Pillow orthogonal slice renderer.
The separate MONAI pipeline trains a 3D U-Net on MSD BrainTumour training entries only.

- backend/: FastAPI application, imaging, storage, ML workflow, tests
- frontend/: React + TypeScript viewer
- configs/: training settings
- scripts/: synthetic phantom and metadata validation
- docs/: architecture, dataset, model card, safety, operations, ADR
- infra/: Dockerfiles, Compose, Nginx, Prometheus
- .github/workflows/: CI and security

## References
- [MONAI documentation](https://monai.readthedocs.io/en/stable/)
- [MONAI on PyPI](https://pypi.org/project/monai/)
- [Medical Segmentation Decathlon](https://medicaldecathlon.com/)
- [MSD on AWS Open Data](https://registry.opendata.aws/msd/)
- [NIfTI reference](https://nifti.nimh.nih.gov/)
- [DICOM Standard](https://www.dicomstandard.org/)

Source code is MIT licensed. External datasets and third-party components retain their own licensing terms.
