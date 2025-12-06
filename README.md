# 简易动态人脸打卡系统

本项目使用 **Python + OpenCV** 打造动态人脸识别打卡流程，结合活体检测、地理位置记录、模拟上传与统计报表，解决传统考勤痛点。系统默认使用 ORL 开源数据集进行训练，并通过加密数据库保存打卡记录。

## 功能概览
- OpenCV + LBPH 深度特征提取训练
- 摄像头/视频流实时识别
- 简单运动差分活体检测，防止代打卡
- IP 地理定位与本地上传日志
- SQLite + Fernet 加密存储
- 自动生成迟到、未打卡名单

## 快速开始
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

1. **下载数据集**
```bash
python dataset_downloader.py
```

2. **训练模型**
```bash
python face_training.py
```

3. **运行打卡系统**
```bash
python attendance_system.py --headless --max-frames 300
```

> 运行时，按 `q` 可退出窗口模式。`--video` 可改为离线视频文件。

## 目录结构
```
config.py                # 全局配置
dataset_downloader.py    # ORL 数据集下载脚本
encryption.py            # Fernet 加密工具
database.py              # SQLite 打卡记录
face_training.py         # 模型训练
golocation.py            # IP 定位
liveness.py              # 活体检测
attendance_system.py     # 主程序
reporting.py             # 统计汇总
uploader.py              # 模拟上传
requirements.txt         # 依赖
```

## 统计输出
执行结束后自动调用 `reporting.generate_daily_report`，终端输出当天的：
- 总打卡次数
- 迟到名单
- 未打卡名单

## 扩展建议
1. 将 `upload_record` 改为真正的 HTTP 接口并处理返回值。
2. 更换为更精确的深度学习人脸特征（如 FaceNet/ArcFace）。
3. 使用更严格的活体检测（眨眼、红外、深度图）。
4. 引入 GUI/网页前端展示打卡统计。
