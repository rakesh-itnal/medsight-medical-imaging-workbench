# ADR 0001: Start with NIfTI volume ingestion

- Status: Accepted
- Date: 2026-12-19

## Context

DICOM ingestion requires careful handling of multi-file series, transfer syntaxes, private tags, pixel rescale, display windows, and privacy concerns. The first milestone needs a reproducible 3D volume viewer that can be unit-tested without a PACS or a clinical network.

## Decision

Start with NIfTI `.nii` and `.nii.gz` files using nibabel. Validate shape, affine, spacing, intensity values, and maximum voxels. Keep the original file name and arbitrary header text out of persistent public metadata.

## Consequences

This limits the first milestone to research files that are already packaged as NIfTI. DICOM series import and DICOMweb are future work and will require a dedicated privacy and conformance review.
