"""Run the phase 3 baseline using the exact AgroPilot partitions."""
import argparse
from collections import Counter
import csv
from hashlib import file_digest, sha256
from io import BytesIO
import json
from pathlib import Path
import platform
import random
import shutil

import numpy as np
from PIL import Image, __version__ as pillow_version
import torch
from sklearn.metrics import classification_report, confusion_matrix
from torch import nn
from torch.utils.data import DataLoader, Dataset
import torchvision

from classifier import build_classifier, format_leaf, image_transform

CASSAVA = "cassava_kaggle_2020"


class LeafDataset(Dataset):
    def __init__(self, samples, classes, training):
        self.samples = samples
        self.indices = {label: index for index, label in enumerate(classes)}
        self.transform = image_transform(training)

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, index):
        path, row = self.samples[index]
        with Image.open(path) as image:
            rgb = image.convert("RGB")
        return self.transform(rgb), self.indices[row["class_key"]]


def sample_path(row, bundle, cassava, cache):
    if cassava is None or row["source"] != CASSAVA:
        path = bundle / row["image"]
        if sha256(path.read_bytes()).hexdigest() != row["image_sha256"]:
            raise ValueError(f"Image mismatch: {path}")
        return path
    source = cassava / row["source_path"]
    contents = source.read_bytes()
    if sha256(contents).hexdigest() != row["source_sha256"]:
        raise ValueError(f"Cassava source mismatch: {source}")
    target = cache / row["image"]
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(BytesIO(contents)) as picture:
        format_leaf(picture).save(target, format="JPEG", quality=95, subsampling=0)
    return target


def load_splits(args, indexes):
    root = args.release or args.bundle
    cassava = None if args.release else args.cassava
    splits = {"train": [], "validation": []}
    groups = {"train": set(), "validation": set()}
    counts = Counter()
    for index in indexes:
        with index.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                split = row["split"]
                key = (split, row["class_key"])
                counts[key] += 1
                groups[split].add(row["leakage_group_id"])
                if args.smoke and counts[key] > 2:
                    continue
                path = sample_path(row, root, cassava, args.cache)
                splits[split].append((path, row))
        print(f"Verified {index.name}; {sum(map(len, splits.values()))} images ready", flush=True)
    if groups["train"] & groups["validation"] or any("" in group for group in groups.values()):
        raise ValueError("Leakage group overlap or missing groups")
    return splits


