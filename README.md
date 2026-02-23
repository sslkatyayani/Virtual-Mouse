# Virtual-Mouse

This Python project lets you control your mouse, keyboard, volume, brightness, and take screenshots using hand gestures detected through your webcam.
It combines MediaPipe, PyAutoGUI, Pycaw, and screen_brightness_control for a full gesture-based control experience.

## Features

-Move the mouse with your index finger.
-Left click by showing only the index finger.
-Right click by showing only the middle finger.
-Drag files or windows using a fist gesture.
-Scroll using a V-sign gesture.
-Adjust system volume and brightness using gestures.
-Take screenshots using 4 fingers.
-Real-time FPS display.
-Small resizable webcam preview window.

## Requirements

To run this project, you need the following:

- Python 3.7 or later
- MediaPipe
- OpenCV
- Pycaw
- PyAutoGUI
- screen-brightness-control

## Setup

1. *Install the required libraries*:
   bash
   pip install opencv-python mediapipe pyautogui pycaw comtypes screen-brightness-control
   

2. *Run the application*:
   bash
   python main.py

## How It Works

-Webcam Capture: The webcam captures your hand movements in real-time.
-Hand Tracking: MediaPipe detects and tracks hand landmarks (21 key points) to identify finger positions.
-Gesture Detection: The script interprets different finger combinations to detect gestures like click, drag, scroll, and screenshot.
-Mouse & System Control: Depending on the gesture, PyAutoGUI moves the mouse, clicks, scrolls, or takes screenshots, while Pycaw and screen_brightness_control adjust volume and brightness.
