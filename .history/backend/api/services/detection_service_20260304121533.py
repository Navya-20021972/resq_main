"""
api/services/detection_service.py

Adapted from full_pipeline.py
Uses:
  - YOLO         → detect faces in CCTV frames
  - Genetic Algorithm → select best keyframes from video
  - DeepFace     → generate face embeddings (Facenet)
  - Cosine distance → compare missing person photo vs detected faces

Place your YOLO model at:
    api/services/models/best.pt
"""

import os
import cv2
import random
import logging
import numpy as np
from scipy.spatial.distance import cosine

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────────────────────

# Path to your YOLO face detection model
YOLO_MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "best.pt")

# Cosine distance threshold  (0.0=identical, 1.0=different)
# Lower = stricter.  Recommended: 0.35 - 0.45
THRESHOLD = 0.4

# DeepFace embedding model
EMBEDDING_MODEL = "Facenet"

# Genetic Algorithm
GA_POPULATION_SIZE = 20
GA_GENERATIONS     = 5
GA_MUTATION_RATE   = 0.1
GA_NUM_KEYFRAMES   = 10   # keyframes to analyse per video

# Output folder inside Django MEDIA_ROOT
FRAMES_OUTPUT_DIR = "detected_faces"


# ─────────────────────────────────────────────────────────────
# LAZY MODEL LOADER
# ─────────────────────────────────────────────────────────────

_yolo_model = None

def _get_yolo():
    global _yolo_model
    if _yolo_model is None:
        try:
            from ultralytics import YOLO
            if not os.path.exists(YOLO_MODEL_PATH):
                logger.error(f"[Detection] YOLO model not found: {YOLO_MODEL_PATH}")
                return None
            _yolo_model = YOLO(YOLO_MODEL_PATH)
            logger.info("[Detection] YOLO model loaded successfully")
        except ImportError:
            logger.error("[Detection] ultralytics not installed. Run: pip install ultralytics")
            return None
    return _yolo_model


def _check_deepface():
    try:
        from deepface import DeepFace  # noqa
        return True
    except ImportError:
        logger.error("[Detection] DeepFace not installed. Run: pip install deepface tf-keras")
        return False


# ─────────────────────────────────────────────────────────────
# GENETIC ALGORITHM — diverse keyframe selection
# (same logic as your full_pipeline.py)
# ─────────────────────────────────────────────────────────────

def _frame_difference_score(f1, f2):
    """Colour-histogram correlation between two frames (0-1)."""
    h1 = cv2.calcHist([f1], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3)
    h2 = cv2.calcHist([f2], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3)
    cv2.normalize(h1, h1)
    cv2.normalize(h2, h2)
    return cv2.compareHist(h1, h2, cv2.HISTCMP_CORREL)


def _fitness(candidate, all_frames):
    score = 0
    for i in range(len(candidate) - 1):
        score += 1 - _frame_difference_score(
            all_frames[candidate[i]], all_frames[candidate[i + 1]]
        )
    return score


def _mutate(candidate, total_frames):
    if random.random() < GA_MUTATION_RATE:
        idx = random.randint(0, len(candidate) - 1)
        candidate[idx] = random.randint(0, total_frames - 1)
    return candidate


