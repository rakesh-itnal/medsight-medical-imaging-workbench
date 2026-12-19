from __future__ import annotations

import argparse
from pathlib import Path

import nibabel as nib
import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a synthetic NIfTI phantom for UI smoke tests")
    parser.add_argument("--output-dir", type=Path, default=Path("data/demo"))
    parser.add_argument("--shape", nargs=3, type=int, default=(96, 96, 64))
    args = parser.parse_args()
    if any(size < 8 for size in args.shape):
        parser.error("Each volume dimension must be at least 8 voxels")

    x, y, z = np.indices(tuple(args.shape), dtype=np.float32)
    center = (np.asarray(args.shape, dtype=np.float32) - 1) / 2
    radius = np.asarray(args.shape, dtype=np.float32) * np.asarray([0.24, 0.30, 0.28])
    distance = (((x - center[0]) / radius[0]) ** 2
                + ((y - center[1]) / radius[1]) ** 2
                + ((z - center[2]) / radius[2]) ** 2)
    phantom = np.exp(-2.0 * distance).astype(np.float32)
    phantom += (0.03 * np.random.default_rng(42).normal(size=phantom.shape)).astype(np.float32)
    phantom = np.clip(phantom, 0.0, 1.0)
    mask = (distance < 0.22).astype(np.uint8)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    affine = np.diag([1.0, 1.0, 1.5, 1.0])
    nib.save(nib.Nifti1Image(phantom, affine), str(args.output_dir / "synthetic_phantom.nii.gz"))
    nib.save(nib.Nifti1Image(mask, affine), str(args.output_dir / "synthetic_mask.nii.gz"))
    print(f"Created synthetic phantom and mask in {args.output_dir.resolve()}")


if __name__ == "__main__":
    main()
