# Project Report Outline

## Title
Face Identification and Its Application in Humanoid Robots

## Abstract
Humanoid robots are designed to interact with people in homes, offices, classrooms and public spaces, but most simple robots treat every person the same. This project gives a humanoid robot the ability to identify known people using a camera and computer vision. Face samples of enrolled persons are captured and used to train an LBPH (Local Binary Patterns Histograms) recogniser in OpenCV. During operation, the robot detects a face, identifies the person, greets them by name (optionally with text-to-speech), marks their attendance once per day, and raises an alert with a snapshot when an unknown person appears. The robot head also tracks the person's face using pan/tilt servo motors controlled by an Arduino, creating natural eye-contact behaviour. The system is a low-cost prototype that demonstrates personalised greeting, access security, human–robot interaction and automated attendance on a single platform.

**Keywords:** face identification, humanoid robot, OpenCV, LBPH, human–robot interaction, Arduino, servo control, attendance system.

## Chapters

1. **Introduction**
   - Motivation: robots that recognise people interact more naturally
   - Problem statement and objectives
   - Scope and limitations (prototype, small enrolled set, indoor lighting)
2. **Literature Survey**
   - Face detection methods (Haar cascade, HOG, deep learning detectors)
   - Face recognition methods (Eigenfaces, Fisherfaces, LBPH, deep embeddings)
   - Existing humanoid platforms and social robots
3. **System Design**
   - Overall architecture (camera → detection → recognition → actions)
   - Hardware design: camera, PC/Raspberry Pi, Arduino, pan/tilt servos
   - Software design: dataset capture, training, recognition, head tracking
   - Data flow and module diagram
4. **Implementation**
   - Dataset creation (`capture_dataset.py`)
   - Model training with LBPH (`train_model.py`)
   - Recognition, greeting, attendance and alerts (`recognize_and_greet.py`)
   - Head tracking angle mapping and serial protocol (`head_tracking.py`)
   - Arduino servo control with smooth motion (`head_servo.ino`)
5. **Results and Discussion**
   - Recognition accuracy vs. lighting, distance and number of samples
   - Response time / frame rate on PC vs. Raspberry Pi
   - Attendance and alert logs as evidence
   - Failure cases: similar faces, poor light, face turned away
6. **Applications**
   - Personalised greeting and assistance
   - Access control and security guarding
   - Automated attendance in classrooms/offices
   - Healthcare/elder-care companion robots
7. **Conclusion and Future Scope**
   - Summary of what was achieved
   - Deep-learning embeddings, emotion recognition, voice conversation,
     full-body integration, cloud dashboard
8. **References**
   - OpenCV documentation, LBPH original paper (Ahonen et al.),
     Arduino Servo library reference, humanoid robotics texts

## Viva Questions & Answers

1. **What is the difference between face detection and face identification?**
   Detection only finds *where* a face is in an image; identification decides *whose* face it is by comparing it with enrolled faces. This project uses a Haar cascade for detection and LBPH for identification.

2. **Why did you choose LBPH over Eigenfaces/Fisherfaces?**
   LBPH works on local texture patterns, so it is more robust to lighting changes than Eigenfaces, needs no large dataset, and runs fast on low-cost hardware like a Raspberry Pi.

3. **How does LBPH recognition work?**
   Each pixel is compared with its neighbours to form a binary pattern; histograms of these patterns over grid regions form a feature vector. A new face is matched to the enrolled face with the smallest histogram distance.

4. **What does the confidence value in OpenCV LBPH mean?**
   It is a distance, not a percentage — lower means a better match. We use a threshold (default 70); above it, the person is treated as unknown.

5. **How does the robot head track a face?**
   The face centre's position in the frame is mapped linearly to pan (45–135°) and tilt (60–120°) servo angles, sent to the Arduino over serial as `pan,tilt`. The Arduino moves the servos one degree at a time for smooth motion.

6. **Why use an Arduino when a PC/Raspberry Pi is already present?**
   The PC handles heavy vision processing; the Arduino gives simple, reliable real-time servo control and keeps motor timing independent of the vision workload.

7. **How is attendance prevented from being marked multiple times?**
   Before writing, the program checks today's entries in the attendance CSV; a person is added only if no row exists for that name and date.

8. **What happens when an unknown person appears?**
   The face is labelled "Unknown", an alert is written to the log, and a snapshot is saved — throttled to once every 10 seconds to avoid flooding the disk.

9. **What are the privacy concerns in this project?**
   Face data is biometric data. We enrol only people who consent, store data locally, and a person's samples can be deleted on request. The system should not be used for covert surveillance.

10. **How would you improve accuracy in a real product?**
    Replace LBPH with deep-learning face embeddings (e.g. FaceNet/ArcFace), use a better camera and lighting, enrol more varied samples per person, and add liveness detection to prevent photo spoofing.
