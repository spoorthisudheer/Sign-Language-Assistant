
import cv2
import mediapipe as mp
import csv
import os
import time

BASE_DIR = os.path.dirname(__file__)

DATASET_FILE = os.path.join(
    BASE_DIR, "dataset", "single_hand_data.csv"
)

os.makedirs(os.path.dirname(DATASET_FILE), exist_ok=True)

# Collect only number 9
LABELS = {
    "9": "9"
}

SAMPLES_PER_SIGN = 200
CAPTURE_INTERVAL = 0.15

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not camera.isOpened():
    print("Camera could not be opened!")
    exit()

with open(DATASET_FILE, "a", newline="") as file:
    writer = csv.writer(file)

    print("Number 9 Collection Started")
    print("Show the correct ISL sign for 9.")
    print("Press 9 repeatedly to collect samples.")
    print("Press Q to quit.")

    counts = {"9": 0}
    last_capture = 0

    while True:
        success, frame = camera.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = hands.process(rgb)
        current_label = None

        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]

            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            features = []

            for point in hand_landmarks.landmark:
                features.extend([point.x, point.y, point.z])

            current_label = "Hand detected"

        cv2.putText(
            frame,
            "Show sign 9 and press 9",
            (10, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Samples: {counts['9']}/200",
            (10, 75),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2
        )

        cv2.imshow("Number 9 Collection", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'):
            break

        if current_label == "Hand detected" and key == ord("9"):
            current_time = time.time()

            if (
                counts["9"] < SAMPLES_PER_SIGN
                and current_time - last_capture >= CAPTURE_INTERVAL
            ):
                writer.writerow(["9"] + features)
                counts["9"] += 1
                last_capture = current_time

        if counts["9"] == 200:
            print("Number 9 collection completed!")
            break

camera.release()
hands.close()
cv2.destroyAllWindows()

print("Collection completed!")
print(counts)
