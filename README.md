# Face Identification and Its Application in Humanoid Robots

A major project that identifies known people from a camera feed and uses that identity to make a humanoid robot behave like it *knows* you — greeting you by name, tracking your face with its head, marking attendance, and raising an alert for unknown visitors.

This project grows out of my earlier face-recognition security system and my industrial training work on face-identification software for a humanoid robot.

## Why face identification on a humanoid robot?

A humanoid robot is meant to interact with people face-to-face. If it cannot tell one person from another, every interaction starts from zero. Face identification gives the robot a simple form of social memory:

- **Personalised greeting** — the robot recognises a known person and greets them by name ("Good morning, Tanmay"), optionally speaking it aloud with text-to-speech.
- **Access & security** — only enrolled faces are treated as authorised; an unknown face triggers an alert log entry and a saved snapshot, like a guard robot at an entrance.
- **Human–robot interaction (HRI)** — the robot's head follows the person's face using pan/tilt servos, so it appears to maintain eye contact while talking.
- **Attendance** — the first time a known person is recognised each day, an entry is written to an attendance CSV — useful in classrooms, labs and offices.

## Architecture

```
                +----------------------+
                |   Camera (webcam)    |
                +----------+-----------+
                           | frames
                           v
                +----------------------+
                |  Face detection      |
                |  (Haar cascade)      |
                +----------+-----------+
                           | face crop (grayscale)
                           v
                +----------------------+
                |  LBPH recogniser     |
                |  (trained model)     |
                +-----+----------+-----+
                      |          |
              known   |          |  unknown
                      v          v
        +-------------------+  +----------------------+
        | Greet by name     |  | Alert log + snapshot |
        | (print / TTS)     |  +----------------------+
        | Mark attendance   |
        | (CSV, once/day)   |
        +-------------------+

        Face centre (x, y)
                |
                v
        +-------------------+      serial "pan,tilt"     +------------------+
        | Head tracking     | -------------------------> | Arduino + 2      |
        | angle mapping     |                            | servos (pan/tilt)|
        +-------------------+                            +------------------+
```

## Hardware

| Component | Purpose | Notes |
|---|---|---|
| Webcam / camera module | Capture faces | Any USB webcam works; Pi Camera on Raspberry Pi |
| PC or Raspberry Pi | Runs detection + recognition | Pi 4 or better recommended for real-time use |
| Arduino Uno (or similar) | Drives head servos | Receives `pan,tilt` angles over serial |
| 2 × servo motors (SG90/MG996R) | Pan (left–right) and tilt (up–down) head movement | MG996R for a heavier head |
| Servo bracket / pan-tilt mount | Holds camera or robot head | 3D-printed or ready-made |
| 5V power supply | Servo power | Power servos separately, common ground with Arduino |

> The software also runs **without any robot hardware** — head tracking falls back to a simulation mode that just prints the angles it would send.

## Software stack

- **Python 3** — main application
- **OpenCV (opencv-contrib-python)** — Haar-cascade face detection + LBPH face recogniser
- **NumPy** — image/array handling
- **pyttsx3** *(optional)* — offline text-to-speech for spoken greetings
- **pyserial** *(optional)* — serial link to the Arduino
- **Arduino C++** — servo control sketch

## Project structure

```
humanoid-face-identification/
├── README.md
├── requirements.txt
├── src/
│   ├── capture_dataset.py      # Step 1: collect face samples per person
│   ├── train_model.py          # Step 2: train the LBPH recogniser
│   ├── recognize_and_greet.py  # Step 3: recognise, greet, attendance, alerts
│   └── head_tracking.py        # Face centre -> pan/tilt servo angles
├── arduino/
│   └── head_servo.ino          # Receives "pan,tilt", drives 2 servos
└── docs/
    └── project-report-outline.md
```

## How to run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Capture face samples for each person (run once per person)
python src/capture_dataset.py --name Tanmay --samples 100

# 3. Train the model
python src/train_model.py

# 4. Run recognition + greeting + attendance
python src/recognize_and_greet.py

# Optional: head tracking (simulation if no Arduino connected)
python src/head_tracking.py                 # auto-detect / simulate
python src/head_tracking.py --port COM3     # Windows
python src/head_tracking.py --port /dev/ttyUSB0   # Linux / Raspberry Pi
```

For the robot head, upload `arduino/head_servo.ino` to the Arduino first (pan servo on pin 9, tilt servo on pin 10), then run `head_tracking.py` with the Arduino's serial port.

Outputs are written next to the project:

- `attendance/attendance.csv` — `date,time,name` rows, one per person per day
- `alerts/alerts.log` + `alerts/unknown_*.jpg` — unknown-person alerts with snapshots

## Honest limitations

- **LBPH is demo-grade.** It works well for a small set of enrolled people in similar lighting, but it is not as accurate as modern deep-learning embeddings (e.g. FaceNet/ArcFace). Treat this as a learning/prototype system, not a production security product.
- **Consent & privacy:** only enrol people who have agreed to be in the dataset, store face data locally, and delete a person's samples when they ask. Face data is biometric data — handle it with care.
- Recognition quality depends on lighting, camera angle and how many varied samples were captured.

## Future scope

- Replace LBPH with deep-learning face embeddings for higher accuracy
- Emotion/expression recognition so the robot can respond to mood
- Voice conversation combined with identity (remember past chats per person)
- Full-body humanoid integration: gesture, navigation to the person, object handover
- Cloud dashboard for attendance and security alerts

## Author

**Tanmay Singh** — Trainee Engineer, Software Development @ BEL
LinkedIn: https://www.linkedin.com/in/tanmay-singh-b7819625a
