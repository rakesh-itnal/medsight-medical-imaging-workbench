# Roadmap

## v0.1 — NIfTI-first research viewer

- [x] Local NIfTI upload and validation.
- [x] UUID-based file storage and limited metadata API.
- [x] Axial, coronal, and sagittal slice retrieval.
- [x] Synthetic phantom generation.
- [x] MONAI baseline training workflow.

## v0.2 — Imaging workflow depth

- [ ] Overlay segmentation masks with a configurable opacity slider.
- [ ] Add NIfTI label-map upload and geometry consistency checks.
- [ ] Add volume rendering and linked crosshairs with a dedicated medical-imaging visualization library.
- [ ] Add structured audit events and configurable retention.

## v0.3 — DICOM support

- [ ] DICOM series ingestion and validation using pydicom/SimpleITK.
- [ ] Orientation-aware sorting and rescale/window semantics.
- [ ] Carefully scoped de-identification workflow with validation and burned-in-text warnings.
- [ ] Optional DICOMweb integration following the DICOM standard.

## v1 — Reproducible research platform

- [ ] Model inference endpoint and model registry.
- [ ] Experiment comparison, per-class metrics, confidence intervals, and error analysis.
- [ ] User authentication, role-based permissions, audit logging, and encrypted object storage before any multi-user deployment.
- [ ] External validation datasets and expert-reviewed evaluation.
