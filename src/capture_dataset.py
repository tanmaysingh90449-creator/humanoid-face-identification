"""Step 1: Capture face samples for one person.

Usage:
    python src/capture_dataset.py --name Tanmay --samples 100

Saves 200x200 grayscale face crops to dataset/<name>/.
Only enrol people who have given consent to be in the dataset.
"""

import argparse
import os
import sys

import cv2

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
FACE_SIZE = (200, 200)


def load_cascade():
    cascade_path = os.path.join(
        cv2.data.haarcascades, "haarcascade_frontalface_default.xml"
    )
    cascade = cv2.CascadeClassifier(cascade_path)
    if cascade.empty():
        sys.exit("Could not load Haar cascade from OpenCV data folder.")
    return cascade


def main():
    parser = argparse.ArgumentParser(description="Capture face samples.")
    parser.add_argument("--name", required=True, help="Person's name (folder name)")
    parser.add_argument("--samples", type=int, default=100, help="Samples to capture")
    args = parser.parse_args()

    person_dir = os.path.join(DATASET_DIR, args.name)
    os.makedirs(person_dir, exist_ok=True)
    existing = len([f for f in os.listdir(person_dir) if f.endswith(".jpg")])

    cascade = load_cascade()
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        sys.exit("Could not open webcam (index 0).")

    print(f"Capturing {args.samples} samples for '{args.name}'.")
    print("Look at the camera, move your head slightly. Press 'q' to stop early.")

    count = 0
    while count < args.samples:
        ok, frame = camera.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5)
        for x, y, w, h in faces:
            face = cv2.resize(gray[y : y + h, x : x + w], FACE_SIZE)
            count += 1
            path = os.path.join(person_dir, f"{existing + count:04d}.jpg")
            cv2.imwrite(path, face)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(
                frame,
                f"{args.name}: {count}/{args.samples}",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )
            break  # one face per frame keeps samples clean
        cv2.imshow("Capture dataset - press q to quit", frame)
        if cv2.waitKey(50) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()
    print(f"Saved {count} samples to {person_dir}")


if __name__ == "__main__":
    main()
