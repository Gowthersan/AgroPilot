"""Download maize PlantVillage assets at a fixed revision and verify every blob."""

import hashlib
import io
import json
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import quote

import requests
from PIL import Image

REVISION = "7f7ecc7e1eaca78107e3affe7cb5abd9427e139a"
BASE = "https://api.github.com/repos/spMohanty/PlantVillage-Dataset/git/trees/"
RAW = f"https://raw.githubusercontent.com/spMohanty/PlantVillage-Dataset/{REVISION}/"
DEST = Path(__file__).resolve().parents[2] / "datasets/maize-sources/plantvillage"
CLONE = DEST.parent / "plantvillage-git"
LICENSE = "CC-BY-SA-3.0"
LOCAL = threading.local()


def fetch(url):
    if not hasattr(LOCAL, "session"):
        LOCAL.session = requests.Session()
    for attempt in range(6):
        try:
            response = LOCAL.session.get(url, timeout=60)
            response.raise_for_status()
            return response.content
        except requests.RequestException:
            if attempt == 5:
                raise
            time.sleep(2 ** attempt)


def tree(sha):
    data = json.loads(fetch(BASE + sha))
    if data.get("truncated"):
        raise RuntimeError(f"Truncated Git tree: {sha}")
    return data["tree"]


def find(entries, name):
    return next(entry for entry in entries if entry["path"] == name)


def source_entries():
    if shutil.which("git"):
        prepare_git_checkout()
    if (CLONE / ".git").is_dir():
        return git_source_entries()
    root = tree(REVISION)
    raw = tree(find(root, "raw")["sha"])
    images = []
    for variant in raw:
        for group in tree(variant["sha"]):
            if not group["path"].startswith("Corn_(maize)___"):
                continue
            prefix = f'raw/{variant["path"]}/{group["path"]}/'
            images.extend({**item, "source_path": prefix + item["path"]}
                          for item in tree(group["sha"]) if item["type"] == "blob")
    metadata = [{**find(root, name), "source_path": name}
                for name in ("README.md", "README_HF.md", "CITATION.cff", "leaf-map.json")]
    grouping = tree(find(root, "leaf_grouping")["sha"])
    metadata.append({**find(grouping, "leaf-map.json"), "source_path": "leaf_grouping/leaf-map.json"})
    return images, metadata


def prepare_git_checkout():
    CLONE.parent.mkdir(parents=True, exist_ok=True)
    repository = "https://github.com/spMohanty/PlantVillage-Dataset"
    options = ["git", "-c", "http.version=HTTP/1.1", "-c", "http.lowSpeedLimit=1000",
               "-c", "http.lowSpeedTime=60"]
    if not (CLONE / ".git").is_dir():
        subprocess.run(options + ["clone", "--depth=1", "--filter=blob:none", "--sparse",
                                  "--no-checkout", repository, str(CLONE)], check=True)
    command = options + ["-C", str(CLONE)]
    revision = subprocess.check_output(command + ["rev-parse", "HEAD"], text=True).strip()
    if revision != REVISION:
        subprocess.run(command + ["fetch", "--depth=1", "origin", REVISION], check=True)
    paths = subprocess.check_output(command + ["ls-tree", "-r", "--name-only", REVISION], text=True)
    folders = sorted({"/".join(path.split("/")[:3]) for path in paths.splitlines()
                      if len(path.split("/")) == 4 and path.startswith("raw/")
                      and path.split("/")[2].startswith("Corn_(maize)___")})
    if len(folders) != 12:
        raise ValueError("Expected four maize classes in three variants")
    subprocess.run(command + ["sparse-checkout", "set", "--cone", *folders, "leaf_grouping"], check=True)
    subprocess.run(command + ["checkout", "--detach", REVISION], check=True)


