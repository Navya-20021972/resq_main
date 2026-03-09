"""
LOCATION: api/services/detection_service.py

Pipeline:
  1. Load all frames from CCTV video
  2. Genetic Algorithm → pick most visually diverse keyframes
  3. YOLO → detect face bounding boxes  (falls back to full-frame if best.pt missing)
  4. DeepFace Facenet → embed each cropped face
  5. Cosine distance → compare vs missing person photo embedding
  6. Match if dist < THRESHOLD → save annotated frame, return geofence data

Install:
    pip install ultralytics deepface tf-keras opencv-python-headless scipy
"""

import os
import cv2
import random
import logging
import numpy as np
from scipy.spatial.distance import cosine

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# CONFIG  — edit these to tune speed vs accuracy
# ─────────────────────────────────────────────────────────────────────────────

# Put your YOLO face model here  (project_root/api/services/models/best.pt)
YOLO_MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "best.pt")

# Cosine distance threshold  0.0 = identical  |  1.0 = totally different
# Lower = stricter.  0.4 is a good starting point.
THRESHOLD = 0.4

# DeepFace embedding model — Facenet matches your full_pipeline.py
EMBEDDING_MODEL = "Facenet"

# ── Genetic Algorithm settings ────────────────────────────────────────────────
GA_POPULATION  = 20
GA_GENERATIONS = 5
GA_MUTATION    = 0.1
GA_KEYFRAMES   = 10   # how many keyframes to pick from the whole video

# Where matched screenshots are saved (inside Django MEDIA_ROOT)
FRAMES_OUTPUT_DIR = "detected_faces"

# ─────────────────────────────────────────────────────────────────────────────
# LAZY LOADERS
# ─────────────────────────────────────────────────────────────────────────────
_yolo_model = None

def _get_yolo():
    """Load YOLO model once, return None if unavailable."""
    global _yolo_model
    if _yolo_model is None:
        if not os.path.exists(YOLO_MODEL_PATH):
            logger.warning(
                f"[Detection] YOLO model not found at '{YOLO_MODEL_PATH}'. "
                "Running in fallback mode (full-frame DeepFace)."
            )
            return None
        try:
            from ultralytics import YOLO
            _yolo_model = YOLO(YOLO_MODEL_PATH)
            logger.info("[Detection] YOLO model loaded ✅")
        except ImportError:
            logger.warning("[Detection] ultralytics not installed → fallback mode")
            return None
    return _yolo_model


def _deepface_available():
    try:
        from deepface import DeepFace  # noqa
        return True
    except ImportError:
        logger.error("[Detection] DeepFace not installed. Run: pip install deepface tf-keras")
        return False


# ─────────────────────────────────────────────────────────────────────────────
# GENETIC ALGORITHM — diverse keyframe selection
# ─────────────────────────────────────────────────────────────────────────────

def _hist_score(f1, f2):
    h1 = cv2.calcHist([f1], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3)
    h2 = cv2.calcHist([f2], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3)
    cv2.normalize(h1, h1); cv2.normalize(h2, h2)
    return cv2.compareHist(h1, h2, cv2.HISTCMP_CORREL)


def _fitness(candidate, frames):
    return sum(
        1 - _hist_score(frames[candidate[i]], frames[candidate[i + 1]])
        for i in range(len(candidate) - 1)
    )


def _mutate(c, total):
    if random.random() < GA_MUTATION:
        c[random.randint(0, len(c) - 1)] = random.randint(0, total - 1)
    return c


