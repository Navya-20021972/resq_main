# backend/api/ai/recognize.py
from deepface import DeepFace
import numpy as np
import pickle

def extract_face_encoding(image_path_or_array):
    """Extract face encoding using DeepFace"""
    try:
        embedding = DeepFace.represent(
            img_path=image_path_or_array,
            model_name='Facenet512',
            detector_backend='retinaface',
            enforce_detection=True
        )
        return pickle.dumps(embedding[0]['embedding'])
    except Exception as e:
        print(f"Error extracting face encoding: {e}")
        return None


def compare_faces(encoding1, encoding2, threshold=0.6):
    """Compare two face encodings"""
    try:
        if encoding1 is None or encoding2 is None:
            return False, 0.0
        
        emb1 = pickle.loads(encoding1)
        emb2 = pickle.loads(encoding2)
        
        emb1 = np.array(emb1)
        emb2 = np.array(emb2)
        
        similarity = np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
        distance = 1 - similarity
        
        is_match = distance < threshold
        confidence = 1 - distance
        
        return is_match, confidence
    except Exception as e:
        print(f"Error comparing faces: {e}")
        return False, 0.0