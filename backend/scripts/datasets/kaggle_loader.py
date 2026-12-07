"""Portable CSV reader: use the same release layout locally and under /kaggle/input."""
import csv
from pathlib import Path


def load_samples(root, *, crop=None, recommended_use=None, split=None, domain="in_domain"):
    """Return eligible source annotations. No split is silently invented."""
    root = Path(root)
    with (root / "primary.csv").open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream))
    selected = []
    for record in records:
        if domain and record.get("domain", "in_domain") != domain:
            continue
        if split and record.get("split") != split:
            continue
        if crop and record["crop"] != crop:
            continue
        if recommended_use and record["recommended_use"] != recommended_use:
            continue
        image = (root / record["image"]).resolve()
        if not image.is_relative_to(root.resolve()) or not image.is_file():
            raise ValueError(f"Missing or unsafe image: {record['id']}")
        selected.append({**record, "image_path": str(image),
                         "class_id": int(record["class_id"]) if record["class_id"] else None})
    return selected
