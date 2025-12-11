import math

import cv2
import mediapipe as mp
import numpy as np

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)


canvas = None
prev_x, prev_y = None, None

BRUSH_THICKNESS = 6      # Stronger strokes (try 5–8)
DRAW_SCALE = 0.6        # Smaller letters (0.4–0.7 is ideal)
SMOOTHING = 0.6  

MODE = "write"  # default mode: write

def distance(p1, p2):
    return math.hypot(p1.x - p2.x, p1.y - p2.y)

print("--------------------------------------------------")
print("✍️ Air Writing System Started")
print("Modes:")
print(" - Write: Index finger only")
print(" - Erase: Pinch (Thumb + Index)")
print(" - Move: 3 fingers extended (Index + Middle + Ring)")
print("Keyboard:")
print(" - 'c' = Clear Canvas")
print(" - 's' = Save Canvas")
print(" - 'q' = Quit")
print("--------------------------------------------------")

while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)

    if not ret:
        break

    if canvas is None:
        canvas = np.zeros_like(frame)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    h, w, _ = frame.shape

    if result.multi_hand_landmarks:
        landmarks = result.multi_hand_landmarks[0].landmark
        
        index_tip = landmarks[8]
        thumb_tip = landmarks[4]
        middle_tip = landmarks[12]
        ring_tip = landmarks[16]
        
        x, y = int(index_tip.x * w), int(index_tip.y * h)

        # Detect pinch gesture → ERASE MODE
        pinch_dist = distance(index_tip, thumb_tip)
        if pinch_dist < 0.03:
            MODE = "erase"
        else:
            # 3 fingers extended → MOVE MODE
            if index_tip.y < landmarks[6].y and middle_tip.y < landmarks[10].y and ring_tip.y < landmarks[14].y:
                MODE = "move"
            else:
                MODE = "write"

        # --------- WRITE MODE ----------
        if MODE == "write":
            scaled_x = int(x * DRAW_SCALE)
            scaled_y = int(y * DRAW_SCALE)

            if prev_x is not None:
                smooth_x = int(prev_x * (1 - SMOOTHING) + scaled_x * SMOOTHING)
                smooth_y = int(prev_y * (1 - SMOOTHING) + scaled_y * SMOOTHING)

                cv2.line(
                canvas,
                (prev_x, prev_y),
                (smooth_x, smooth_y),
                (255, 255, 255),
                BRUSH_THICKNESS
                )

                prev_x, prev_y = smooth_x, smooth_y
            else:
               prev_x, prev_y = scaled_x, scaled_y


        # --------- ERASE MODE ----------
        elif MODE == "erase":
            cv2.circle(canvas, (x, y), 30, (0, 0, 0), -1)
            prev_x, prev_y = None, None

        # --------- MOVE MODE ----------
        elif MODE == "move":
            prev_x, prev_y = None, None
            cv2.putText(frame, "MOVE MODE", (10, 460), cv2.FONT_HERSHEY_SIMPLEX, 
                        1, (0, 255, 0), 2)

        mp_drawing.draw_landmarks(frame, 
                                  result.multi_hand_landmarks[0], 
                                  mp_hands.HAND_CONNECTIONS)

    else:
        prev_x, prev_y = None, None

    combined = cv2.addWeighted(frame, 1, canvas, 1, 0)
    cv2.putText(combined, f"MODE: {MODE.upper()}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (100, 255, 100), 2)

    cv2.imshow("Air Write - Erase - Move", combined)

    key = cv2.waitKey(1)

    if key == ord('c'):
        canvas = np.zeros_like(canvas)
    elif key == ord('s'):
        cv2.imwrite("canvas.png", canvas)
        print("Saved: canvas.png")
    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
