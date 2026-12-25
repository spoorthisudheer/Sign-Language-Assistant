
"""
SignConnect AI - Sign Recognition Service

Features:
1. Decode webcam images received from frontend.
2. Detect one hand using MediaPipe.
3. Extract 21 hand landmarks (63 features).
4. Load the trained Random Forest model.
5. Predict the recognized sign and confidence.
"""

import os
import base64
import logging

import cv2
import mediapipe as mp
import numpy as np
import joblib

logger = logging.getLogger(__name__)

# --------------------------------------------------
# LOAD TRAINED MODEL
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(BASE_DIR)), "ai_model", "sign_model.pkl")
model = None

try:
    model = joblib.load(MODEL_PATH)
    logger.info("Sign recognition model loaded successfully.")

except Exception as e:
    logger.exception("Model loading failed: %s", e)


# --------------------------------------------------
# MEDIAPIPE INITIALIZATION
# --------------------------------------------------

_mp_hands = mp.solutions.hands

_hands_detector = _mp_hands.Hands(
    static_image_mode=True,
    max_num_hands=1,
    min_detection_confidence=0.6,
    min_tracking_confidence=0.5
)


# --------------------------------------------------
# DECODE WEBCAM IMAGE
# --------------------------------------------------

def decode_base64_image(image_data_str):

    if not image_data_str:
        return None

    try:
        if "," in image_data_str:
            image_data_str = image_data_str.split(",", 1)[1]

        image_bytes = base64.b64decode(image_data_str)

        image_array = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        return cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR
        )

    except Exception as e:
        logger.error("Image decoding failed: %s", e)
        return None


# --------------------------------------------------
# EXTRACT HAND LANDMARKS
# --------------------------------------------------

def extract_hand_landmarks(cv_image):

    if cv_image is None:
        return None

    try:
        rgb_image = cv2.cvtColor(
            cv_image,
            cv2.COLOR_BGR2RGB
        )

        results = _hands_detector.process(rgb_image)

        if not results.multi_hand_landmarks:
            return None

        hand_landmarks = results.multi_hand_landmarks[0]

        features = []

        for point in hand_landmarks.landmark:
            features.extend([
                point.x,
                point.y,
                point.z
            ])

        if len(features) != 63:
            return None

        return features

    except Exception as e:
        logger.exception("Landmark extraction failed: %s", e)
        return None


# --------------------------------------------------
# MAIN SIGN PREDICTION FUNCTION
# --------------------------------------------------

def predict_sign(image_base64=None, target_sign=None):

    if model is None:
        return {
            "success": False,
            "mode": "model_error",
            "prediction": None,
            "confidence": 0,
            "message": "Trained model could not be loaded."
        }

    cv_image = decode_base64_image(image_base64)

    if cv_image is None:
        return {
            "success": False,
            "mode": "prediction",
            "prediction": None,
            "confidence": 0,
            "message": "Invalid webcam image."
        }

    features = extract_hand_landmarks(cv_image)

    if features is None:
        return {
            "success": True,
            "mode": "prediction",
            "prediction": None,
            "confidence": 0,
            "message": "No hand detected. Show your hand clearly."
        }

    try:
        input_data = np.array(features).reshape(1, 63)

        prediction = model.predict(input_data)[0]

        probabilities = model.predict_proba(input_data)[0]

        confidence = float(np.max(probabilities))

        return {
            "success": True,
            "mode": "prediction",
            "prediction": str(prediction),
            "confidence": round(confidence, 4),
            "message": "Sign recognized successfully."
        }

    except Exception as e:
        logger.exception("Prediction failed: %s", e)

        return {
            "success": False,
            "mode": "prediction_error",
            "prediction": None,
            "confidence": 0,
            "message": "Sign prediction failed."
        }
