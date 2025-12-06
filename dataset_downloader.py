"""下载开源人脸数据集，默认使用 ORL 人脸库"""
import os
import zipfile
from pathlib import Path

import requests

import config

DATASET_URL = "https://www.cl.cam.ac.uk/Research/DTG/attarchive/pub/data/att_faces.zip"
ARCHIVE_PATH = Path(config.RAW_DATA_DIR) / "att_faces.zip"


def download_dataset():
    """拉取并解压数据集"""
    os.makedirs(config.RAW_DATA_DIR, exist_ok=True)
    if ARCHIVE_PATH.exists():
        print("[数据集] 压缩包已存在，跳过下载")
    else:
        print("[数据集] 开始下载 ORL 人脸库")
        response = requests.get(DATASET_URL, timeout=60)
        response.raise_for_status()
        ARCHIVE_PATH.write_bytes(response.content)
        print(f"[数据集] 下载完成，大小 {ARCHIVE_PATH.stat().st_size / 1024:.1f} KB")

    with zipfile.ZipFile(str(ARCHIVE_PATH), "r") as zf:
        zf.extractall(config.RAW_DATA_DIR)
    print("[数据集] 解压完成")


if __name__ == "__main__":
    download_dataset()
