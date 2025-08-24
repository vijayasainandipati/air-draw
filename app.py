import cv2
import numpy as np
import mediapipe as mp
import time
import os
from datetime import datetime

def put_multiline(img, text, org=(10, 30), line_height=24, scale=0.6, thickness=1):
    y = org[1]
    for i, line in enumerate(text.splitlines()):
        cv2.putText(img, line, (org[0], y + i * line_height), cv2.FONT_HERSHEY_SIMPLEX, scale, (255, 255, 255), thickness, cv2.LINE_AA)

def main():
    # Camera setup
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam. Try a different index in VideoCapture or check webcam permissions.")
        return

    # Mediapipe hands setup
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        model_complexity=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.6,
    )
    mp_draw = mp.solutions.drawing_utils
    draw_specs = mp_draw.DrawingSpec(color=(0, 255, 0), thickness=1, circle_radius=2)

    canvas = None
    prev_pt = None
    drawing = True  # drawing is ON by default
    color = (0, 0, 255)  # BGR (red)
    thickness = 6
    alpha = 0.7  # overlay weight

    save_dir = "saved_drawings"
    os.makedirs(save_dir, exist_ok=True)

    last_fps_time = time.time()
    frame_count = 0
    fps = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to grab frame.")
            break

        frame = cv2.flip(frame, 1)  # mirror for natural drawing
        h, w = frame.shape[:2]
        if canvas is None:
            canvas = np.zeros_like(frame)

        # Compute FPS
        frame_count += 1
        now = time.time()
        if now - last_fps_time >= 1.0:
            fps = frame_count / (now - last_fps_time)
            frame_count = 0
            last_fps_time = now

        # Prepare input for mediapipe
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        index_tip = None
        index_pip = None

        if result.multi_hand_landmarks:
            for handLms in result.multi_hand_landmarks:
                # Uncomment to render skeleton
                # mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS, draw_specs, draw_specs)

                lm = handLms.landmark
                # Index fingertip (8) and PIP joint (6)
                ix, iy = int(lm[8].x * w), int(lm[8].y * h)
                px, py = int(lm[6].x * w), int(lm[6].y * h)
                index_tip = (ix, iy)
                index_pip = (px, py)

                # Simple "index up" check: tip higher than PIP (smaller y)
                index_up = iy < py - 10  # small margin
                if not index_up:
                    prev_pt = None  # lift pen

                # Draw a small cursor at the tip
                cv2.circle(frame, (ix, iy), 8, (255, 255, 255), 2)
                cv2.circle(frame, (ix, iy), 3, color, -1)

                if index_up and drawing:
                    if prev_pt is not None:
                        cv2.line(canvas, prev_pt, (ix, iy), color, thickness, cv2.LINE_AA)
                    prev_pt = (ix, iy)
                else:
                    prev_pt = None
                break  # only first hand

        # Blend canvas onto frame
        overlay = frame.copy()
        mask = canvas.astype(bool)
        overlay[mask] = cv2.addWeighted(frame, 1 - alpha, canvas, alpha, 0)[mask]
        display = overlay

        # HUD text
        hud = (
            f"Air Draw (OpenCV + MediaPipe)  |  FPS: {fps:.1f}\n"
            f"[D] Toggle draw: {'ON' if drawing else 'OFF'}   [C] Clear   [S] Save   [Q] Quit\n"
            f"[1-9] Thickness (now {thickness})   [R/G/B/Y/W] Color"
        )
        # Draw a color swatch
        cv2.rectangle(display, (10, h - 50), (60, h - 10), color, -1)
        put_multiline(display, hud, org=(80, h - 45), line_height=18, scale=0.5, thickness=1)

        cv2.imshow("Air Draw", display)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            canvas[:] = 0
        elif key == ord('s'):
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            out_path = os.path.join(save_dir, f"drawing_{ts}.png")
            # Save just the canvas with transparent background where blank
            bgra = cv2.cvtColor(canvas, cv2.COLOR_BGR2BGRA)
            # make black pixels transparent
            alpha_channel = np.where(np.any(canvas != [0,0,0], axis=2), 255, 0).astype(np.uint8)
            bgra[:, :, 3] = alpha_channel
            cv2.imwrite(out_path, bgra)
            print(f"Saved: {out_path}")
        elif key == ord('d'):
            drawing = not drawing
        elif key in [ord(str(i)) for i in range(1, 10)]:
            thickness = int(chr(key))
        elif key in [ord('r'), ord('g'), ord('b'), ord('y'), ord('w')]:
            if key == ord('r'):
                color = (0, 0, 255)
            elif key == ord('g'):
                color = (0, 255, 0)
            elif key == ord('b'):
                color = (255, 0, 0)
            elif key == ord('y'):
                color = (0, 255, 255)
            elif key == ord('w'):
                color = (255, 255, 255)

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
