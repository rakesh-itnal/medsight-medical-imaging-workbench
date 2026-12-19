# Model card — MSD BrainTumour baseline

## Intended use

Research and engineering experimentation on the Medical Segmentation Decathlon Task01_BrainTumour data. The model is a 3D U-Net baseline implemented with MONAI and PyTorch.

## Out-of-scope use

Clinical diagnosis, treatment planning, patient triage, autonomous reporting, or use as a medical device. The model has not undergone clinical validation, regulatory assessment, or prospective evaluation.

## Input and output

- Input: four-channel 3D MRI volumes as described by the MSD task.
- Output: four segmentation classes (background plus three tumour labels). The training code maps source label value 4 to class index 3.
- Preprocessing and resampling are controlled by `configs/training.yaml`.

## Training and evaluation

The workflow records a seed, configuration, training loss, and mean validation Dice. It uses a deterministic split of the provided training cases, not the challenge test set. Performance is not reported here because no model has been trained as part of this repository bootstrap.

## Limitations and risks

Performance may vary across scanners, acquisition protocols, institutions, demographics, preprocessing versions, and lesion characteristics. A single scalar validation Dice does not establish clinical utility. Further work should include patient-level leakage checks, external validation, subgroup analysis, uncertainty estimation, robustness tests, and expert review.

## Status

Baseline training code is provided. No trained weights are committed. No clinical performance claim is made.
