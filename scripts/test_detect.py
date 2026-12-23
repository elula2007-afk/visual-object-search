import os
import glob
from PIL import Image
from ultralytics import YOLO

# 1. טעינת המודל המוכן מראש (יירד אוטומטית בהרצה הראשונה)
model = YOLO('yolo11n.pt')

# 2. בחירת 20 התמונות הראשונות לבדיקה
image_paths = sorted(glob.glob('data/val2017/*.jpg'))[:20]
os.makedirs('data/crops', exist_ok=True)

object_id = 1
for img_path in image_paths:
    img = Image.open(img_path).convert('RGB')
    # הרצת הזיהוי עם סף ביטחון 0.35
    results = model.predict(img_path, conf=0.35, verbose=False)
    
    for result in results:
        for box in result.boxes:
            # חילוץ קואורדינטות המלבן (x1, y1, x2, y2)
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            width = x2 - x1
            height = y2 - y1
            
            # סינון אובייקטים קטנים מדי (פחות מ-24 פיקסלים)
            if width < 24 or height < 24:
                continue
                
            # חיתוך האובייקט מהתמונה המקורית ושמירתו
            crop = img.crop((x1, y1, x2, y2))
            class_name = model.names[int(box.cls[0])]
            crop_filename = f"obj_{object_id:06d}_{class_name}.jpg"
            crop.save(os.path.join('data/crops', crop_filename))
            object_id += 1

print(f"סיימנו! נחתכו ונשמרו {object_id - 1} אובייקטים מתוך 20 תמונות.")
