"""统计模块：输出未打卡、迟到等信息"""
from datetime import date
from typing import Dict

import config
import database


def generate_daily_report(target: date = None) -> Dict:
    """汇总每日情况并打印"""
    if target is None:
        target = date.today()
    print(f"[统计] 正在生成 {target} 的报表")
    records = database.fetch_attendance_by_date(target)
    missing = database.get_missing_employees(target)
    late = database.get_late_employees(target)
    summary = {
        "date": str(target),
        "total": len(records),
        "late": [item["person_name"] for item in late],
        "missing": [item["person_name"] for item in missing]
    }
    print(f"[统计] 今日打卡数：{summary['total']}")
    print(f"[统计] 迟到名单：{summary['late']}")
    print(f"[统计] 未打卡名单：{summary['missing']}")
    return summary
