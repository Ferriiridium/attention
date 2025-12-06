"""训练人脸识别模型：使用 ORL 数据集，输出 LBPH 模型"""
import json
import os
from pathlib import Path

import cv2
import numpy as np

import config


CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
FACE_CASCADE = cv2.CascadeClassifier(CASCADE_PATH)


def load_images(dataset_dir: str):
    """遍历数据集，返回灰度图与标签"""
    faces = []
    labels = []
    label_map = {}
    label_id = 0
    for person_dir in sorted(Path(dataset_dir).glob("s*")):
        if not person_dir.is_dir():
            continue
        label_map[label_id] = person_dir.name
        for img_path in sorted(person_dir.glob("*.pgm")):
            img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue
            faces_rect = FACE_CASCADE.detectMultiScale(img, scaleFactor=1.1, minNeighbors=3)
            if len(faces_rect) == 0:
                continue
            for (x, y, w, h) in faces_rect:
                face_roi = img[y:y + h, x:x + w]
                face_resized = cv2.resize(face_roi, (200, 200))
                faces.append(face_resized)
                labels.append(label_id)
        label_id += 1
    print(f"[训练] 收集到 {len(faces)} 张样本")
    return faces, labels, label_map


def train_model():
    """执行训练"""
    dataset_folder = Path(config.RAW_DATA_DIR)
    if not dataset_folder.exists():
        raise FileNotFoundError("未找到数据集，请先运行 dataset_downloader.py")

    faces, labels, label_map = load_images(str(dataset_folder))
    if not faces:
        raise RuntimeError("没有可用的人脸样本")

    recognizer = cv2.face.LBPHFaceRecognizer_create(radius=1, neighbors=8, grid_x=8, grid_y=8)
    recognizer.train(faces, np.array(labels))
    os.makedirs(os.path.dirname(config.MODEL_PATH), exist_ok=True)
    recognizer.write(config.MODEL_PATH)
    print(f"[训练] 模型已保存到 {config.MODEL_PATH}")

    os.makedirs(config.PROCESSED_DATA_DIR, exist_ok=True)
    label_map_path = Path(config.PROCESSED_DATA_DIR) / "label_map.json"
    label_map_path.write_text(json.dumps(label_map, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[训练] 标签映射写入 {label_map_path}")


if __name__ == "__main__":
    train_model()
