import os
import json
import numpy as np
from PIL import Image

def generate_dummy_dataset():
    labels_path = "config/class_labels.json"
    if not os.path.exists(labels_path):
        print("Class labels not found!")
        return

    with open(labels_path) as f:
        labels = json.load(f)

    base_dir = "data/plantvillage"
    os.makedirs(base_dir, exist_ok=True)

    print("Generating synthetic dataset for testing/training...")
    for idx, class_name in labels.items():
        class_dir = os.path.join(base_dir, class_name)
        os.makedirs(class_dir, exist_ok=True)

        # Create 3 dummy images per class
        for i in range(3):
            img_array = np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8)
            img = Image.fromarray(img_array)
            img.save(os.path.join(class_dir, f"img_{i}.jpg"))

    print(f"Generated dummy dataset with {len(labels)} classes in {base_dir}")

if __name__ == "__main__":
    generate_dummy_dataset()