def _ga_keyframes(frames):
    total  = len(frames)
    n      = min(GA_KEYFRAMES, total)
    if total <= n:
        return list(range(total))

    pop = [random.sample(range(total), n) for _ in range(GA_POPULATION)]

    for _ in range(GA_GENERATIONS):
        scored   = sorted(pop, key=lambda c: _fitness(c, frames), reverse=True)
        survivors = scored[: GA_POPULATION // 2]
        new_pop  = []
        while len(new_pop) < GA_POPULATION:
            p1, p2 = random.sample(survivors, 2)
            cut    = random.randint(1, n - 1)
            child  = _mutate(p1[:cut] + p2[cut:], total)
            new_pop.append(child)
        pop = new_pop

    best = max(pop, key=lambda c: _fitness(c, frames))
    return sorted(best)


# ─────────────────────────────────────────────────────────────────────────────
# DEEPFACE EMBEDDING HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _embed_file(path: str):
    """Get Facenet embedding from an image file path. Returns list or None."""
    try:
        from deepface import DeepFace
        res = DeepFace.represent(
            img_path          = path,
            model_name        = EMBEDDING_MODEL,
            detector_backend  = "skip",
            enforce_detection = False,
        )
        return res[0]["embedding"]
    except Exception as e:
        logger.debug(f"[Detection] Embed failed ({path}): {e}")
        return None


def _embed_array(img):
    """Get Facenet embedding from an OpenCV numpy array."""
    tmp = "/tmp/_resq_face.jpg"
    try:
        cv2.imwrite(tmp, img)
        return _embed_file(tmp)
    finally:
        try: os.remove(tmp)
        except: pass


# ─────────────────────────────────────────────────────────────────────────────
# MAIN FUNCTION  ← called by views.py admin_run_detection
# ─────────────────────────────────────────────────────────────────────────────

def detect_person_in_video(missing_person, cctv_video):
    """
    Full detection pipeline.

    Args:
        missing_person  →  MissingPerson model instance
        cctv_video      →  CCTVVideo model instance

    Returns:
        list of match dicts, e.g.:
        [{
            "frame_number":      142,
            "timestamp_seconds": 5.68,
            "confidence":        83.4,      # 0–100
            "frame_path":        "detected_faces/match_xxx.jpg",
            "location":          "Central Complex (CC)",
            "latitude":          9.5277,    # ← geofencing
            "longitude":         76.8215,   # ← geofencing
        }]
    """
    matches = []

    # ── Validate ──────────────────────────────────────────────────────────────
    if not missing_person.photo:
        logger.warning(f"[Detection] No photo for {missing_person.name}")
        return matches

    if not cctv_video.video:
        logger.warning(f"[Detection] No video for CCTV id={cctv_video.id}")
        return matches

    photo_path = missing_person.photo.path
    video_path = cctv_video.video.path

    if not os.path.exists(photo_path):
        logger.error(f"[Detection] Photo file not found: {photo_path}")
        return matches

    if not os.path.exists(video_path):
        logger.error(f"[Detection] Video file not found: {video_path}")
        return matches

    if not _deepface_available():
        return matches

    # ── STEP 1: Embed the missing person photo ────────────────────────────────
    logger.info(f"[Detection] Embedding photo: {missing_person.name}")
    known_emb = _embed_file(photo_path)
    if known_emb is None:
        logger.error(f"[Detection] Could not embed photo: {photo_path}")
        return matches
    logger.info("[Detection] Known embedding ready ✅")

    # ── STEP 2: Load all video frames ────────────────────────────────────────
    logger.info(f"[Detection] Loading video: {video_path}")
    cap    = cv2.VideoCapture(video_path)
    frames = []
    fps    = cap.get(cv2.CAP_PROP_FPS) or 25
    while True:
        ret, f = cap.read()
        if not ret: break
        frames.append(f)
    cap.release()

    if not frames:
        logger.error("[Detection] Video has no readable frames")
        return matches
    logger.info(f"[Detection] {len(frames)} frames loaded @ {fps:.1f}fps")

    # ── STEP 3: Genetic Algorithm — pick best keyframes ───────────────────────
    logger.info("[Detection] Running Genetic Algorithm...")
    keyframe_indices = _ga_keyframes(frames)
    logger.info(f"[Detection] {len(keyframe_indices)} keyframes selected: {keyframe_indices}")

    # ── Prepare output folder ─────────────────────────────────────────────────
    from django.conf import settings as dj
    out_dir = os.path.join(dj.MEDIA_ROOT, FRAMES_OUTPUT_DIR)
    os.makedirs(out_dir, exist_ok=True)

    yolo = _get_yolo()   # None if best.pt missing → fallback mode

    # ── STEPS 4 & 5: YOLO face crop → DeepFace embed → cosine match ──────────
    for frame_idx in keyframe_indices:
        frame     = frames[frame_idx]
        timestamp = round(frame_idx / fps, 2)

        # ── Get face regions ──────────────────────────────────────────────────
        if yolo is not None:
            # YOLO mode: precise bounding boxes
            try:
                result = yolo(frame, verbose=False)
                boxes  = result[0].boxes.xyxy if result[0].boxes else []
            except Exception as e:
                logger.warning(f"[Detection] YOLO failed frame {frame_idx}: {e}")
                boxes = []

            if len(boxes) == 0:
                logger.debug(f"[Detection] Frame {frame_idx}: no faces (YOLO)")
                continue

            face_regions = []
            for box in boxes:
                x1, y1, x2, y2 = map(int, box)
                x1 = max(0, x1); y1 = max(0, y1)
                x2 = min(frame.shape[1], x2); y2 = min(frame.shape[0], y2)
                if x2 > x1 and y2 > y1:
                    face_regions.append((x1, y1, x2, y2))

        else:
            # Fallback mode: use full frame as the "face region"
            # DeepFace will find the face itself using its built-in detector
            logger.debug(f"[Detection] Frame {frame_idx}: fallback full-frame mode")
            face_regions = [(0, 0, frame.shape[1], frame.shape[0])]

        # ── Compare each face region ──────────────────────────────────────────
        for (x1, y1, x2, y2) in face_regions:
            crop = frame[y1:y2, x1:x2]

            if yolo is not None:
                # YOLO gave tight crop — use skip detector
                det_emb = _embed_array(crop)
            else:
                # Full frame — let DeepFace detect face itself
                tmp = "/tmp/_resq_fullframe.jpg"
                cv2.imwrite(tmp, crop)
                try:
                    from deepface import DeepFace
                    res     = DeepFace.represent(
                        img_path          = tmp,
                        model_name        = EMBEDDING_MODEL,
                        detector_backend  = "opencv",   # built-in detection
                        enforce_detection = False,
                    )
                    det_emb = res[0]["embedding"] if res else None
                except Exception as e:
                    logger.debug(f"[Detection] DeepFace full-frame failed: {e}")
                    det_emb = None
                try: os.remove(tmp)
                except: pass

            if det_emb is None:
                continue

            # Cosine distance
            dist       = cosine(det_emb, known_emb)
            confidence = round(max(0.0, min(100.0, (1.0 - dist) * 100.0)), 2)

            logger.info(
                f"[Detection] Frame {frame_idx} | "
                f"dist={dist:.3f} conf={confidence}% | "
                f"location={cctv_video.location}"
            )

            if dist < THRESHOLD:
                logger.info(
                    f"[Detection] ✅ MATCH FOUND — {missing_person.name} "
                    f"@ {cctv_video.location} | conf={confidence}%"
                )

                # ── Draw green bbox on saved frame ────────────────────────────
                annotated = frame.copy()
                if yolo is not None:
                    cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 255, 0), 3)
                cv2.putText(
                    annotated,
                    f"{missing_person.name}  {confidence}%",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.9, (0, 255, 0), 2,
                )

                fname    = f"match_{missing_person.reference_id}_{cctv_video.id}_f{frame_idx}.jpg"
                savepath = os.path.join(out_dir, fname)
                relpath  = os.path.join(FRAMES_OUTPUT_DIR, fname)
                cv2.imwrite(savepath, annotated)

                matches.append({
                    "frame_number":      frame_idx,
                    "timestamp_seconds": timestamp,
                    "confidence":        confidence,
                    "frame_path":        relpath,
                    # ── Geofencing data ────────────────────
                    "location":          cctv_video.location,
                    "latitude":          cctv_video.latitude,
                    "longitude":         cctv_video.longitude,
                })
                break   # one match per keyframe is enough

    logger.info(
        f"[Detection] Pipeline complete — "
        f"{missing_person.name} in '{cctv_video.location}': "
        f"{len(matches)} match(es)"
    )
    return matches


# ─────────────────────────────────────────────────────────────────────────────
# BACKWARD COMPAT WRAPPER (used by original run_face_detection view)
# ─────────────────────────────────────────────────────────────────────────────

def detect_faces_from_frames(missing_person, cctv_video):
    return [
        {"image_path": r["frame_path"], "confidence": r["confidence"]}
        for r in detect_person_in_video(missing_person, cctv_video)
    ]


# ─────────────────────────────────────────────────────────────────────────────
# QUICK SINGLE-IMAGE CHECK
# ─────────────────────────────────────────────────────────────────────────────

def compare_face_with_frame(photo_path: str, frame_path: str) -> dict:
    """One-shot comparison between two image files."""
    e1 = _embed_file(photo_path)
    e2 = _embed_file(frame_path)
    if e1 is None or e2 is None:
        return {"match_found": False, "confidence": 0.0}
    dist = cosine(e1, e2)
    conf = round(max(0.0, min(100.0, (1.0 - dist) * 100.0)), 2)
    return {"match_found": dist < THRESHOLD, "confidence": conf}