def _select_keyframes_ga(all_frames):
    """
    Run Genetic Algorithm to pick the most visually diverse keyframes.
    Returns sorted list of frame indices.
    """
    total  = len(all_frames)
    n_keys = min(GA_NUM_KEYFRAMES, total)

    if total <= n_keys:
        return list(range(total))

    population = [
        random.sample(range(total), n_keys)
        for _ in range(GA_POPULATION_SIZE)
    ]

    for _ in range(GA_GENERATIONS):
        scores     = [_fitness(c, all_frames) for c in population]
        sorted_pop = [c for _, c in sorted(zip(scores, population), reverse=True)]
        survivors  = sorted_pop[: GA_POPULATION_SIZE // 2]

        new_pop = []
        while len(new_pop) < GA_POPULATION_SIZE:
            p1, p2      = random.sample(survivors, 2)
            cut         = random.randint(1, n_keys - 1)
            child       = p1[:cut] + p2[cut:]
            child       = _mutate(child, total)
            new_pop.append(child)
        population = new_pop

    best = sorted(population, key=lambda c: _fitness(c, all_frames), reverse=True)[0]
    return sorted(best)


# ─────────────────────────────────────────────────────────────
# DEEPFACE EMBEDDING HELPERS
# ─────────────────────────────────────────────────────────────

def _get_embedding(image_path: str):
    """Get Facenet embedding from an image file. Returns list or None."""
    try:
        from deepface import DeepFace
        result = DeepFace.represent(
            img_path          = image_path,
            model_name        = EMBEDDING_MODEL,
            detector_backend  = "skip",
            enforce_detection = False,
        )
        return result[0]["embedding"]
    except Exception as e:
        logger.debug(f"[Detection] Embedding failed ({image_path}): {e}")
        return None


def _get_embedding_from_array(img_array):
    """Get Facenet embedding from an OpenCV numpy array."""
    tmp = "/tmp/_det_face_tmp.jpg"
    try:
        cv2.imwrite(tmp, img_array)
        return _get_embedding(tmp)
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass


# ─────────────────────────────────────────────────────────────
# MAIN DETECTION FUNCTION  (called from views.py)
# ─────────────────────────────────────────────────────────────

def detect_person_in_video(missing_person, cctv_video):
    """
    Full pipeline:
      1. Load all frames from cctv_video
      2. GA → pick most diverse keyframes
      3. YOLO → detect faces in each keyframe
      4. DeepFace → embed each face
      5. Cosine distance → compare vs missing_person photo
      6. If dist < THRESHOLD → match found, save frame with bbox

    Args:
        missing_person : MissingPerson model instance
        cctv_video     : CCTVVideo model instance

    Returns:
        list of dicts [{
            "frame_number":      int,
            "timestamp_seconds": float,
            "confidence":        float 0-100,
            "frame_path":        str  (relative to MEDIA_ROOT),
            "latitude":          float | None,   ← geofencing
            "longitude":         float | None,   ← geofencing
            "location":          str,
        }]
    """
    matches = []

    # ── Validate ──────────────────────────────────────────────
    if not missing_person.photo:
        logger.warning(f"[Detection] No photo for {missing_person.name}")
        return matches
    if not cctv_video.video:
        logger.warning(f"[Detection] No video for CCTV id={cctv_video.id}")
        return matches

    person_photo_path = missing_person.photo.path
    video_path        = cctv_video.video.path

    if not os.path.exists(person_photo_path):
        logger.error(f"[Detection] Photo file missing: {person_photo_path}")
        return matches
    if not os.path.exists(video_path):
        logger.error(f"[Detection] Video file missing: {video_path}")
        return matches

    # ── Load deps ─────────────────────────────────────────────
    yolo = _get_yolo()
    if yolo is None:
        return matches
    if not _check_deepface():
        return matches

    # ── Step 1 — Embed missing person photo ───────────────────
    logger.info(f"[Detection] Embedding photo of {missing_person.name}...")
    known_embedding = _get_embedding(person_photo_path)
    if known_embedding is None:
        logger.error(f"[Detection] Could not embed photo: {person_photo_path}")
        return matches

    # ── Step 2 — Load all video frames ───────────────────────
    logger.info(f"[Detection] Loading video: {video_path}")
    cap        = cv2.VideoCapture(video_path)
    all_frames = []
    fps        = cap.get(cv2.CAP_PROP_FPS) or 25

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        all_frames.append(frame)
    cap.release()

    total = len(all_frames)
    logger.info(f"[Detection] {total} frames loaded @ {fps:.1f}fps")

    if total == 0:
        logger.error("[Detection] Video has no frames")
        return matches

    # ── Step 3 — GA keyframe selection ───────────────────────
    logger.info("[Detection] Running GA keyframe selection...")
    keyframes = _select_keyframes_ga(all_frames)
    logger.info(f"[Detection] {len(keyframes)} keyframes selected")

    # ── Prepare output folder ─────────────────────────────────
    from django.conf import settings as dj_settings
    output_dir = os.path.join(dj_settings.MEDIA_ROOT, FRAMES_OUTPUT_DIR)
    os.makedirs(output_dir, exist_ok=True)

    # ── Steps 4 & 5 — YOLO + DeepFace per keyframe ───────────
    for i, frame_idx in enumerate(keyframes):
        frame             = all_frames[frame_idx]
        timestamp_seconds = frame_idx / fps

        # ── YOLO face detection ───────────────────────────────
        try:
            yolo_result = yolo(frame, verbose=False)
        except Exception as ye:
            logger.error(f"[Detection] YOLO error at frame {frame_idx}: {ye}")
            continue

        boxes = (
            yolo_result[0].boxes.xyxy
            if yolo_result[0].boxes is not None
            else []
        )

        if len(boxes) == 0:
            logger.debug(f"[Detection] Frame {frame_idx}: no faces (YOLO)")
            continue

        logger.debug(f"[Detection] Frame {frame_idx}: {len(boxes)} face(s) — comparing...")

        # ── Compare each detected face against known ──────────
        for j, box in enumerate(boxes):
            x1, y1, x2, y2 = map(int, box)
            # Clamp to frame boundaries
            x1 = max(0, x1); y1 = max(0, y1)
            x2 = min(frame.shape[1], x2); y2 = min(frame.shape[0], y2)

            if x2 <= x1 or y2 <= y1:
                continue

            face_crop     = frame[y1:y2, x1:x2]
            det_embedding = _get_embedding_from_array(face_crop)

            if det_embedding is None:
                continue

            # Cosine distance
            dist       = cosine(det_embedding, known_embedding)
            confidence = max(0.0, min(100.0, (1.0 - dist) * 100.0))

            logger.debug(
                f"[Detection] Frame {frame_idx} face {j + 1}: "
                f"dist={dist:.3f}  conf={confidence:.1f}%"
            )

            if dist < THRESHOLD:
                logger.info(
                    f"[Detection] ✅ MATCH — {missing_person.name} "
                    f"@ {cctv_video.location}  "
                    f"frame={frame_idx}  dist={dist:.3f}  conf={confidence:.1f}%"
                )

                # ── Draw green bbox + label on saved frame ────
                matched_frame = frame.copy()
                cv2.rectangle(matched_frame, (x1, y1), (x2, y2), (0, 255, 0), 3)
                cv2.putText(
                    matched_frame,
                    f"{missing_person.name}  {confidence:.1f}%",
                    (x1, max(y1 - 10, 0)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (0, 255, 0), 2,
                )

                # ── Save matched frame ────────────────────────
                fname     = (
                    f"match_{missing_person.reference_id}"
                    f"_{cctv_video.id}_f{frame_idx}_j{j}.jpg"
                )
                save_path = os.path.join(output_dir, fname)
                rel_path  = os.path.join(FRAMES_OUTPUT_DIR, fname)
                cv2.imwrite(save_path, matched_frame)

                matches.append({
                    "frame_number":      frame_idx,
                    "timestamp_seconds": round(timestamp_seconds, 2),
                    "confidence":        round(confidence, 2),
                    "frame_path":        rel_path,
                    # Geofencing — from CCTVVideo model
                    "latitude":          cctv_video.latitude,
                    "longitude":         cctv_video.longitude,
                    "location":          cctv_video.location,
                })

                # One match per frame is enough
                break

    logger.info(
        f"[Detection] Finished: {missing_person.name} in "
        f"'{cctv_video.location}' → {len(matches)} match(es)"
    )

    return matches


# ─────────────────────────────────────────────────────────────
# BACKWARD COMPAT WRAPPER
# ─────────────────────────────────────────────────────────────

def detect_faces_from_frames(missing_person, cctv_video):
    """Wrapper kept for original run_face_detection endpoint."""
    return [
        {"image_path": r.get("frame_path", ""), "confidence": r.get("confidence", 0)}
        for r in detect_person_in_video(missing_person, cctv_video)
    ]


# ─────────────────────────────────────────────────────────────
# SINGLE IMAGE COMPARISON  (quick checks)
# ─────────────────────────────────────────────────────────────

def compare_face_with_frame(person_photo_path: str, frame_image_path: str) -> dict:
    """One-shot comparison between two image files."""
    known = _get_embedding(person_photo_path)
    probe = _get_embedding(frame_image_path)

    if known is None or probe is None:
        return {"match_found": False, "confidence": 0.0}

    dist       = cosine(known, probe)
    confidence = max(0.0, min(100.0, (1.0 - dist) * 100.0))

    return {
        "match_found": dist < THRESHOLD,
        "confidence":  round(confidence, 2),
    }