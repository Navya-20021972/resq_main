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
