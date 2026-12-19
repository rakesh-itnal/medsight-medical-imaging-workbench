# MedSight — Medical Imaging Research Workbench

MedSight is a local-first research prototype for exploring 3D medical imaging volumes and experimenting with segmentation models. It provides a FastAPI service for NIfTI volume ingestion and slice retrieval, a React/TypeScript viewer, and a separate MONAI/PyTorch training workflow for the Medical Segmentation Decathlon (MSD) BrainTumour task.

> **Research-only software.** MedSight is not a medical device, does not provide diagnoses or treatment recommendations, and must not be used to make clinical decisions. The included generated phantom is synthetic and is not patient data. Model outputs are experimental and require independent validation before any research or clinical interpretation.

## What is included

- Upload `.nii` and `.nii.gz` volumes through a size-limited API.
- Inspect volume shape, voxel spacing, orientation, intensity range, and channel count without exposing patient-identifying header fields in API responses.
- Browse axial, coronal, and sagittal slices in a browser UI; select a channel for multi-modal volumes.
- Store data locally using generated IDs rather than trusting uploaded filenames.
- Generate a clearly synthetic sample NIfTI phantom for smoke testing.
- Train a 3D MONAI U-Net on the MSD BrainTumour training set with a deterministic train/validation split, Dice + Cross-Entropy loss, sliding-window validation, and checkpointing.
- Run unit tests, static checks, Docker Compose, GitHub Actions CI, and security scanning.

## Architecture

```text
Browser (React + TypeScript)
        | HTTP / JSON / PNG
        v
FastAPI API  ---- settings from environment
        |
        +---- NIfTI validation (nibabel)
        +---- local volume store (NumPy + JSON metadata)
        +---- orthogonal slice renderer (Pillow)

Offline ML workflow
MSD Task01_BrainTumour -> MONAI transforms -> 3D U-Net -> validation -> model checkpoint
```

The viewer and API run without a GPU. GPU support is used only for optional model training. DICOM ingestion and DICOMweb integration are planned future work; the first release is intentionally NIfTI-first so that geometry and volume handling can be tested independently.

## Requirements

- Python 3.11 or newer.
- Node.js 22 or newer and npm.
- Git.
- Docker Desktop is optional.
- For model training: a compatible PyTorch installation and the optional MONAI dependencies. A CUDA-capable GPU is recommended; CPU training is possible but may be very slow.

## Quick start — Windows PowerShell

Run these commands from the `medsight-medical-imaging-workbench` directory.

```powershell
# Backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e "backend[dev]"
Copy-Item .env.example .env
python scripts\create_demo_volume.py
uvicorn medsight.main:app --app-dir backend\src --reload --host 127.0.0.1 --port 8000
```

Open a second PowerShell terminal in the same directory:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open the Vite URL printed in the terminal (normally `http://localhost:5173`). API documentation is available at `http://127.0.0.1:8000/docs`.

To generate the sample NIfTI phantom, install backend dependencies first. It is a mathematical synthetic volume, not a clinical scan.

## Run tests and quality checks

```powershell
# From the repository root, with the virtual environment active
pytest backend\tests -q
ruff check --config backend/pyproject.toml backend scripts
mypy --config-file backend/pyproject.toml backend\src

# Frontend
cd frontend
npm run typecheck
npm run build
```

The CI workflow runs backend tests and checks plus the frontend typecheck/build. Training is not run in CI because it requires the external MSD dataset and can require substantial compute.

## Optional model training

1. Obtain the MSD Task01_BrainTumour dataset from the official Medical Segmentation Decathlon source.
2. Read the dataset terms and cite the dataset. The challenge site specifies **CC-BY-SA 4.0** for its released data.
3. Set `MEDSIGHT_MSD_ROOT` to the extracted `Task01_BrainTumour` directory containing `dataset.json`, `imagesTr/`, and `labelsTr/`.
4. Install PyTorch using the official selector for your operating system and CUDA/CPU configuration, then install the optional dependencies:

```powershell
pip install -e "backend[training]"
$env:MEDSIGHT_MSD_ROOT = "D:\datasets\Task01_BrainTumour"
python -m medsight.ml.train --config configs\training.yaml
```

The script splits only the MSD `training` entries into train and validation partitions using the configured seed. It does not read the challenge `test` partition. The default 3D crop and network settings are compute-intensive; reduce crop size, batch size, and cache rate in `configs/training.yaml` for constrained hardware.

## Configuration

Copy `.env.example` to `.env`. The API reads the following environment variables from the process environment or the local `.env` file:

| Variable | Purpose | Default |
|---|---|---|
| `MEDSIGHT_STORAGE_DIR` | Local directory for ingested volumes | `data/storage` |
| `MEDSIGHT_MAX_UPLOAD_MB` | Maximum compressed upload size | `256` |
| `MEDSIGHT_MAX_VOXELS` | Maximum voxels per channel | `80000000` |
| `MEDSIGHT_ALLOWED_ORIGINS` | Comma-separated browser origins | `http://localhost:5173` |
| `MEDSIGHT_LOG_LEVEL` | Application log level | `INFO` |
| `MEDSIGHT_MSD_ROOT` | External MSD dataset root for training | unset |
| `VITE_API_BASE_URL` | Frontend API prefix | `/api/v1` |

No API keys are required. Do not commit `.env`, source patient data, trained weights, or real imaging studies.

## Data handling and privacy

MedSight stores uploaded voxel arrays and a deliberately limited technical metadata record. It does not store the original upload filename or copy arbitrary NIfTI header text into API responses. This is **not a complete anonymisation or de-identification solution**: pixel data can contain burned-in identifiers, and external datasets may have their own terms and restrictions. Use synthetic data for demos and only use appropriately authorised, de-identified data in a controlled research environment. Keep storage local and restrict access to the host machine.

## Evaluation

The training workflow records training loss and validation Dice in a JSONL history file and saves the best checkpoint by validation Dice. This is a baseline experiment, not evidence of clinical performance. For a proper study, add patient-level split verification, external validation, calibration/uncertainty analysis, subgroup evaluation, reproducibility checks, and expert review. Do not compare results across different dataset versions or preprocessing configurations without documenting the changes.

## Repository layout

```text
backend/                 FastAPI application, volume service, ML training package
  src/medsight/          API, settings, imaging, storage, ML workflow
  tests/                 Unit and API tests
frontend/                React + TypeScript research viewer
configs/                 Training configuration
scripts/                 Synthetic volume generation and metadata validation
docs/                    Architecture, data, safety, model card, operations, ADRs
infra/                   Dockerfiles, Compose, Nginx, Prometheus configuration
.github/workflows/       CI and security workflows
data/                    Empty local data locations; never commit patient data
```

## References

- [Project MONAI documentation](https://monai.readthedocs.io/en/stable/)
- [MONAI on PyPI](https://pypi.org/project/monai/)
- [Medical Segmentation Decathlon](https://medicaldecathlon.com/) — released data terms and task descriptions
- [Medical Segmentation Decathlon on AWS Open Data](https://registry.opendata.aws/msd/)
- [NIfTI format reference](https://nifti.nimh.nih.gov/)
- [DICOM Standard](https://www.dicomstandard.org/) — relevant to the planned DICOM extension

## License

The MedSight source code is provided under the MIT License. The MSD dataset is separately licensed; its terms do not change the license of this code. Third-party datasets, weights, and libraries retain their own licenses.
