import cv2
import mediapipe as mp
import joblib
import numpy as np
import os

BASE_DIR = os.path.dirname(__file__)
MODEL_FILE = os.path.join(BASE_DIR, "sign_model.pkl")

model = joblib.load(MODEL_FILE)

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)

sentence = []
prediction_text = "Show your hand"

print("SignConnect AI - Sentence Builder")
print("SPACE = Add sign | C = Clear | Q = Quit")

while True:
    success, frame = camera.read()

    if not success:
        print("Unable to read camera frame")
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    prediction_text = "Show your hand"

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

        features = np.array(features).reshape(1, -1)

        prediction = model.predict(features)[0]
        prediction_text = str(prediction)

    cv2.putText(
        frame,
        "Sign: " + prediction_text,
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    sentence_text = "Sentence: " + " ".join(sentence)

    cv2.putText(
        frame,
        sentence_text,
        (20, 100),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 0),
        2
    )

    cv2.imshow("SignConnect AI - Sentence Builder", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord(' '):
        if prediction_text != "Show your hand":
            sentence.append(prediction_text)

    elif key == ord('c'):
        sentence.clear()

    elif key == ord('q'):
        break

camera.release()
hands.close()
cv2.destroyAllWindows()