import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'missing_student_tracker.settings')
django.setup()

from api.models import MissingPerson, CCTVVideo

print("=" * 60)
print("DETECTION DIAGNOSIS")
print("=" * 60)

# Show all missing persons with photos
print("\n📋 Missing Persons:")
for mp in MissingPerson.objects.all():
    photo_exists = os.path.exists(mp.photo.path) if mp.photo else False
    print(f"  [{mp.reference_id}] {mp.name}")
    print(f"    Photo: {mp.photo.path if mp.photo else 'NONE'}")
    print(f"    Photo exists: {photo_exists}")
    print(f"    Status: {mp.status}")

print("\n📹 CCTV Videos:")
for v in CCTVVideo.objects.all():
    video_exists = os.path.exists(v.video.path) if v.video else False
    print(f"  [{v.id}] {v.location}")
    print(f"    Video: {v.video.path if v.video else 'NONE'}")
    print(f"    Video exists: {video_exists}")

# Test DeepFace with the actual files
try:
    from deepface import DeepFace
    print("\n✅ DeepFace is installed")
    
    mp    = MissingPerson.objects.filter(photo__isnull=False).first()
    video = CCTVVideo.objects.first()
    
    if mp and mp.photo and os.path.exists(mp.photo.path):
        import cv2
        
        if video and video.video and os.path.exists(video.video.path):
            cap = cv2.VideoCapture(video.video.path)
            ret, frame = cap.read()
            cap.release()
            
            if ret:
                tmp = 'test_frame.jpg'
                cv2.imwrite(tmp, frame)
                
                print(f"\n🔍 Testing DeepFace:")
                print(f"  Reference: {mp.photo.path}")
                print(f"  Test frame: {tmp}")
                
                for model in ['VGG-Face', 'Facenet', 'OpenFace']:
                    try:
                        result = DeepFace.verify(
                            img1_path=mp.photo.path,
                            img2_path=tmp,
                            model_name=model,
                            enforce_detection=False,
                            silent=True,
                        )
                        print(f"  {model}: distance={result['distance']:.4f} threshold={result['threshold']:.4f} verified={result['verified']}")
                    except Exception as e:
                        print(f"  {model}: ERROR - {e}")
                
                os.remove(tmp)
            else:
                print("\n⚠️ Could not read first frame from video")
        else:
            print("\n⚠️ No CCTV video found or file missing")
    else:
        print("\n⚠️ No missing person with photo found")

except ImportError:
    print("\n❌ DeepFace NOT installed")
    print("Install with: pip install deepface")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)