"""Step 2: Train the LBPH face recogniser from dataset/<name>/*.jpg.

Usage:
    python src/train_model.py

Saves model/trainer.yml and model/labels.txt (one name per line,
line number = label id used by the recogniser).
"""

import os
import sys

import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
MODEL_DIR = os.path.join(BASE_DIR, "model")


def load_dataset():
    if not os.path.isdir(DATASET_DIR):
        sys.exit("No dataset/ folder found. Run capture_dataset.py first.")
    names = sorted(
        d for d in os.listdir(DATASET_DIR) if os.path.isdir(os.path.join(DATASET_DIR, d))
    )
    if not names:
        sys.exit("dataset/ is empty. Run capture_dataset.py first.")

    faces, labels = [], []
    for label, name in enumerate(names):
        person_dir = os.path.join(DATASET_DIR, name)
        images = [f for f in sorted(os.listdir(person_dir)) if f.endswith(".jpg")]
        if not images:
            print(f"Warning: no samples for '{name}', skipping.")
            continue
        for image_name in images:
            image = cv2.imread(
                os.path.join(person_dir, image_name), cv2.IMREAD_GRAYSCALE
            )
            if image is not None:
                faces.append(image)
                labels.append(label)
        print(f"{name}: {len(images)} samples (label {label})")
    return names, faces, labels


def main():
    names, faces, labels = load_dataset()
    if not faces:
        sys.exit("No usable face samples found.")

    recogniser = cv2.face.LBPHFaceRecognizer_create()
    recogniser.train(faces, np.array(labels))

    os.makedirs(MODEL_DIR, exist_ok=True)
    model_path = os.path.join(MODEL_DIR, "trainer.yml")
    recogniser.write(model_path)
    with open(os.path.join(MODEL_DIR, "labels.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(names) + "\n")

    print(f"Trained on {len(faces)} samples, {len(names)} people.")
    print(f"Model saved to {model_path}")


if __name__ == "__main__":
    main()
