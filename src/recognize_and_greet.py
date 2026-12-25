"""Step 3: Recognise faces, greet by name, mark attendance, alert on unknown.

Usage:
    python src/recognize_and_greet.py
    python src/recognize_and_greet.py --threshold 70 --no-speech

Behaviour:
- Known person  -> greeted by name (printed, and spoken if pyttsx3 is
  installed); attendance marked once per day in attendance/attendance.csv.
- Unknown person -> alert written to alerts/alerts.log with a snapshot
  saved as alerts/unknown_<timestamp>.jpg (throttled to one per 10 s).

LBPH confidence is a distance: lower = better match. Faces with a
distance above --threshold are treated as unknown. LBPH is demo-grade;
see README limitations. Only enrol people who gave consent.
"""

import argparse
import csv
import os
import sys
import time
from datetime import datetime

import cv2

try:
    import pyttsx3
except ImportError:  # optional dependency
    pyttsx3 = None

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "model", "trainer.yml")
LABELS_PATH = os.path.join(BASE_DIR, "model", "labels.txt")
ATTENDANCE_PATH = os.path.join(BASE_DIR, "attendance", "attendance.csv")
ALERTS_DIR = os.path.join(BASE_DIR, "alerts")
ALERT_LOG = os.path.join(ALERTS_DIR, "alerts.log")
FACE_SIZE = (200, 200)
ALERT_INTERVAL_SECONDS = 10
GREET_INTERVAL_SECONDS = 30  # don't re-greet the same person constantly


def load_labels():
    if not os.path.exists(MODEL_PATH) or not os.path.exists(LABELS_PATH):
        sys.exit("Model not found. Run capture_dataset.py and train_model.py first.")
    with open(LABELS_PATH, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def greeting_for_hour(hour):
    if hour < 12:
        return "Good morning"
    if hour < 17:
        return "Good afternoon"
    return "Good evening"


class Speaker:
    """Optional text-to-speech; silently disabled if pyttsx3 is missing."""

    def __init__(self, enabled=True):
        self.engine = None
        if enabled and pyttsx3 is not None:
            try:
                self.engine = pyttsx3.init()
            except Exception:
                self.engine = None

    def say(self, text):
        print(f"[robot] {text}")
        if self.engine is not None:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception:
                self.engine = None


def already_marked_today(name, today, attendance_path=ATTENDANCE_PATH):
    if not os.path.exists(attendance_path):
        return False
    with open(attendance_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("date") == today and row.get("name") == name:
                return True
    return False


def mark_attendance(name, now=None, attendance_path=ATTENDANCE_PATH):
    """Mark attendance once per person per day. Returns True if a row was added."""
    now = now or datetime.now()
    today = now.strftime("%Y-%m-%d")
    if already_marked_today(name, today, attendance_path):
        return False
    os.makedirs(os.path.dirname(attendance_path), exist_ok=True)
    write_header = not os.path.exists(attendance_path)
    with open(attendance_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["date", "time", "name"])
        writer.writerow([today, now.strftime("%H:%M:%S"), name])
    return True


def log_unknown_alert(frame):
    os.makedirs(ALERTS_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    snapshot = os.path.join(ALERTS_DIR, f"unknown_{stamp}.jpg")
    cv2.imwrite(snapshot, frame)
    with open(ALERT_LOG, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()} unknown person, snapshot: {snapshot}\n")
    print(f"[alert] Unknown person detected. Snapshot: {snapshot}")


def main():
    parser = argparse.ArgumentParser(description="Recognise and greet people.")
    parser.add_argument("--threshold", type=float, default=70.0,
                        help="Max LBPH distance to accept a match (lower = stricter)")
    parser.add_argument("--no-speech", action="store_true",
                        help="Disable text-to-speech greetings")
    args = parser.parse_args()

    names = load_labels()
    recogniser = cv2.face.LBPHFaceRecognizer_create()
    recogniser.read(MODEL_PATH)
    cascade = cv2.CascadeClassifier(
        os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
    )
    speaker = Speaker(enabled=not args.no_speech)

    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        sys.exit("Could not open webcam (index 0).")

    print("Robot is watching. Press 'q' to quit.")
    last_greeted = {}
    last_alert = 0.0

    while True:
        ok, frame = camera.read()
        if not ok:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5)

        for x, y, w, h in faces:
            face = cv2.resize(gray[y : y + h, x : x + w], FACE_SIZE)
            label, distance = recogniser.predict(face)
            now = time.time()

            if distance <= args.threshold and label < len(names):
                name = names[label]
                colour, text = (0, 255, 0), f"{name} ({distance:.0f})"
                if now - last_greeted.get(name, 0) > GREET_INTERVAL_SECONDS:
                    last_greeted[name] = now
                    speaker.say(f"{greeting_for_hour(datetime.now().hour)}, {name}!")
                    if mark_attendance(name):
                        print(f"[attendance] Marked {name} present.")
            else:
                colour, text = (0, 0, 255), f"Unknown ({distance:.0f})"
                if now - last_alert > ALERT_INTERVAL_SECONDS:
                    last_alert = now
                    log_unknown_alert(frame)

            cv2.rectangle(frame, (x, y), (x + w, y + h), colour, 2)
            cv2.putText(frame, text, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, colour, 2)

        cv2.imshow("Humanoid face identification - press q to quit", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
