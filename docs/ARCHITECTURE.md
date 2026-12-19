# Architecture

## Design goals

- Local-first processing and storage for the initial research prototype.
- Treat uploaded files as untrusted inputs; use UUID storage names and strict size/shape limits.
- Keep identifying header information out of API response schemas and never trust a supplied filename as a path.
- Separate image ingestion/viewing from model training so the viewer does not require GPU dependencies.
- Make each experiment reproducible through configuration, seed, dataset descriptor, and recorded validation metrics.

## Components

### API layer

FastAPI exposes health, volume upload/list/detail/delete, and orthogonal PNG slice endpoints. Pydantic schemas whitelist fields returned to the UI. The API accepts NIfTI only in the first iteration. A request is bounded by `MEDSIGHT_MAX_UPLOAD_MB` and a voxel limit from `MEDSIGHT_MAX_VOXELS`.

### Storage layer

Each upload receives a random UUID directory containing `volume.npy` and `metadata.json`. Metadata captures shape, voxel spacing, axis codes, intensity range, and an internal affine matrix. The affine is not returned by the public API schema. The original filename is not persisted. Storage is filesystem-based for a single-user workstation; use an authenticated object store and database before multi-user deployment.

### Viewer

The React UI reads metadata and rendered PNG slices from the API. Slice planes are mapped to NumPy axes. The current renderer performs per-slice percentile windowing for display; it is not a calibrated medical display pipeline and does not preserve DICOM display semantics.

### ML workflow

The training module is an offline MONAI pipeline. It consumes the MSD Task01_BrainTumour training entries and creates its own deterministic train/validation split. It maps the source label value 4 to class 3, creating four classes including background. Model checkpoints are stored under `data/experiments` and excluded from Git.

## Data flow

1. User selects a `.nii` or `.nii.gz` file.
2. API enforces upload size and extension restrictions.
3. nibabel parses the image; shape, data type, voxel limit, affine, and finite values are validated.
4. A float32 NumPy volume and limited metadata are atomically stored under a UUID directory.
5. Browser requests metadata and one slice at a time.
6. Optional offline model training reads MSD data separately; training artifacts are not automatically loaded into the viewer.

## Current limitations

No authentication, user accounts, audit trail, multi-tenant isolation, DICOM ingestion, PACS integration, segmentation editor, model inference endpoint, GPU job queue, or database is included in this initial implementation. Do not expose the service to an untrusted network.