def git_source_entries():
    revision = subprocess.check_output(["git", "-C", str(CLONE), "rev-parse", "HEAD"], text=True).strip()
    if revision != REVISION:
        raise ValueError(f"Unexpected source revision: {revision}")
    output = subprocess.check_output(["git", "-C", str(CLONE), "ls-tree", "-rz", "HEAD"])
    images, metadata = [], []
    names = {"README.md", "README_HF.md", "CITATION.cff", "leaf-map.json", "leaf_grouping/leaf-map.json"}
    for row in output.split(b"\0"):
        if not row:
            continue
        info, raw_path = row.split(b"\t", 1)
        path = raw_path.decode("utf-8")
        parts = path.split("/")
        is_image = len(parts) == 4 and parts[0] == "raw" and parts[1] in {"color", "grayscale", "segmented"} and parts[2].startswith("Corn_(maize)___")
        if not is_image and path not in names:
            continue
        _, kind, sha = info.decode("ascii").split()
        if kind != "blob":
            raise ValueError(f"Unexpected object type: {path}")
        source_file = CLONE / path
        if not source_file.is_file():
            raise ValueError(f"Missing sparse checkout file: {path}")
        size = source_file.stat().st_size
        if path in names:
            size = int(subprocess.check_output(["git", "-C", str(CLONE), "cat-file", "-s", sha]))
        entry = {"source_path": path, "sha": sha, "size": size}
        (images if is_image else metadata).append(entry)
    if len(metadata) != len(names):
        raise ValueError("Missing source metadata")
    return images, metadata


def check(content, entry):
    header = f'blob {len(content)}\0'.encode()
    return len(content) == entry["size"] and hashlib.sha1(header + content).hexdigest() == entry["sha"]


def download(entry):
    path = DEST / entry["source_path"]
    content = path.read_bytes() if path.exists() else b""
    if not check(content, entry):
        cloned = CLONE / entry["source_path"]
        content = cloned.read_bytes() if cloned.is_file() else fetch(RAW + quote(entry["source_path"], safe="/"))
        if not check(content, entry) and (CLONE / ".git").is_dir():
            content = subprocess.check_output(["git", "-C", str(CLONE), "cat-file", "blob", entry["sha"]])
        if not check(content, entry):
            raise ValueError(f'Blob mismatch: {entry["source_path"]}')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    record = {"path": entry["source_path"], "source_path": entry["source_path"],
              "git_blob_sha": entry["sha"], "sha256": hashlib.sha256(content).hexdigest(),
              "size_bytes": len(content), "source_revision": REVISION, "license": LICENSE,
              "source_url": RAW + quote(entry["source_path"], safe="/")}
    if entry["source_path"].startswith("raw/"):
        with Image.open(io.BytesIO(content)) as image:
            image.verify()
            record["dimensions"] = list(image.size)
        _, variant, label, filename = entry["source_path"].split("/", 3)
        record.update(variant=variant, source_label=label, filename=filename)
    return record


def main():
    images, metadata = source_entries()
    print(f"Expected {len(images)} images and {len(metadata)} metadata files", flush=True)
    records, failures = [], []
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = {pool.submit(download, item): item for item in images + metadata}
        for number, future in enumerate(as_completed(futures), 1):
            try:
                records.append(future.result())
            except Exception as error:
                failures.append({"path": futures[future]["source_path"], "error": str(error)})
            if number % 250 == 0:
                print(f"Processed {number}/{len(futures)}; failures {len(failures)}", flush=True)
    for record in records:
        if "filename" in record:
            record["leaf_id"] = None
    inventory = {"source": "https://github.com/spMohanty/PlantVillage-Dataset",
                 "revision": REVISION, "license": LICENSE, "expected_images": len(images),
                 "failures": failures,
                 "leaf_id_note": "Source leaf-map does not provide verified maize group identifiers.",
                 "metadata": sorted((r for r in records if "variant" not in r), key=lambda r: r["path"]),
                 "records": sorted((r for r in records if "variant" in r), key=lambda r: r["path"])}
    (DEST / "inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Finished: {len(records)} verified files, {len(failures)} failures", flush=True)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
