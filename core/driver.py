# -*- coding: utf-8 -*-
"""Lớp giao tiếp với thiết bị thật.

Controller chỉ gọi driver.send(device_id, on). Hiện dùng SimDriver (không cần phần cứng).
Khi có mạch (ESP32 + relay 4 kênh...) chỉ cần viết thêm một lớp kế thừa BaseDriver
(gửi lệnh qua Serial / MQTT / HTTP) rồi đổi một dòng trong main.py - giao diện không phải sửa.
"""


class BaseDriver:
    name = "Base"

    def send(self, device_id, on):
        """Gửi lệnh bật/tắt. Trả về True nếu thiết bị đã nhận lệnh, False nếu lỗi."""
        raise NotImplementedError


class SimDriver(BaseDriver):
    name = "Mô phỏng (chưa nối phần cứng)"

    def send(self, device_id, on):
        return True
