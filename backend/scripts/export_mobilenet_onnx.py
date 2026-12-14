"""Export the verified MobileNet checkpoint to a private ONNX file."""
import argparse
from hashlib import file_digest
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import onnx
import torch

from app.inference.mobilenet_candidate import MobileNetCandidate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        raise FileExistsError(output)
    candidate = MobileNetCandidate(str(args.checkpoint.resolve()))
    candidate._load_sync()
    torch.set_num_threads(1)
    with TemporaryDirectory(dir=output.parent) as directory:
        temporary = Path(directory) / "candidate.onnx"
        torch.onnx.export(
            candidate.model, torch.zeros((1, 3, 224, 224)), str(temporary),
            input_names=["image"], output_names=["logits"], opset_version=17,
            dynamo=False, external_data=False,
        )
        onnx.checker.check_model(str(temporary))
        temporary.rename(output)
    with output.open("rb") as stream:
        print(file_digest(stream, "sha256").hexdigest())


if __name__ == "__main__":
    main()
