"""地点检测模块：通过IP接口获取地理位置信息"""
import requests

import config


def fetch_location():
    """访问开放接口返回城市信息"""
    print("[定位] 正在请求定位接口")
    resp = requests.get(config.GEOLOCATION_ENDPOINT, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    location = {
        "country": data.get("country"),
        "city": data.get("city"),
        "lat": data.get("lat"),
        "lon": data.get("lon"),
        "ip": data.get("query")
    }
    print(f"[定位] 获取到位置：{location}")
    return location
