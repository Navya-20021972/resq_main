from deepface import DeepFace

def verify_faces(img1, img2):
    result = DeepFace.verify(
        img1,
        img2,
        model_name="ArcFace",
        distance_metric="cosine",
        enforce_detection=False
    )
    return result["verified"], result["distance"]
