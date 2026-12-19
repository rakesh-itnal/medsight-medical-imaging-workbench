# Dataset and provenance notes

## Medical Segmentation Decathlon — Task01_BrainTumour

- Official entry point: https://medicaldecathlon.com/
- AWS Open Data registry: https://registry.opendata.aws/msd/
- Task name: Brain Tumour (multimodal MRI segmentation).
- Dataset site states the released data are distributed under **CC-BY-SA 4.0**. Verify the current terms and required attribution on the source site before downloading or redistributing any data.
- Dataset is not bundled in this repository. The user must obtain it from the official source and set `MEDSIGHT_MSD_ROOT` to the extracted task directory.
- Expected structure includes `dataset.json`, `imagesTr/`, and `labelsTr/`.

The training script uses only entries listed in the `training` section of `dataset.json`. It splits those entries deterministically into training and validation subsets. It does not use the test partition. Never claim leaderboard performance from a local split.

## Synthetic demo data

`scripts/create_demo_volume.py` generates an artificial ellipsoid intensity field and a simple binary mask. It is designed only to verify upload, storage, and slice-viewer behaviour. It contains no patient data and is not a medical image dataset.

## Data handling

The application does not store the original upload filename or expose free-text NIfTI header fields. However, image pixels can contain burned-in identifiers and external datasets may be re-identifiable. Metadata minimisation is not equivalent to de-identification. Use appropriately authorised data only.
