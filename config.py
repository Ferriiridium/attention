"""配置模块：集中管理路径、数据库、模型等信息"""
import os
from datetime import time

# 根目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 数据集与模型路径
RAW_DATA_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, "data", "processed")
MODEL_PATH = os.path.join(BASE_DIR, "models", "lbph_face_model.xml")

# 数据库路径与密钥存放路径
DB_PATH = os.path.join(BASE_DIR, "db", "attendance.db")
SECRET_KEY_PATH = os.path.join(BASE_DIR, "db", "secret.key")

# 打卡基本配置
EMPLOYEE_LIST = {
    "s1": "赵一",
    "s2": "钱二",
    "s3": "孙三",
    "s4": "李四"
}

# 设置上班时间，用于统计迟到
WORK_START_TIME = time(hour=9, minute=0)

# 模拟上传的目标文件，用来替代真实接口
UPLOAD_LOG = os.path.join(BASE_DIR, "logs", "upload_log.jsonl")

# 活体检测相关参数
LIVENESS_FRAMES = 5  # 需要检测的连续帧数
LIVENESS_THRESHOLD = 25.0  # 简单运动差分阈值

# 摄像头索引
CAMERA_INDEX = 0

# 地理位置接口
GEOLOCATION_ENDPOINT = "http://ip-api.com/json/"
