from __future__ import annotations

import argparse
import json
from pathlib import Path

REQUIRED = {"volume_id", "display_name", "shape", "spacing_mm", "orientation", "channels"}


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate MedSight stored metadata JSON")
    parser.add_argument("metadata", type=Path, help="Path to metadata.json")
    args = parser.parse_args()
    record = json.loads(args.metadata.read_text(encoding="utf-8"))
    missing = sorted(REQUIRED - record.keys())
    if missing:
        raise SystemExit(f"Missing required metadata fields: {', '.join(missing)}")
    shape = record["shape"]
    if len(shape) not in (3, 4) or any(not isinstance(value, int) or value <= 0 for value in shape):
        raise SystemExit("Invalid volume shape")
    if len(record["spacing_mm"]) != 3 or any(float(value) <= 0 for value in record["spacing_mm"]):
        raise SystemExit("Invalid voxel spacing")
    print("Metadata schema check passed")


if __name__ == "__main__":
    main()
