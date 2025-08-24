# Air Draw – Real‑time Finger Drawing (OpenCV + MediaPipe)

Draw in the air using just your index finger and a webcam. The app tracks your fingertip in real time and paints on a transparent canvas over your camera feed.

## Features
- Robust hand tracking with **MediaPipe Hands**
- Draw with your **index finger**
- Toggle drawing, change **color**/**thickness**
- **Clear** canvas, **save** transparent PNGs
- Simple, dependency‑light code (single `app.py`)

## Controls
- **Q** – Quit
- **C** – Clear canvas
- **S** – Save drawing (to `saved_drawings/`)
- **D** – Toggle drawing ON/OFF
- **1–9** – Brush thickness
- **R/G/B/Y/W** – Brush color (Red/Green/Blue/Yellow/White)

## Requirements
- Python 3.9+ recommended
- A working webcam

Install dependencies:
```bash
pip install -r requirements.txt
```

> If you see an error about an *externally managed environment*, create a virtual env:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

## Run
```bash
python app.py
```

If the webcam doesn't open, try changing the index in `cv2.VideoCapture(0)` to `1` or `2`.

## How it works (quick):
- We use **MediaPipe Hands** to detect hand landmarks every frame.
- We pick landmark **8** (index fingertip) and check it's above landmark **6** (PIP) to consider the finger “up”.
- When the finger is up, we draw a line from the previous fingertip point to the current one on a separate `canvas` image.
- The canvas is blended back onto the camera frame for display and can be saved to PNG with transparency.
```
