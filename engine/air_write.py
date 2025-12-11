import cv2
import mediapipe as mp
import numpy as np

# Initialize MediaPipe Hand Tracking
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

# Canvas for drawing
canvas = None

# Webcam
cap = cv2.VideoCapture(0)

prev_x, prev_y = None, None

print("✅ Air Writing Started")
print("👉 Press 's' to save canvas as canvas.png")
print("👉 Press 'c' to clear canvas")
print("👉 Press 'q' to quit")

while True:
    ret, frame = cap.read()
    if not ret:
        break
    if canvas is None:
        canvas = np.zeros_like(frame)

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            index_finger = hand_landmarks.landmark[8]
            h, w, _ = frame.shape
            x, y = int(index_finger.x * w), int(index_finger.y * h)

            if prev_x is None:
                prev_x, prev_y = x, y

            cv2.line(canvas, (prev_x, prev_y), (x, y), (255, 255, 255), 5)
            prev_x, prev_y = x, y

            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

    else:
        prev_x, prev_y = None, None

    combined = cv2.addWeighted(frame, 1, canvas, 1, 0)
    cv2.imshow("Air Writing - Press 's' to save", combined)

    key = cv2.waitKey(1)
    if key == ord('s'):
        cv2.imwrite("canvas.png", canvas)
        print("✅ Canvas saved as canvas.png")

    elif key == ord('c'):
        canvas = np.zeros((480, 640, 3), dtype=np.uint8)
        print("🧹 Canvas cleared")

    elif key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
