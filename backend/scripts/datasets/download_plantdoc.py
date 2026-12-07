"""Retrieve every maize image at a pinned PlantDoc revision, preserving provenance."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1, sha256
from io import BytesIO
import json
from pathlib import Path
import time
from urllib.parse import quote
from urllib.request import urlopen

from PIL import Image

ROOT = Path(__file__).resolve().parents[2] / "datasets/maize-sources/plantdoc"
REPOSITORY = "pratikkayal/PlantDoc-Dataset"
REVISION = "5467f6012d78d1c446145d5f582da6096f852ae8"


def request(url):
    for attempt in range(5):
        try:
            with urlopen(url, timeout=60) as response:
                return response.read()
        except Exception:
            if attempt == 4:
                raise
            time.sleep(2 ** attempt)


def fetch_image(entry):
    relative = entry["path"]
    url = f"https://raw.githubusercontent.com/{REPOSITORY}/{REVISION}/{quote(relative)}"
    destination = ROOT / "images" / (entry["sha"] + ".jpg")
    data = destination.read_bytes() if destination.exists() else request(url)
    expected = sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if expected != entry["sha"]:
        data = request(url)
        expected = sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
        if expected != entry["sha"]:
            raise ValueError(f"Git blob integrity mismatch: {relative}")
    with Image.open(BytesIO(data)) as picture:
        picture.load()
        width, height = picture.size
    destination.write_bytes(data)
    return {
        "path": destination.relative_to(ROOT).as_posix(),
        "source_path": relative,
        "source_url": url,
        "source_revision": REVISION,
        "git_blob_sha": entry["sha"],
        "sha256": sha256(data).hexdigest(),
        "bytes": len(data), "width": width, "height": height,
        "source_label": relative.split("/")[1],
        "source_split": relative.split("/")[0],
        "license": "CC BY 4.0",
    }


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "images").mkdir(exist_ok=True)
    tree = json.loads(request(f"https://api.github.com/repos/{REPOSITORY}/git/trees/{REVISION}?recursive=1"))
    if tree.get("truncated"):
        raise ValueError("Truncated repository tree")
    selected = [item for item in tree["tree"] if item["type"] == "blob"
                and len(item["path"].split("/")) == 3
                and item["path"].split("/")[1].startswith("Corn ")]
    if not selected:
        raise ValueError("No maize images found")
    print(f"Downloading {len(selected)} PlantDoc maize files", flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        records = list(pool.map(fetch_image, selected))
    for filename in ("README.md", "LICENSE.txt"):
        data = request(f"https://raw.githubusercontent.com/{REPOSITORY}/{REVISION}/{filename}")
        (ROOT / filename).write_bytes(data)
    (ROOT / "inventory.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    print(f"Verified {len(records)} files at {REVISION}", flush=True)


if __name__ == "__main__":
    main()
