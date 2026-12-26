# -*- coding: utf-8 -*-
"""Cấu hình chung của ứng dụng."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE_DIR, "data", "state.json")

APP_TITLE = "ĐIỀU KHIỂN THIẾT BỊ"
STUDENT = "Sinh viên: Phạm Ngọc Bảo Lâm  -  MSSV: 24119151"

PRICE_PER_KWH = 2500          # đồng / kWh (giá tạm tính, chỉnh được trong app)
AUTOSAVE_EVERY = 10           # lưu thống kê điện năng sau mỗi N giây
