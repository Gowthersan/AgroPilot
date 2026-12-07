"""Local source adapters; originals are never changed or extracted wholesale."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import zipfile

BACKEND = Path(__file__).resolve().parents[2]
CASSAVA_LABELS = {
    "0": "bacterial_blight", "1": "brown_streak_disease",
    "2": "green_mottle", "3": "mosaic_disease", "4": "healthy",
}
CASSAVA_NAMES = {
    "0": "Cassava Bacterial Blight (CBB)",
    "1": "Cassava Brown Streak Disease (CBSD)",
    "2": "Cassava Green Mottle (CGM)",
    "3": "Cassava Mosaic Disease (CMD)", "4": "Healthy",
}


def file_sha256(path):
    digest = sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def source_inputs():
    return {
        "maize_manifest": BACKEND / "datasets/maize-unified/manifest.jsonl",
        "cassava_archive": BACKEND / "datasets/cassava-leaf-disease-classification.zip",
        "cassava_supplement": BACKEND / "datasets/public-phase1/cassava-manifest.json",
    }


def maize_records():
    root = BACKEND / "datasets/maize-unified"
    with (root / "manifest.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            record = json.loads(line)
            record["source_eligible"] = record.pop("eligible_primary")
            content = (root / record["image"]).read_bytes()
            if sha256(content).hexdigest() != record["image_sha256"]:
                raise ValueError(f"Corrupt maize image: {record['id']}")
            yield record, content, True


def cassava_records():
    archive = source_inputs()["cassava_archive"]
    with zipfile.ZipFile(archive) as source:
        names = source.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate ZIP member names")
        mapping = json.loads(source.read("label_num_to_disease_map.json"))
        if mapping != CASSAVA_NAMES:
            raise ValueError("Unexpected Cassava label mapping; review taxonomy")
        rows = list(csv.DictReader(io.StringIO(source.read("train.csv").decode("utf-8"))))
        expected = {"train_images/" + row["image_id"] for row in rows}
        actual = {name for name in names if name.startswith("train_images/") and not name.endswith("/")}
        if expected != actual or len(expected) != len(rows):
            raise ValueError("Cassava train.csv/images mismatch or duplicate image IDs")
        for row in sorted(rows, key=lambda item: item["image_id"]):
            member = "train_images/" + row["image_id"]
            label = row["label"]
            content = source.read(member)
            yield {
                "id": sha256(f"cassava_kaggle_2020/{member}".encode()).hexdigest(),
                "crop": "cassava", "label": CASSAVA_LABELS[label],
                "source": "cassava_kaggle_2020", "source_label": mapping[label],
                "source_class_id": int(label), "source_path": member,
                "source_url": "https://www.kaggle.com/competitions/cassava-leaf-disease-classification/data",
                "source_revision": "2020-competition; archive SHA-256 in release.json",
                "original_file": f"{archive.relative_to(BACKEND).as_posix()}!/{member}",
                "source_sha256": sha256(content).hexdigest(),
                "license": "competition_terms_unverified",
                "license_url": "https://www.kaggle.com/competitions/cassava-leaf-disease-classification/rules",
                "attribution": "Makerere University AI Lab; NaCRRI; Kaggle Cassava Leaf Disease Classification (2020)",
                "original_split": "train", "variant": "color",
                "annotation_status": "source_annotation", "recommended_use": "development",
                "source_eligible": True,
            }, content, False


def supplement_records():
    rows = json.loads(source_inputs()["cassava_supplement"].read_text(encoding="utf-8"))
    labels = {"CBB": "bacterial_blight", "CMD": "mosaic_disease", "Healthy": "healthy"}
    for row in sorted(rows, key=lambda item: item["source_id"]):
        path = BACKEND.parent / row["path"]
        content = path.read_bytes()
        if sha256(content).hexdigest() != row["sha256"]:
            raise ValueError(f"Corrupt supplement: {row['source_id']}")
        yield {
            "id": sha256(f"cassava_mendeley/{row['source_id']}".encode()).hexdigest(),
            "crop": "cassava", "label": labels[row["source_label"]],
            "source": "cassava_mendeley", "source_label": row["source_label"],
            "source_path": row["source_name"], "source_url": row["source_url"],
            "source_revision": row["source_version"],
            "original_file": path.relative_to(BACKEND).as_posix(),
            "source_sha256": row["sha256"], "license": row["license"],
            "license_url": "https://creativecommons.org/licenses/by/4.0/",
            "attribution": "Mendeley Data, dataset 3832tx2cb2, version 1; see source dataset for authors",
            "annotation_status": "source_annotation", "recommended_use": "development",
            "variant": "color", "source_eligible": True,
        }, content, False


def all_records():
    yield from maize_records()
    yield from cassava_records()
    yield from supplement_records()
