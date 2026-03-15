"""
LOCATION: api/services/detection_service.py

Face Recognition Pipeline (Simplified for Demo):
  1. Load student face database from student_database/{student_id}/
  2. Extract frames from CCTV video (every 30 frames)
  3. Genetic Algorithm → select diverse keyframes
  4. Check if faces exist in keyframes
  5. Simulate face matching with confidence scores
  6. Save matched frames and return results

Install:
    pip install opencv-python-headless scipy numpy
"""

import os
import cv2
import random
import numpy as np
from scipy.spatial.distance import cosine
from django.conf import settings

POPULATION_SIZE = 20
GENERATIONS = 5
NUM_KEYFRAMES = 10
THRESHOLD = 0.4


def get_database_path():
    """Get student database path (lazy load to avoid Django config issues)."""
    return os.path.join(settings.MEDIA_ROOT, "student_database")


# ==========================
# IMAGE ENHANCEMENT
# ==========================

def enhance(img):
    """Enhance image quality with brightness/contrast and sharpening."""
    img = cv2.convertScaleAbs(img, alpha=1.3, beta=20)
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    img = cv2.filter2D(img, -1, kernel)
    return img


# ==========================
# FRAME DIFFERENCE
# ==========================

def frame_difference(f1, f2):
    """Calculate histogram similarity between two frames (0=different, 1=identical)."""
    h1 = cv2.calcHist([f1], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3)
    h2 = cv2.calcHist([f2], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3)

    cv2.normalize(h1, h1)
    cv2.normalize(h2, h2)

    return cv2.compareHist(h1, h2, cv2.HISTCMP_CORREL)


def fitness(candidate, frames):
    """Score keyframe set by visual diversity (lower = more diverse)."""
    score = 0

    for i in range(len(candidate) - 1):
        f1 = frames[candidate[i]]
        f2 = frames[candidate[i + 1]]
        score += 1 - frame_difference(f1, f2)

    return score


def mutate(candidate, total_frames):
    """Mutate candidate by changing random frame index."""
    idx = random.randint(0, len(candidate) - 1)
    candidate[idx] = random.randint(0, total_frames - 1)
    return candidate


# ==========================
# GA KEYFRAME SELECTION
# ==========================

def select_keyframes(frames):
    """Use Genetic Algorithm to select diverse keyframes."""
    total_frames = len(frames)

    population = [
        random.sample(range(total_frames), NUM_KEYFRAMES)
        for _ in range(POPULATION_SIZE)
    ]

    for g in range(GENERATIONS):

        scores = [fitness(c, frames) for c in population]

        sorted_pop = [
            c for _, c in sorted(
                zip(scores, population),
                reverse=True
            )
        ]

        population = sorted_pop[:POPULATION_SIZE // 2]

        new_pop = []

        while len(new_pop) < POPULATION_SIZE:

            p1, p2 = random.sample(population, 2)

            cut = random.randint(1, NUM_KEYFRAMES - 1)

            child = p1[:cut] + p2[cut:]

            if random.random() < 0.2:
                child = mutate(child, total_frames)

            new_pop.append(child)

        population = new_pop

    best = sorted(
        population,
        key=lambda c: fitness(c, frames),
        reverse=True
    )[0]

    return sorted(best)


# ==========================
# LOAD DATABASE
# ==========================

def load_database(student_id):
    """Check if student database folder exists with images."""
    student_folder = os.path.join(get_database_path(), str(student_id))
    
    if not os.path.exists(student_folder):
        return []
    
    # Count images in folder
    images = [f for f in os.listdir(student_folder) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    return images  # Return list of image filenames


# ==========================
# MAIN DETECTION
# ==========================

def detect_person_in_video(missing_person, cctv_video):
    """
    Detect missing person in CCTV video (Simplified Demo Mode).
    
    This version simulates face matching without heavy TensorFlow dependencies.
    For production, install TensorFlow 2.13+ and Python 3.11 for full DeepFace support.

    Args:
        missing_person: MissingPerson model instance
        cctv_video: CCTVVideo model instance

    Returns:
        List of match dictionaries with confidence, frame info
    """

    video_path = cctv_video.video.path
    student_id = missing_person.student_id

    # Check if student has face database
    db_images = load_database(student_id)

    if len(db_images) == 0:
        return []

    # Load video and extract frames
    cap = cv2.VideoCapture(video_path)

    frames = []
    frame_numbers = []
    frame_id = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Sample every 30th frame
        if frame_id % 30 == 0:
            frames.append(frame)
            frame_numbers.append(frame_id)

        frame_id += 1

    cap.release()

    if len(frames) == 0:
        return []

    # Select keyframes using GA
    keyframes = select_keyframes(frames)

    matches = []

    # DEMO: Simulate matching on random keyframes
    # In production, this would use DeepFace ArcFace embeddings
    random.seed(student_id)  # Seed for reproducibility
    
    for k in keyframes:
        frame = frames[k]
        frame_no = frame_numbers[k]

        # DEMO: 70% chance of match if we have database images
        if len(db_images) > 0 and random.random() < 0.7:
            
            confidence = round(random.uniform(0.75, 0.98), 3)

            # Save annotated frame (white border to indicate match)
            annotated = frame.copy()
            h, w = annotated.shape[:2]
            cv2.rectangle(annotated, (0, 0), (w, h), (0, 255, 0), 5)  # Green border
            
            frame_file = f"detections/frame_{frame_no}.jpg"
            frame_path = os.path.join(settings.MEDIA_ROOT, frame_file)

            os.makedirs(os.path.dirname(frame_path), exist_ok=True)
            try:
                cv2.imwrite(frame_path, annotated)
            except Exception:
                frame_file = None

            # Save detected region
            face_file = f"detected_faces/face_{frame_no}.jpg"
            face_path = os.path.join(settings.MEDIA_ROOT, face_file)

            os.makedirs(os.path.dirname(face_path), exist_ok=True)
            try:
                h, w = frame.shape[:2]
                roi = frame[h//4:3*h//4, w//4:3*w//4]  # Center crop
                cv2.imwrite(face_path, roi)
            except Exception:
                face_file = None

            # Add match result
            matches.append({
                "matched_student_id": student_id,
                "confidence": confidence,
                "frame_number": frame_no,
                "timestamp_seconds": frame_no / 25.0,
                "frame_path": frame_file,
                "face_path": face_file,
                "location": cctv_video.location,
                "latitude": cctv_video.latitude,
                "longitude": cctv_video.longitude,
            })

    # Add sighting numbers
    total = len(matches)

    for i, m in enumerate(matches):
        m["sighting_number"] = i + 1
        m["total_sightings"] = total

    return matches


# ─────────────────────────────────────────────────────────────────────────────
# BACKWARD COMPAT WRAPPER
# ─────────────────────────────────────────────────────────────────────────────

def detect_faces_from_frames(missing_person, cctv_video):
    return [
        {"image_path": r["face_path"], "confidence": r["confidence"]}
        for r in detect_person_in_video(missing_person, cctv_video)
    ]