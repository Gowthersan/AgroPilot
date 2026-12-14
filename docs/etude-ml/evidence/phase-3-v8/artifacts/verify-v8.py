"""Verify and install the private Kaggle V8 benchmark archive."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import shutil
from statistics import mean
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import torch

SEEDS = (42, 73, 101)
CODE = ("classifier.py", "train.py", "run-config.json")
WEIGHTS = tuple(f"mobilenet_v3_small-seed{seed}.pt" for seed in SEEDS)
RELEASE = "9479d7d5354d914ad4ceff6c9940607654674113e1637a89b907801cd4bd2e30"


def fingerprint(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verify_metrics(v7, v8):
    if v8["counts"] != {"train": 15247, "validation": 3267}:
        raise ValueError("Unexpected V8 split sizes")
    for key in ("classes", "baseline"):
        if v8[key] != v7[key]:
            raise ValueError(f"Non-comparable V7 and V8 {key}")
    if v8["smoke"] or v8["config"]["release_sha256"] != RELEASE:
        raise ValueError("Invalid V8 release or smoke run")
    for key, value in v7["config"].items():
        if key not in {"release", "release_sha256"} and v8["config"][key] != value:
            raise ValueError(f"V8 changes the V7 configuration: {key}")
    if tuple(run["seed"] for run in v8["runs"]) != SEEDS or not v8["beats_baseline_all_seeds"]:
        raise ValueError("Unexpected seeds or majority baseline gate failed")


def verify_weights(folder, metrics):
    sys.path.insert(0, str(folder))
    from classifier import build_classifier

    torch.set_num_threads(2)
    model = build_classifier(len(metrics["classes"])).eval()
    for file in WEIGHTS:
        model.load_state_dict(torch.load(folder / file, map_location="cpu", weights_only=True), strict=True)
        with torch.inference_mode():
            logits = model(torch.zeros(1, 3, 224, 224))
        if logits.shape != (1, len(metrics["classes"])) or not torch.isfinite(logits).all():
            raise ValueError(f"Unexpected logits from {file}")


def macro_f1(run):
    return run["validation"]["macro avg"]["f1-score"]


def report(v7, v8, archive_hash):
    lines = [
        "# Benchmark AgroPilot V8",
        "",
        "MobileNetV3 Small, avec 15 247 images d’entraînement et 3 267 images de validation.",
        "Les deux versions partagent la même validation et le même protocole.",
        "",
        "| Graine | Meilleure époque V8 | F1 macro V7 | F1 macro V8 | Écart en points |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for old, new in zip(v7["runs"], v8["runs"], strict=True):
        delta = (macro_f1(new) - macro_f1(old)) * 100
        lines.append(f"| {new['seed']} | {new['best_epoch']} | {macro_f1(old):.2%} | {macro_f1(new):.2%} | {delta:+.2f} |")
    old, new = (metrics["mean_validation_macro_f1"] for metrics in (v7, v8))
    majority = v8["baseline"]["macro avg"]["f1-score"]
    lines.extend([
        "",
        f"F1 macro moyen de {new:.2%} en V8 et {old:.2%} en V7. "
        f"Écart de {(new - old) * 100:+.2f} points. La classe majoritaire obtient {majority:.2%}.",
        f"Écart type V8 de {v8['std_validation_macro_f1'] * 100:.2f} points.",
        "",
        "| Classe | Images validation | Rappel V7 moyen | Rappel V8 moyen | F1 V8 moyen |",
        "| --- | ---: | ---: | ---: | ---: |",
    ])
    for label in v8["classes"]:
        old_runs = [run["validation"][label] for run in v7["runs"]]
        new_runs = [run["validation"][label] for run in v8["runs"]]
        baseline_recall = mean(run["recall"] for run in old_runs)
        recall = mean(run["recall"] for run in new_runs)
        f1 = mean(run["f1-score"] for run in new_runs)
        lines.append(f"| `{label}` | {new_runs[0]['support']:.0f} | {baseline_recall:.2%} | {recall:.2%} | {f1:.2%} |")
    return "\n".join([
        *lines, "",
        "Les trois fichiers de poids ont été rechargés avec vérification stricte et produisent neuf logits finis.",
        "Le test public figé, la calibration et le rejet hors domaine restent réservés à la phase 4.",
        f"SHA-256 de l’archive téléchargée `{archive_hash}`.",
        "",
    ])


def install(archive, models):
    destination = models / "agropilot-phase3-v8"
    if destination.exists():
        raise FileExistsError(destination)
    v7_dir = models / "agropilot-phase3-v7"
    v7 = read_json(v7_dir / "metrics.json")
    with TemporaryDirectory(dir=models) as staging:
        folder = Path(staging) / destination.name
        folder.mkdir()
        with ZipFile(archive) as bundle:
            expected = {*CODE, *WEIGHTS, "metrics.json"}
            if len(bundle.namelist()) != len(expected) or set(bundle.namelist()) != expected or bundle.testzip():
                raise ValueError("Unexpected files or invalid archive")
            bundle.extractall(folder)
        v8 = read_json(folder / "metrics.json")
        verify_metrics(v7, v8)
        for name in CODE:
            if fingerprint(folder / name) != v8["sha256"][name]:
                raise ValueError(f"Incorrect fingerprint for {name}")
        for name in ("classifier.py", "train.py"):
            if fingerprint(folder / name) != fingerprint(v7_dir / name):
                raise ValueError(f"V8 runner differs from V7: {name}")
        verify_weights(folder, v8)
        summary = report(v7, v8, fingerprint(archive))
        (folder / "report.md").write_text(summary, encoding="utf-8")
        shutil.copy2(archive, folder / archive.name)
        folder.rename(destination)
    print(summary)
    print(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("models", type=Path)
    args = parser.parse_args()
    install(args.archive.resolve(), args.models.resolve())
