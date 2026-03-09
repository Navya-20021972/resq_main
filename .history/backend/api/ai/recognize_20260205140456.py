from deepface import DeepFace
import os

def recognize_face(face_path, student_images_dir):
    best_match = None
    best_score = 1.0

    for img in os.listdir(student_images_dir):
        img_path = os.path.join(student_images_dir, img)

        try:
            result = DeepFace.verify(
                img1_path=face_path,
                img2_path=img_path,
                model_name="ArcFace",   # BEST for twins
                detector_backend="retinaface",
                enforce_detection=False
            )

            if result["verified"] and result["distance"] < best_score:
                best_score = result["distance"]
                best_match = img

        except:
            continue

    return best_match, best_score
# backend/api/ai/recognize.py
# This is a stub - integrate with your actual face recognition

def extract_face_encoding(image_path_or_array):
    """
    Extract face encoding using DeepFace
    
    Args:
        image_path_or_array: path to image or numpy array
        
    Returns:
        pickled face encoding or None
    """
    # TODO: Implement actual face recognition
    # from deepface import DeepFace
    # import pickle
    # embedding = DeepFace.represent(...)
    # return pickle.dumps(embedding[0]['embedding'])
    
    return None


def compare_faces(encoding1, encoding2, threshold=0.6):
    """
    Compare two face encodings
    
    Args:
        encoding1: pickled face encoding
        encoding2: pickled face encoding
        threshold: similarity threshold
        
    Returns:
        (is_match: bool, confidence: float)
    """
    # TODO: Implement actual comparison
    # import pickle
    # import numpy as np
    # emb1 = pickle.loads(encoding1)
    # emb2 = pickle.loads(encoding2)
    # similarity = calculate_similarity(emb1, emb2)
    # ...
    
    return False, 0.0