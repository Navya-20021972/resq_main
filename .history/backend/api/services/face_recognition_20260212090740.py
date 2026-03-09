from deepface import DeepFace
import cv2
import tempfile
import os

def compare_faces(missing_face_path, detected_face_path):
    """
    Compare two faces using DeepFace
    Returns confidence score
    """

    try:
        result = DeepFace.verify(
            img1_path=missing_face_path,
            img2_path=detected_face_path,
            model_name="ArcFace",     # Best for twins
            detector_backend="retinaface",
            enforce_detection=False
        )

        if result["verified"]:
            confidence = (1 - result["distance"]) * 100
            return confidence
        return 0.0

    except Exception as e:
        print("Face match error:", e)
        return 0.0
