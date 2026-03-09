"""
Test YOLOv8 + DeepFace detection pipeline.

Run:
  cd C:\Users\user\Desktop\main_resq\backend
  venv\Scripts\activate
  python test_detection.py
"""

import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'missing_student_tracker.settings')
django.setup()

from api.models import MissingPerson, CCTVVideo

print("=" * 65)
print("  YOLOV8 + DEEPFACE DETECTION TEST")
print("=" * 65)

# Pick first missing person with photo and first video
mp    = MissingPerson.objects.filter(photo__isnull=False).first()
video = CCTVVideo.objects.first()

if not mp:    print("❌ No missing person with photo"); exit()
if not video: print("❌ No CCTV video uploaded");     exit()

print(f"\n📷 Missing person : {mp.name}")
print(f"   Photo          : {mp.photo.path}")
print(f"   Photo exists   : {os.path.exists(mp.photo.path)}")
print(f"\n📹 CCTV video     : {video.location}")
print(f"   File           : {video.video.path}")
print(f"   File exists    : {os.path.exists(video.video.path)}")

# ── Check installs ─────────────────────────────────────────────
print("\n" + "-" * 65)
print("Checking dependencies...")

try:
    import numpy as np
    print(f"✅ NumPy {np.__version__}", "(⚠️ needs <2.0)" if int(np.__version__.split('.')[0]) >= 2 else "")
except: print("❌ NumPy not installed")

try:
    import cv2
    print(f"✅ OpenCV {cv2.__version__}")
except: print("❌ OpenCV not installed — pip install opencv-python")

try:
    from ultralytics import YOLO
    print("✅ Ultralytics (YOLOv8) installed")
except: print("❌ YOLOv8 not installed — pip install ultralytics")

try:
    import tensorflow as tf
    print(f"✅ TensorFlow {tf.__version__}")
except Exception as e: print(f"❌ TensorFlow error: {e}")

try:
    from deepface import DeepFace
    print("✅ DeepFace installed")
except Exception as e: print(f"❌ DeepFace error: {e}")

# ── Run actual test ────────────────────────────────────────────
print("\n" + "-" * 65)
print("Running YOLO + DeepFace on first 30 seconds of video...")
print("-" * 65)

try:
    import cv2
    from ultralytics import YOLO
    from deepface import DeepFace

    model = YOLO('yolov8n.pt')
    cap   = cv2.VideoCapture(video.video.path)
    fps   = cap.get(cv2.CAP_PROP_FPS) or 25
    sample_every = max(1, int(fps))

    frame_num = 0
    max_frames = int(fps * 30)  # test first 30 seconds

    print(f"\n{'Frame':>7} {'Time':>7} {'Persons':>8} {'Model':>12} {'Dist':>8} {'Thresh':>8} {'Match':>7}")
    print("-" * 65)

    found = False
    while frame_num < max_frames:
        ret, frame = cap.read()
        if not ret: break

        if frame_num % sample_every == 0:
            ts = frame_num / fps

            # YOLO detection
            results = model(frame, classes=[0], verbose=False)
            boxes   = results[0].boxes
            n_persons = len(boxes) if boxes is not None else 0

            if n_persons > 0:
                # Crop first person and test with DeepFace
                box       = boxes[0]
                x1,y1,x2,y2 = map(int, box.xyxy[0].tolist())
                crop      = frame[max(0,y1-20):min(frame.shape[0],y2+20),
                                  max(0,x1-20):min(frame.shape[1],x2+20)]

                tmp = 'test_crop_tmp.jpg'
                cv2.imwrite(tmp, crop)

                for df_model in ['Facenet512', 'Facenet', 'VGG-Face']:
                    try:
                        r = DeepFace.verify(
                            img1_path=mp.photo.path, img2_path=tmp,
                            model_name=df_model, detector_backend='opencv',
                            enforce_detection=False, silent=True,
                        )
                        dist   = r.get('distance', 1.0)
                        thresh = r.get('threshold', 0.6)
                        match  = r.get('verified', False) or dist <= thresh * 1.15
                        print(f"{frame_num:>7} {ts:>6.1f}s {n_persons:>8} {df_model:>12} {dist:>8.4f} {thresh:>8.4f} {'✅ YES' if match else '❌ no':>7}")
                        if match:
                            found = True
                            break
                    except Exception as e:
                        print(f"{frame_num:>7} {ts:>6.1f}s {n_persons:>8} {df_model:>12} {'ERROR':>8}")

                if os.path.exists(tmp):
                    os.remove(tmp)
            else:
                print(f"{frame_num:>7} {ts:>6.1f}s {n_persons:>8} {'—':>12} {'—':>8} {'—':>8} {'—':>7}")

        frame_num += 1

    cap.release()
    print("-" * 65)
    if found:
        print("\n✅ SUCCESS — Detection will work!")
    else:
        print("\n❌ No match found. Check:")
        print("   1. Is the person's face clearly visible in the video?")
        print("   2. Is the reference photo a clear front-facing shot?")
        print("   3. Try increasing threshold in detection_service.py (line: threshold * 1.15 → 1.3)")

except Exception as e:
    import traceback
    print(f"\n❌ Test failed: {e}")
    traceback.print_exc()

print("\n" + "=" * 65)