import os
from huggingface_hub import snapshot_download

def download_dataset():
    print("Downloading PlantVillage dataset sample from Hugging Face...")
    # This repo contains the PlantVillage dataset in image folder format
    repo_id = "ds-vrtcl/PlantVillage-Dataset"
    local_dir = "data/plantvillage"

    try:
        snapshot_download(
            repo_id=repo_id,
            repo_type="dataset",
            local_dir=local_dir,
            # We download a subset to save time and space
            allow_patterns=["Apple*/*", "Corn*/*", "Potato*/*", "Tomato*/*", "Peach*/*", "Pepper*/*", "Grape*/*"]
        )
        print(f"Dataset downloaded to {local_dir}")
    except Exception as e:
        print(f"Failed to download dataset: {e}")

if __name__ == "__main__":
    download_dataset()
