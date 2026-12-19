# Operations guide

## Local services

- API: `127.0.0.1:8000`
- API docs: `127.0.0.1:8000/docs`
- Vite UI: `127.0.0.1:5173`
- Data root: `MEDSIGHT_STORAGE_DIR`

## Health check

`GET /api/v1/health` returns a small status object. It does not prove model availability or dataset readiness.

## Backups and deletion

The initial store is file-based. Back up the entire configured volume root only when you have permission to retain the data. Deleting an item removes its UUID directory; it does not securely erase storage media or backups.

## Troubleshooting

- `503` from NIfTI upload: install backend dependencies including nibabel.
- `413`: increase `MEDSIGHT_MAX_UPLOAD_MB` only when host storage and memory are sufficient.
- `422`: verify the upload is a valid 3D or 4D NIfTI volume, with no more than four channels, finite values, and an invertible affine.
- Viewer cannot reach API: verify API port and `VITE_API_BASE_URL`/Vite proxy.
- Training cannot find data: point `MEDSIGHT_MSD_ROOT` to the extracted `Task01_BrainTumour` directory, not its parent download archive.
