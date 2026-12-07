"""Package a local release for later transfer; never upload or choose a license."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import zipfile


def digest(path):
    result = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def package(root):
    destination = root.with_suffix(root.suffix + ".zip")
    temporary = destination.with_suffix(".zip.building")
    if destination.exists() or temporary.exists():
        raise FileExistsError("Archive already exists; no overwrite")
    release = json.loads((root / "release.json").read_text(encoding="utf-8"))
    expected = dict(release["files_sha256"])
    with (root / "manifest.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            row = json.loads(line)
            expected[row["image"]] = row["image_sha256"]
    expected["release.json"] = digest(root / "release.json")
    with zipfile.ZipFile(temporary, "x", compression=zipfile.ZIP_STORED, allowZip64=True) as archive:
        for relative, checksum in sorted(expected.items()):
            path = (root / relative).resolve()
            if not path.is_relative_to(root) or not path.is_file() or digest(path) != checksum:
                raise ValueError(f"Unsafe or changed release file: {relative}")
            archive.write(path, relative)
    with zipfile.ZipFile(temporary) as archive:
        if archive.testzip() is not None or set(archive.namelist()) != set(expected):
            raise ValueError("Archive integrity check failed")
    temporary.rename(destination)
    checksum = digest(destination)
    destination.with_suffix(".zip.sha256").write_text(f"{checksum}  {destination.name}\n", encoding="utf-8")
    print(json.dumps({"archive": str(destination), "files": len(expected), "sha256": checksum,
                      "bytes": destination.stat().st_size}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    package(parser.parse_args().release.resolve())
