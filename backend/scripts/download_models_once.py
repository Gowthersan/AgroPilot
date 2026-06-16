from __future__ import annotations

import kagglehub


def main() -> None:
    path = kagglehub.model_download(
        "google/cropnet/tensorFlow2/classifier-cassava-disease-v1"
    )
    print("Path to model files:", path)
    print("Copy the downloaded files into app/models/models-ml/01-cropnet-cassava")


if __name__ == "__main__":
    main()
