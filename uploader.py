"""上传模块：这里模拟调用接口，写入到本地日志"""
import json
import os
from datetime import datetime

import config


def upload_record(payload: dict):
    """模拟上传，写入 JSON Lines"""
    os.makedirs(os.path.dirname(config.UPLOAD_LOG), exist_ok=True)
    payload = {**payload, "uploaded_at": datetime.now().isoformat()}
    with open(config.UPLOAD_LOG, "a", encoding="utf-8") as log_file:
        log_file.write(json.dumps(payload, ensure_ascii=False) + "\n")
    print("[上传] 已写入模拟上传日志")
