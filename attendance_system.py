"""主程序：集成人脸识别、活体检测、地点上传、统计"""
import argparse
import json
from datetime import datetime, date
import os

import cv2

import config
import database
import geolocation
import reporting
import uploader
from liveness import MotionLiveness


CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
FACE_DETECTOR = cv2.CascadeClassifier(CASCADE_PATH)


def load_label_map():
    """读取标签映射文件"""
    label_map_file = os.path.join(config.PROCESSED_DATA_DIR, "label_map.json")
    if not os.path.exists(label_map_file):
        raise FileNotFoundError("缺少 label_map.json，请先训练模型")
    with open(label_map_file, "r", encoding="utf-8") as f:
        print("[系统] 载入标签映射")
        return json.load(f)


def resolve_name(person_id: str) -> str:
    """将编号映射为中文名"""
    return config.EMPLOYEE_LIST.get(person_id, f"访客_{person_id}")


def create_capture(video_path: str = None):
    """构建视频流"""
    if video_path:
        print(f"[系统] 使用视频文件：{video_path}")
        return cv2.VideoCapture(video_path)
    print(f"[系统] 打开摄像头 {config.CAMERA_INDEX}")
    return cv2.VideoCapture(config.CAMERA_INDEX)


def main(video: str = None, headless: bool = False, max_frames: int = 500):
    database.initialize_db()
    label_map = load_label_map()
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(config.MODEL_PATH)
    print("[系统] 模型加载完成")

    cap = create_capture(video)
    if not cap.isOpened():
        raise RuntimeError("无法打开视频流")

    liveness_trackers = {}
    recorded_people = set()
    frame_count = 0

    while frame_count < max_frames:
        ret, frame = cap.read()
        if not ret:
            print("[系统] 视频读取结束")
            break
        frame_count += 1
        print(f"[系统] 处理帧 {frame_count}")
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = FACE_DETECTOR.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        print(f"[识别] 检测到 {len(faces)} 张人脸")

        for (x, y, w, h) in faces:
            face_roi = gray[y:y + h, x:x + w]
            face_resized = cv2.resize(face_roi, (200, 200))
            label_id, confidence = recognizer.predict(face_resized)
            person_id = label_map.get(str(label_id), f"s{label_id}")
            person_name = resolve_name(person_id)
            print(f"[识别] {person_name} 置信度 {confidence:.2f}")

            if confidence > 90:
                print("[识别] 置信度过低，判定为未知")
                continue

            tracker = liveness_trackers.setdefault(person_id, MotionLiveness())
            live_pass = tracker.update(gray, (x, y, w, h))
            if not live_pass:
                continue

            if person_id in recorded_people:
                print(f"[识别] {person_name} 已打卡，跳过重复记录")
                continue

            now = datetime.now()
            is_late = now.time() > config.WORK_START_TIME
            location = geolocation.fetch_location()
            os.makedirs("logs", exist_ok=True)
            capture_path = os.path.join("logs", f"{person_id}_{now.strftime('%Y%m%d_%H%M%S')}.jpg")
            cv2.imwrite(capture_path, frame)
            database.record_attendance(person_id, person_name, location, True, is_late, capture_path)
            uploader.upload_record({
                "person_id": person_id,
                "person_name": person_name,
                "captured_at": now.isoformat(),
                "location": location,
                "late": is_late
            })
            recorded_people.add(person_id)
            tracker.reset()

        if not headless:
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.imshow("attendance", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("[系统] 用户主动退出")
                break

    cap.release()
    if not headless:
        cv2.destroyAllWindows()
    reporting.generate_daily_report(date.today())
    print("[系统] 运行结束")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="简易动态人脸打卡系统")
    parser.add_argument("--video", help="可选：使用视频文件而非摄像头", default=None)
    parser.add_argument("--headless", action="store_true", help="不显示OpenCV窗口")
    parser.add_argument("--max-frames", type=int, default=500, help="最多处理的帧数")
    args = parser.parse_args()

    main(video=args.video, headless=args.headless, max_frames=args.max_frames)
