from deepface import DeepFace

def compare_faces(img1_path, img2_path):
    """
    Compare two faces and return confidence
    """
    try:
        result = DeepFace.verify(
            img1_path=img1_path,
            img2_path=img2_path,
            model_name="ArcFace",
            detector_backend="retinaface",
            enforce_detection=False
        )
        return result["verified"], result["distance"]
    except Exception as e:
        print("Face compare error:", e)
        return False, None
