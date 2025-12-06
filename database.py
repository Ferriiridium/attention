"""数据库模块：负责初始化、写入与统计"""
import json
import os
import sqlite3
from datetime import datetime, date

import config
from encryption import encrypt_text, decrypt_text


def initialize_db():
    """初始化数据库"""
    os.makedirs(os.path.dirname(config.DB_PATH), exist_ok=True)
    with sqlite3.connect(config.DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_id TEXT,
                person_name TEXT,
                captured_at TEXT,
                status TEXT,
                liveness_passed INTEGER,
                info_encrypted BLOB,
                capture_path TEXT
            )
            """
        )
        conn.commit()
    print("[数据库] 初始化完成")


def record_attendance(person_id: str, person_name: str, location: dict,
                      liveness_passed: bool, is_late: bool, capture_path: str):
    """写入一条打卡记录"""
    info_text = json.dumps({
        "location": location,
        "capture_path": capture_path
    }, ensure_ascii=False)
    encrypted_info = encrypt_text(info_text)
    status = "迟到" if is_late else "正常" if liveness_passed else "失败"
    with sqlite3.connect(config.DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO attendance(person_id, person_name, captured_at, status,
                                   liveness_passed, info_encrypted, capture_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (person_id, person_name, datetime.now().isoformat(), status,
             int(liveness_passed), encrypted_info, capture_path)
        )
        conn.commit()
    print(f"[数据库] 已写入 {person_name} 的打卡结果：{status}")


def fetch_attendance_by_date(target_date: date):
    """按日期查询打卡"""
    start = datetime.combine(target_date, datetime.min.time()).isoformat()
    end = datetime.combine(target_date, datetime.max.time()).isoformat()
    with sqlite3.connect(config.DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT person_id, person_name, captured_at, status, liveness_passed,
                   info_encrypted
            FROM attendance
            WHERE captured_at BETWEEN ? AND ?
            ORDER BY captured_at
            """,
            (start, end)
        )
        rows = cursor.fetchall()
    print(f"[数据库] 查询 {target_date} 共 {len(rows)} 条记录")
    results = []
    for row in rows:
        location_blob = json.loads(decrypt_text(row[5]))
        results.append({
            "person_id": row[0],
            "person_name": row[1],
            "captured_at": row[2],
            "status": row[3],
            "liveness_passed": bool(row[4]),
            "location": location_blob.get("location", {})
        })
    return results


def get_missing_employees(target_date: date):
    """生成未打卡名单"""
    records = fetch_attendance_by_date(target_date)
    attended = {item["person_id"] for item in records}
    missing = []
    for pid, name in config.EMPLOYEE_LIST.items():
        if pid not in attended:
            missing.append({"person_id": pid, "person_name": name})
    print(f"[数据库] 未打卡人数：{len(missing)}")
    return missing


def get_late_employees(target_date: date):
    """查询迟到名单"""
    records = fetch_attendance_by_date(target_date)
    late = [rec for rec in records if rec["status"] == "迟到"]
    print(f"[数据库] 迟到人数：{len(late)}")
    return late
