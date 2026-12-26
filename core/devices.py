# -*- coding: utf-8 -*-
"""Khai báo 4 thiết bị và các kịch bản. Muốn đổi thiết bị chỉ cần sửa file này."""
from dataclasses import dataclass


@dataclass(frozen=True)
class DeviceSpec:
    id: str
    name: str
    kind: str      # lamp | fan | ac | pump  (quyết định hình icon)
    watts: float   # công suất tiêu thụ khi bật
    color: str     # màu nhấn


DEVICES = [
    DeviceSpec("lamp", "Đèn phòng khách", "lamp", 12, "#ffc83d"),
    DeviceSpec("fan", "Quạt trần", "fan", 60, "#2ecc71"),
    DeviceSpec("ac", "Điều hòa", "ac", 900, "#40a9ff"),
    DeviceSpec("pump", "Máy bơm nước", "pump", 250, "#b37feb"),
]

# True = bật, False = tắt, None = giữ nguyên
SCENES = [
    {"id": "home", "name": "Về nhà", "desc": "Bật đèn và quạt",
     "states": {"lamp": True, "fan": True, "ac": None, "pump": None}},
    {"id": "sleep", "name": "Đi ngủ", "desc": "Tắt hết, giữ nguyên điều hòa",
     "states": {"lamp": False, "fan": False, "ac": None, "pump": False}},
    {"id": "away", "name": "Rời nhà", "desc": "Tắt tất cả thiết bị",
     "states": {"lamp": False, "fan": False, "ac": False, "pump": False}},
]
