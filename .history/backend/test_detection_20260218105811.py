"""
Test YOLOv8 + DeepFace detection pipeline.

Run:
  cd backend folder
  activate venv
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

if not mp:    
    print("No missing person with photo")
    exit()
if not video: 
    print("No CCTV video uploaded")
    exit()

print(f"\nMissing person : {mp.name}")
print(f"Photo          : {mp.photo.path}")
print(f"Photo exists   : {os.path.exists(mp.photo.path)}")
print(f"\nCCTV video     : {video.location}")
print(f"File           : {video.video.path}")
print(f"File exists    : {os.path.exists(video.video.path)}")

# Check installs
print("\n" + "-" * 65)
print("Checking dependencies...")

try:
    import numpy as np
    v = np.__version__
    ok = int(v.split('.')[0]) < 2
    print(f"{'OK' if ok else 'BAD'} NumPy {v}")
except: 
    print("MISSING NumPy")

try:
    import cv2
    print(f"OK OpenCV {cv2.__version__}")
except: 
    print("MISSING OpenCV")

try:
    from ultralytics import YOLO
    print("OK YOLOv8")
except: 
    print("MISSING YOLOv8")

try:
    import tensorflow as tf
    print(f"OK TensorFlow {tf.__version__}")
except Exception as e: 
    print(f"BAD TensorFlow: {e}")

try:
    from deepface import DeepFace
    print("OK DeepFace")
except Exception as e: 
    print(f"BAD DeepFace: {e}")

# Run actual test
print("\n" + "-" * 65)
print("Running detection on first 30 seconds...")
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
    max_frames = int(fps * 30)

    print(f"\n{'Frame':>7} {'Time':>7} {'Persons':>8} {'Model':>12} {'Dist':>8} {'Thresh':>8} {'Match':>7}")
    print("-" * 65)

    found = False
    while frame_num < max_frames:
        ret, frame = cap.read()
        if not ret: 
            break

        if frame_num % sample_every == 0:
            ts = frame_num / fps

            # YOLO detection
            results = model(frame, classes=[0], verbose=False)
            boxes   = results[0].boxes
            n_persons = len(boxes) if boxes is not None else 0

            if n_persons > 0:
                # Crop first person
                box = boxes[0]
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                crop = frame[max(0, y1-20):min(frame.shape[0], y2+20),
                             max(0, x1-20):min(frame.shape[1], x2+20)]

                tmp = 'test_crop_tmp.jpg'
                cv2.imwrite(tmp, crop)

                for df_model in ['Facenet512', 'Facenet', 'VGG-Face']:
                    try:
                        r = DeepFace.verify(
                            img1_path=mp.photo.path, 
                            img2_path=tmp,
                            model_name=df_model, 
                            detector_backend='opencv',
                            enforce_detection=False, 
                            silent=True,
                        )
                        dist   = r.get('distance', 1.0)
                        thresh = r.get('threshold', 0.6)
                        match  = r.get('verified', False) or dist <= thresh * 1.15
                        
                        status = 'YES' if match else 'no'
                        print(f"{frame_num:>7} {ts:>6.1f}s {n_persons:>8} {df_model:>12} {dist:>8.4f} {thresh:>8.4f} {status:>7}")
                        
                        if match:
                            found = True
                            break
                    except Exception as e:
                        print(f"{frame_num:>7} {ts:>6.1f}s {n_persons:>8} {df_model:>12} ERROR")

                if os.path.exists(tmp):
                    os.remove(tmp)
            else:
                print(f"{frame_num:>7} {ts:>6.1f}s {n_persons:>8}")

        frame_num += 1

    cap.release()
    print("-" * 65)
    
    if found:
        print("\nSUCCESS - Detection will work!")
    else:
        print("\nNo match found. Check:")
        print("  1. Person face clearly visible in video?")
        print("  2. Reference photo is clear front-facing?")
        print("  3. Increase threshold in detection_service.py")

except Exception as e:
    import traceback
    print(f"\nTest failed: {e}")
    traceback.print_exc()

print("\n" + "=" * 65)