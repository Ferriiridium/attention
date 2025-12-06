"""活体检测：使用简单运动差分防止代打卡"""
import cv2
import numpy as np

import config


class MotionLiveness:
    """基于人脸ROI差分的简易活体检测器"""

    def __init__(self):
        self.prev_roi = None
        self.passed_frames = 0

    def update(self, gray_frame, bbox):
        """输入灰度帧与人脸框，返回是否通过"""
        x, y, w, h = bbox
        roi = gray_frame[y:y + h, x:x + w]
        roi = cv2.resize(roi, (200, 200))
        if self.prev_roi is None:
            self.prev_roi = roi
            print("[活体] 收集第一帧")
            return False
        diff = cv2.absdiff(self.prev_roi, roi)
        score = float(np.mean(diff))
        print(f"[活体] 当前差分得分：{score:.2f}")
        self.prev_roi = roi
        if score > config.LIVENESS_THRESHOLD:
            self.passed_frames += 1
        else:
            self.passed_frames = max(self.passed_frames - 1, 0)
        print(f"[活体] 连续有效帧：{self.passed_frames}")
        return self.passed_frames >= config.LIVENESS_FRAMES

    def reset(self):
        """重置内部状态"""
        self.prev_roi = None
        self.passed_frames = 0
        print("[活体] 状态已重置")