def fingerprint(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def manifest_paths(args, config):
    release = (args.release or args.bundle) / "release.json"
    if fingerprint(release) != config["release_sha256"]:
        raise ValueError("Release fingerprint mismatch")
    if args.release is None:
        return [args.bundle / "samples.csv"]
    expected = json.loads(release.read_text(encoding="utf-8"))["files_sha256"]
    manifests = [args.release / "train.csv", args.release / "validation.csv"]
    for index in manifests:
        if fingerprint(index) != expected[index.name]:
            raise ValueError(f"Manifest fingerprint mismatch: {index}")
    return manifests


def metrics(labels, predictions, classes):
    indices = list(range(len(classes)))
    report = classification_report(labels, predictions, labels=indices, target_names=classes,
                                   output_dict=True, zero_division=0)
    report["confusion_matrix"] = confusion_matrix(labels, predictions, labels=indices).tolist()
    return report


def labels_for(dataset):
    return [dataset.indices[row["class_key"]] for _, row in dataset.samples]


def evaluate(model, loader, device, classes):
    model.eval()
    predictions = []
    with torch.inference_mode():
        for images, _ in loader:
            logits = model(images.to(device))
            if not torch.isfinite(logits).all():
                raise RuntimeError("Non-finite validation logits")
            predictions.extend(logits.argmax(1).cpu().tolist())
    return metrics(labels_for(loader.dataset), predictions, classes)


def train_epoch(model, loader, optimizer, loss_fn, scaler, device):
    model.train()
    total = torch.zeros((), device=device)
    for images, labels in loader:
        optimizer.zero_grad(set_to_none=True)
        with torch.autocast(device.type, enabled=scaler.is_enabled(), dtype=torch.float16):
            loss = loss_fn(model(images.to(device, non_blocking=True)), labels.to(device, non_blocking=True))
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()
        total += loss.detach() * len(labels)
    average = (total / len(loader.dataset)).item()
    if not np.isfinite(average):
        raise RuntimeError("Non-finite training loss")
    return average


def fit_seed(seed, data, classes, config, device, output, baseline_score):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    options = dict(batch_size=config["batch_size"], num_workers=config["workers"],
                   pin_memory=device.type == "cuda", persistent_workers=config["workers"] > 0)
    train = DataLoader(data["train"], shuffle=True, **options)
    val = DataLoader(data["validation"], **options)
    model = build_classifier(len(classes), pretrained=config["pretrained"]).to(device)
    frequencies = np.bincount(labels_for(data["train"]), minlength=len(classes))
    weights = torch.tensor(1 / np.sqrt(frequencies), device=device, dtype=torch.float32)
    loss_fn = nn.CrossEntropyLoss(weight=weights)
    optimizer = torch.optim.AdamW(model.parameters(), lr=config["learning_rate"])
    scaler = torch.amp.GradScaler("cuda", enabled=device.type == "cuda")
    best_score, best_epoch, history = -1.0, 0, []
    for epoch in range(1, config["epochs"] + 1):
        loss = train_epoch(model, train, optimizer, loss_fn, scaler, device)
        report = evaluate(model, val, device, classes)
        score = report["macro avg"]["f1-score"]
        history.append({"epoch": epoch, "loss": loss, "validation_macro_f1": score})
        print(f"seed={seed} epoch={epoch} loss={loss:.4f} validation_macro_f1={score:.4f}", flush=True)
        if score > best_score:
            best_score, best_epoch, best = score, epoch, report
            if score > baseline_score:
                torch.save(model.state_dict(), output / f"mobilenet_v3_small-seed{seed}.pt")
        if epoch - best_epoch >= config["patience"]:
            break
    return {"seed": seed, "best_epoch": best_epoch, "validation": best, "history": history}


def run(args):
    config = json.loads((args.bundle / "run-config.json").read_text(encoding="utf-8"))
    if args.smoke:
        config.update(seeds=[42], epochs=1, workers=0, pretrained=False)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    if device.type != "cuda" and not args.smoke:
        raise RuntimeError("Enable a GPU accelerator for the full benchmark")
    if device.type == "cpu":
        torch.set_num_threads(2)
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    args.output.mkdir(parents=True, exist_ok=False)
    indexes = manifest_paths(args, config)
    splits = load_splits(args, indexes)
    classes = sorted({row["class_key"] for _, row in splits["train"]})
    if {row["class_key"] for _, row in splits["validation"]} != set(classes):
        raise ValueError("Train and validation must cover the same classes")
    data = {split: LeafDataset(items, classes, split == "train") for split, items in splits.items()}
    actual = labels_for(data["validation"])
    majority = Counter(labels_for(data["train"])).most_common(1)[0][0]
    baseline = metrics(actual, [majority] * len(actual), classes)
    threshold = baseline["macro avg"]["f1-score"]
    runs = [fit_seed(seed, data, classes, config, device, args.output, threshold)
            for seed in config["seeds"]]
    scores = [entry["validation"]["macro avg"]["f1-score"] for entry in runs]
    source_files = [Path(__file__), Path(__file__).with_name("classifier.py"), args.bundle / "run-config.json"]
    files = [*indexes, *source_files]
    artifact = {"config": config, "classes": classes, "smoke": args.smoke,
                "counts": {split: len(dataset) for split, dataset in data.items()},
                "environment": {"python": platform.python_version(), "pillow": pillow_version,
                                "torch": torch.__version__, "torchvision": torchvision.__version__,
                                "cuda": torch.version.cuda,
                                "device": torch.cuda.get_device_name() if device.type == "cuda" else "cpu"},
                "sha256": {file.name: fingerprint(file) for file in files},
                "baseline": baseline, "runs": runs, "mean_validation_macro_f1": float(np.mean(scores)),
                "std_validation_macro_f1": float(np.std(scores)),
                "beats_baseline_all_seeds": min(scores) > threshold}
    (args.output / "metrics.json").write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    for file in source_files:
        shutil.copy2(file, args.output)
    print(f"Baseline macro F1={threshold:.4f}; model mean={np.mean(scores):.4f}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle", required=True, type=Path)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--release", type=Path)
    inputs.add_argument("--cassava", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    if args.cassava is not None and args.cache is None:
        parser.error("--cassava requires --cache")
    run(args)
