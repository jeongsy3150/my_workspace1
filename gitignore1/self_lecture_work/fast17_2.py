
import numpy as np
import cv2
import mediapipe as mp
from pathlib import Path
from fastapi import FastAPI, UploadFile, HTTPException
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# 서버 시작 전에 추론기를 한 번만 만든다
model_path = Path(__file__).resolve().parent / "model" / "efficientnet_lite2_int8.tflite"
base_options = python.BaseOptions(model_asset_path=str(model_path))
options = vision.ImageClassifierOptions(base_options=base_options, max_results=3)
classifier = vision.ImageClassifier.create_from_options(options)

app = FastAPI()


@app.post("/uploadfile/")
def create_upload_file(file: UploadFile):
    # 1. 업로드된 파일 읽기 (바이너리)
    contents = file.file.read()

    # 2. 바이너리 → 1차원 배열 → 이미지(BGR) 복원
    nparr = np.frombuffer(contents, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail="이미지 파일만 업로드할 수 있습니다.")

    # 3. OpenCV(BGR) → MediaPipe(RGB) 이미지
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)

    # 4. 추론
    result = classifier.classify(image)

    # 5. 결과 정리 (점수 높은 순)
    categories = result.classifications[0].categories
    return [
        {"label": c.category_name, "score": round(c.score, 3)}
        for c in categories
    ]
