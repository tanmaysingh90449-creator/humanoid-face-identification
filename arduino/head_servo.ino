/*
 * Head servo controller for the humanoid face-identification project.
 *
 * Receives one line over serial in the form "pan,tilt" (e.g. "90,90")
 * from src/head_tracking.py and moves two servos smoothly towards the
 * target angles instead of jumping, so the robot head turns naturally.
 *
 * Wiring:
 *   Pan servo  signal -> pin 9   (left-right)
 *   Tilt servo signal -> pin 10  (up-down)
 *   Servo power: external 5V supply recommended; common ground with Arduino.
 *
 * Safe ranges (must match head_tracking.py):
 *   Pan  45..135 degrees, Tilt 60..120 degrees, centre 90/90.
 */

#include <Servo.h>

Servo panServo;
Servo tiltServo;

const int PAN_PIN = 9;
const int TILT_PIN = 10;
const int PAN_MIN = 45, PAN_MAX = 135;
const int TILT_MIN = 60, TILT_MAX = 120;

int currentPan = 90, currentTilt = 90;
int targetPan = 90, targetTilt = 90;

void setup() {
  Serial.begin(9600);
  panServo.attach(PAN_PIN);
  tiltServo.attach(TILT_PIN);
  panServo.write(currentPan);
  tiltServo.write(currentTilt);
}

void loop() {
  // Read a full "pan,tilt" line when available.
  if (Serial.available() > 0) {
    String line = Serial.readStringUntil('\n');
    int comma = line.indexOf(',');
    if (comma > 0) {
      int pan = line.substring(0, comma).toInt();
      int tilt = line.substring(comma + 1).toInt();
      targetPan = constrain(pan, PAN_MIN, PAN_MAX);
      targetTilt = constrain(tilt, TILT_MIN, TILT_MAX);
    }
  }

  // Move one degree per step towards the target for smooth motion.
  if (currentPan < targetPan) currentPan++;
  else if (currentPan > targetPan) currentPan--;

  if (currentTilt < targetTilt) currentTilt++;
  else if (currentTilt > targetTilt) currentTilt--;

  panServo.write(currentPan);
  tiltServo.write(currentTilt);
  delay(15);
}
