"""Prepare a private Kaggle input backed by AgroPilot's train/validation splits."""
import argparse
import csv
from hashlib import file_digest
import io
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

SCRIPTS = Path(__file__).resolve().parent
CASSAVA = "cassava_kaggle_2020"
ATTRIBUTION = ("source", "source_url", "license", "license_url", "attribution", "modified")
FIELDS = ("id", "split", "class_key", "leakage_group_id", "image", "image_sha256",
          "source_path", "source_sha256", *ATTRIBUTION)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def selected_rows(release, metadata):
    for split in ("train", "validation"):
        manifest = release / f"{split}.csv"
        if digest(manifest) != metadata["files_sha256"][manifest.name]:
            raise ValueError(f"Unverified manifest: {manifest}")
        with manifest.open(encoding="utf-8", newline="") as stream:
            yield from csv.DictReader(stream)


def add_sample(archive, release, row):
    selected = {key: row[key] for key in FIELDS}
    if row["source"] == CASSAVA:
        return selected
    if row["license"] != "CC BY 4.0":
        raise ValueError(f"Unexpected license for {row['source']}: {row['license']}")
    image = release / row["image"]
    if digest(image) != row["image_sha256"]:
        raise ValueError(f"Modified image: {image}")
    archive.write(image, row["image"])
    return selected


def prepare(release, output):
    config_path = SCRIPTS / "run-config.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    release_path = release / "release.json"
    if digest(release_path) != config["release_sha256"]:
        raise ValueError("The release differs from the training configuration")
    metadata = json.loads(release_path.read_text(encoding="utf-8"))
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        index = io.StringIO(newline="")
        writer = csv.DictWriter(index, fieldnames=FIELDS)
        writer.writeheader()
        for row in selected_rows(release, metadata):
            writer.writerow(add_sample(archive, release, row))
        archive.writestr("samples.csv", index.getvalue())
        for name in ("run-config.json", "classifier.py", "train.py"):
            archive.write(SCRIPTS / name, name)
        archive.write(release_path, "release.json")
    with ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise ValueError(f"Invalid archive: {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare(args.release, args.output)
