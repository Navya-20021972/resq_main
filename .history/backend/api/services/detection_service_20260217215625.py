"""
api/services/detection_service.py

Pipeline:
  1. YOLOv8  → detects persons in each video frame (bounding boxes)
  2. DeepFace → verifies if cropped person face matches reference photo

Install:
  pip install "numpy<2" --force-reinstall
  pip install tensorflow==2.13.0
  pip install deepface==0.0.79
  pip install ultralytics
  pip install opencv-python
"""

import os
import uuid
import logging

logger = logging.getLogger(__name__)


def detect_person_in_video(missing_person, cctv_video):
    """Entry point called from views.py"""
    try:
        import cv2
        from ultralytics import YOLO
        from deepface import DeepFace
        return _run_yolo_deepface(missing_person, cctv_video, YOLO, DeepFace, cv2)
    except ImportError as e:
        logger.error(f"Import error: {e}")
        logger.error("Run fix_and_install.bat first")
        return []
    except Exception as e:
        logger.error(f"Detection error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return []


def _run_yolo_deepface(missing_person, cctv_video, YOLO, DeepFace, cv2):
    ref_path = missing_person.photo.path
    vid_path = cctv_video.video.path

    logger.info(f"Reference : {ref_path}")
    logger.info(f"Video     : {vid_path}")

    if not os.path.exists(ref_path):
        logger.error("Reference photo not found")
        return []

    # ── Load YOLOv8 model (downloads automatically on first run) ──
    logger.info("Loading YOLOv8 model...")
    model = YOLO('yolov8n.pt')  # nano = fastest, use yolov8s.pt for better accuracy
    logger.info("YOLOv8 loaded")

    # ── Open video ─────────────────────────────────────────
    cap = cv2.VideoCapture(vid_path)
    if not cap.isOpened():
        logger.error(f"Cannot open video: {vid_path}")
        return []

    fps          = cap.get(cv2.CAP_PROP_FPS) or 25
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    sample_every = max(1, int(fps * 1.0))  # check every 1 second

    logger.info(f"Video: {total_frames} frames @ {fps:.1f}fps")
    logger.info(f"Sampling every {sample_every} frames (~1 per second)")

    from django.conf import settings
    frames_dir = os.path.join(settings.MEDIA_ROOT, 'detected_frames')
    os.makedirs(frames_dir, exist_ok=True)

    # DeepFace models to try
    DEEPFACE_MODELS = ['Facenet512', 'Facenet', 'VGG-Face']

    best = {'confidence': 0.0, 'frame': None, 'frame_num': 0, 'ts': 0.0}
    frame_num = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_num % sample_every == 0:
            ts = round(frame_num / fps, 2)
            logger.info(f"--- Checking frame {frame_num} ({ts}s) ---")

            try:
                # ── Step 1: YOLOv8 person detection ───────────
                results = model(frame, classes=[0], verbose=False)
                # class 0 = person in COCO dataset

                boxes = results[0].boxes
                person_count = len(boxes) if boxes is not None else 0
                logger.info(f"YOLOv8: {person_count} person(s) detected")

                if person_count == 0:
                    frame_num += 1
                    continue

                # ── Step 2: For each detected person, crop & verify ──
                for i, box in enumerate(boxes):
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                    yolo_conf       = float(box.conf[0])

                    # Add padding around bounding box
                    pad = 20
                    h, w = frame.shape[:2]
                    x1 = max(0, x1 - pad)
                    y1 = max(0, y1 - pad)
                    x2 = min(w, x2 + pad)
                    y2 = min(h, y2 + pad)

                    person_crop = frame[y1:y2, x1:x2]

                    if person_crop.size == 0:
                        continue

                    logger.info(f"  Person {i+1}: YOLO conf={yolo_conf:.2f}, box=({x1},{y1},{x2},{y2})")

                    # Save crop temporarily for DeepFace
                    tmp_path = os.path.join(frames_dir, f'_tmp_{uuid.uuid4().hex[:6]}.jpg')
                    cv2.imwrite(tmp_path, person_crop)

                    # ── Step 3: DeepFace verification ─────────
                    matched    = False
                    confidence = 0.0

                    for df_model in DEEPFACE_MODELS:
                        try:
                            result = DeepFace.verify(
                                img1_path        = ref_path,
                                img2_path        = tmp_path,
                                model_name       = df_model,
                                detector_backend = 'opencv',
                                enforce_detection= False,
                                align            = True,
                                silent           = True,
                            )

                            distance  = result.get('distance',  1.0)
                            threshold = result.get('threshold', 0.6)
                            verified  = result.get('verified',  False)

                            # Confidence score
                            conf = max(0.0, 1.0 - (distance / threshold)) if threshold > 0 else 0.0

                            logger.info(
                                f"    DeepFace [{df_model}]: "
                                f"dist={distance:.4f} thresh={threshold:.4f} "
                                f"verified={verified} conf={conf:.3f}"
                            )

                            # Accept if verified OR within 15% of threshold
                            if verified or distance <= threshold * 1.15:
                                matched    = True
                                confidence = max(conf, 0.60)
                                logger.info(f"    ✅ FACE MATCH with {df_model}!")
                                break

                        except Exception as df_err:
                            logger.warning(f"    DeepFace [{df_model}] error: {df_err}")
                            continue
                        finally:
                            if os.path.exists(tmp_path):
                                try: os.remove(tmp_path)
                                except: pass

                    if matched and confidence > best['confidence']:
                        best['confidence'] = confidence
                        best['frame']      = frame.copy()
                        best['frame_num']  = frame_num
                        best['ts']         = ts

                        # Draw box on saved frame
                        cv2.rectangle(best['frame'], (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv2.putText(
                            best['frame'],
                            f"MATCH {confidence:.0%}",
                            (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2
                        )

                        if confidence >= 0.75:
                            logger.info(f"Strong match ({confidence:.1%}) — stopping")
                            cap.release()
                            return _save_and_return(best, frames_dir, cv2, fps)

            except Exception as frame_err:
                logger.warning(f"Frame {frame_num} processing error: {frame_err}")

        frame_num += 1

    cap.release()

    THRESHOLD = 0.50
    logger.info(f"Scan complete. Best confidence: {best['confidence']:.4f} (threshold={THRESHOLD})")

    if best['confidence'] >= THRESHOLD and best['frame'] is not None:
        return _save_and_return(best, frames_dir, cv2, fps)

    logger.info("No match found above threshold")
    return []


def _save_and_return(best, frames_dir, cv2, fps):
    """Save the best matched frame and return result dict."""
    match_name = f'match_{uuid.uuid4().hex[:8]}.jpg'
    match_path = os.path.join(frames_dir, match_name)
    cv2.imwrite(match_path, best['frame'])

    logger.info(f"✅ Match saved: {match_path}")
    return [{
        'frame_path':        f'detected_frames/{match_name}',
        'confidence':        round(best['confidence'], 3),
        'frame_number':      best['frame_num'],
        'timestamp_seconds': best['ts'],
    }]