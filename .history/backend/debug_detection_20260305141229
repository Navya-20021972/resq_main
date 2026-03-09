"""
Run this to find the exact error:
    python manage.py shell < debug_detection.py

Place this file next to manage.py
"""
import traceback

print("=" * 60)
print("STEP 1: Check models exist in DB")
print("=" * 60)
from api.models import MissingPerson, CCTVVideo, Detection

mp_count   = MissingPerson.objects.count()
cctv_count = CCTVVideo.objects.count()
print(f"MissingPersons: {mp_count}")
print(f"CCTVVideos:     {cctv_count}")

if mp_count == 0:
    print("❌ No MissingPerson records! Submit a report first.")
    exit()
if cctv_count == 0:
    print("❌ No CCTVVideo records! Upload a video first.")
    exit()

mp   = MissingPerson.objects.last()
cctv = CCTVVideo.objects.last()

print(f"\nPerson : {mp.name}  |  ref={mp.reference_id}")
print(f"Photo  : {mp.photo}")
print(f"CCTV   : {cctv.location}  |  id={cctv.id}")
print(f"Video  : {cctv.video}")

print("\n" + "=" * 60)
print("STEP 2: Check files exist on disk")
print("=" * 60)
import os
photo_ok = mp.photo and os.path.exists(mp.photo.path)
video_ok = cctv.video and os.path.exists(cctv.video.path)
print(f"Photo file exists: {photo_ok}  →  {mp.photo.path if mp.photo else 'NO PHOTO'}")
print(f"Video file exists: {video_ok}  →  {cctv.video.path if cctv.video else 'NO VIDEO'}")

if not photo_ok:
    print("❌ Photo file missing from disk!")
if not video_ok:
    print("❌ Video file missing from disk!")

print("\n" + "=" * 60)
print("STEP 3: Check Python packages")
print("=" * 60)

def check(pkg, import_name=None):
    try:
        __import__(import_name or pkg)
        print(f"✅ {pkg}")
        return True
    except ImportError:
        print(f"❌ {pkg}  →  pip install {pkg}")
        return False

check("deepface")
check("ultralytics")
check("scipy")
check("cv2", "cv2")
check("numpy")

print("\n" + "=" * 60)
print("STEP 4: Check YOLO model")
print("=" * 60)
yolo_path = os.path.join("api", "services", "models", "best.pt")
if os.path.exists(yolo_path):
    print(f"✅ YOLO model found: {yolo_path}")
else:
    print(f"⚠️  YOLO model NOT found at: {yolo_path}")
    print("   Detection will run in FALLBACK mode (DeepFace only, no YOLO)")

print("\n" + "=" * 60)
print("STEP 5: Import detection service")
print("=" * 60)
try:
    from api.services.detection_service import detect_person_in_video
    print("✅ detection_service imported successfully")
except Exception as e:
    print(f"❌ Import failed: {e}")
    traceback.print_exc()
    exit()

print("\n" + "=" * 60)
print("STEP 6: Run detection pipeline")
print("=" * 60)
if photo_ok and video_ok:
    try:
        print(f"Running detect_person_in_video({mp.name}, {cctv.location})...")
        results = detect_person_in_video(mp, cctv)
        print(f"\n{'✅ MATCH FOUND' if results else '❌ No match'}")
        print(f"Results: {results}")
    except Exception as e:
        print(f"❌ Detection error: {e}")
        traceback.print_exc()
else:
    print("⚠️  Skipping — fix file issues above first")

print("\n" + "=" * 60)
print("DONE")
print("=" * 60)