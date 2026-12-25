"""Head tracking: face centre -> pan/tilt servo angles for the robot head.

Usage:
    python src/head_tracking.py                    # simulation (prints angles)
    python src/head_tracking.py --port COM3        # Arduino on Windows
    python src/head_tracking.py --port /dev/ttyUSB0  # Arduino on Linux/Pi

The face centre in the camera frame is mapped linearly to servo angles:
- face at frame centre  -> pan 90, tilt 90 (looking straight ahead)
- face at left edge     -> pan 45 ; right edge -> pan 135
- face at top edge      -> tilt 60 ; bottom edge -> tilt 120

Angles are sent to the Arduino as one line: "pan,tilt\\n" (see
arduino/head_servo.ino). If no serial port is given or pyserial/the port
is unavailable, the module runs in simulation mode and just prints angles.
"""

import argparse
import os
import sys

import cv2

try:
    import serial
except ImportError:  # optional dependency
    serial = None

PAN_MIN, PAN_MAX = 45, 135
TILT_MIN, TILT_MAX = 60, 120


def clamp(value, low, high):
    return max(low, min(high, value))


def face_centre_to_angles(cx, cy, frame_width, frame_height):
    """Map a face centre (cx, cy) in pixels to (pan, tilt) servo angles."""
    if frame_width <= 0 or frame_height <= 0:
        raise ValueError("Frame dimensions must be positive.")
    pan = PAN_MIN + (cx / frame_width) * (PAN_MAX - PAN_MIN)
    tilt = TILT_MIN + (cy / frame_height) * (TILT_MAX - TILT_MIN)
    return round(clamp(pan, PAN_MIN, PAN_MAX)), round(clamp(tilt, TILT_MIN, TILT_MAX))


class HeadController:
    """Sends angles to Arduino over serial, or simulates when unavailable."""

    def __init__(self, port=None, baud=9600):
        self.connection = None
        if port and serial is not None:
            try:
                self.connection = serial.Serial(port, baud, timeout=1)
                print(f"Connected to Arduino on {port} @ {baud} baud.")
            except Exception as exc:
                print(f"Could not open {port} ({exc}). Running in simulation mode.")
        elif port and serial is None:
            print("pyserial not installed. Running in simulation mode.")
        else:
            print("No serial port given. Running in simulation mode.")

    def move(self, pan, tilt):
        command = f"{pan},{tilt}\n"
        if self.connection is not None:
            self.connection.write(command.encode("ascii"))
        else:
            print(f"[simulate] pan={pan} tilt={tilt}")

    def close(self):
        if self.connection is not None:
            self.connection.close()


def main():
    parser = argparse.ArgumentParser(description="Track a face with robot head servos.")
    parser.add_argument("--port", default=None,
                        help="Arduino serial port, e.g. COM3 or /dev/ttyUSB0")
    args = parser.parse_args()

    cascade = cv2.CascadeClassifier(
        os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
    )
    head = HeadController(port=args.port)
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        sys.exit("Could not open webcam (index 0).")

    print("Tracking face. Press 'q' to quit.")
    last_angles = None
    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                break
            height, width = frame.shape[:2]
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5)
            if len(faces) > 0:
                # Track the largest face (closest person).
                x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
                cx, cy = x + w // 2, y + h // 2
                pan, tilt = face_centre_to_angles(cx, cy, width, height)
                if (pan, tilt) != last_angles:
                    head.move(pan, tilt)
                    last_angles = (pan, tilt)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                cv2.circle(frame, (cx, cy), 4, (0, 0, 255), -1)
                cv2.putText(frame, f"pan={pan} tilt={tilt}", (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            cv2.imshow("Head tracking - press q to quit", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()
        head.close()


if __name__ == "__main__":
    main()
