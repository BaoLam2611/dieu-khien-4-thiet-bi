# -*- coding: utf-8 -*-
"""Bộ điều khiển trung tâm (nguồn sự thật duy nhất về trạng thái thiết bị).

Giao diện chỉ gọi các hàm ở đây và lắng nghe signal; mọi logic (bật/tắt, hẹn giờ, kịch bản,
thống kê điện năng, lưu trạng thái) nằm trong lớp này nên rất dễ kiểm thử và mở rộng.
"""
import json
import os
import time

from PyQt5 import QtCore

import config
from core.devices import DEVICES, SCENES


def fmt_duration(sec):
    sec = int(max(sec, 0))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return "%d:%02d:%02d" % (h, m, s) if h else "%02d:%02d" % (m, s)


class Controller(QtCore.QObject):
    state_changed = QtCore.pyqtSignal(str, bool, str)      # device_id, on, nguồn
    timer_changed = QtCore.pyqtSignal(str)                  # device_id
    logged = QtCore.pyqtSignal(str, str, str)               # giờ, nội dung, loại
    ticked = QtCore.pyqtSignal()                            # mỗi giây

    def __init__(self, driver, path=None, parent=None):
        super().__init__(parent)
        self.driver = driver
        self.path = path or config.STATE_FILE
        self.specs = {d.id: d for d in DEVICES}
        self.on = {d.id: False for d in DEVICES}
        self.on_seconds = {d.id: 0.0 for d in DEVICES}
        self.timers = {}                    # id -> {"action": bool, "deadline": epoch}
        self.price = float(config.PRICE_PER_KWH)
        self.speed = 1                      # hệ số tăng tốc thống kê (chỉ để demo)
        self.history = []                   # [(giờ, nội dung, loại)]
        self._last = time.time()
        self._last_emit = 0.0
        self._last_save = time.time()
        self._qt = QtCore.QTimer(self)
        self._qt.timeout.connect(self.tick)

    def start(self):
        self._last = time.time()
        self._last_emit = time.time()
        self._qt.start(250)                # kiểm tra 4 lần/giây để hẹn giờ chạy đúng giờ

    # ------------------------------------------------------------ nhật ký
    def log(self, msg, kind="info"):
        stamp = time.strftime("%H:%M:%S")
        self.history.append((stamp, msg, kind))
        del self.history[:-200]
        self.logged.emit(stamp, msg, kind)

    # ------------------------------------------------------------ bật / tắt
    def set_state(self, did, on, source="Thủ công"):
        if self.on[did] == on:
            return False
        spec = self.specs[did]
        try:
            ok = bool(self.driver.send(did, on))
        except Exception as e:                              # mất kết nối, lỗi cổng...
            ok = False
            self.log("Lỗi gửi lệnh tới %s: %s" % (spec.name, e), "error")
        if not ok:
            self.log("Không điều khiển được %s (thiết bị không phản hồi)." % spec.name, "error")
            return False
        self.on[did] = on
        self.log("%s: %s   [%s]" % (spec.name, "BẬT" if on else "TẮT", source), "on" if on else "off")
        self.state_changed.emit(did, on, source)
        self.save()
        return True

    def toggle(self, did, source="Thủ công"):
        return self.set_state(did, not self.on[did], source)

    def set_all(self, on, source="Thủ công"):
        n = sum(self.set_state(d.id, on, source) for d in DEVICES)
        if n == 0:
            self.log("Tất cả thiết bị đã %s sẵn." % ("bật" if on else "tắt"), "info")

    def count_on(self):
        return sum(self.on.values())

    # ------------------------------------------------------------ kịch bản
    def apply_scene(self, scene_id):
        scene = next(s for s in SCENES if s["id"] == scene_id)
        self.log("Kích hoạt kịch bản «%s»" % scene["name"], "scene")
        for did, want in scene["states"].items():
            if want is not None:
                self.set_state(did, want, "Kịch bản: " + scene["name"])

    # ------------------------------------------------------------ hẹn giờ
    def set_timer(self, did, action, seconds):
        self.timers[did] = {"action": bool(action), "deadline": time.time() + seconds}
        self.log("Hẹn giờ: %s sẽ %s sau %s" % (self.specs[did].name, "BẬT" if action else "TẮT", fmt_duration(seconds)), "timer")
        self.timer_changed.emit(did)
        self.save()

    def cancel_timer(self, did):
        if self.timers.pop(did, None) is not None:
            self.log("Đã hủy hẹn giờ của %s" % self.specs[did].name, "timer")
            self.timer_changed.emit(did)
            self.save()

    def remaining(self, did):
        t = self.timers.get(did)
        return max(t["deadline"] - time.time(), 0) if t else None

    # ------------------------------------------------------------ điện năng
    def energy_wh(self, did):
        return self.on_seconds[did] * self.specs[did].watts / 3600.0

    def total_wh(self):
        return sum(self.energy_wh(d.id) for d in DEVICES)

    def cost(self, wh):
        return wh / 1000.0 * self.price

    def reset_stats(self):
        for k in self.on_seconds:
            self.on_seconds[k] = 0.0
        self.log("Đã đặt lại thống kê điện năng.", "info")
        self.save()
        self.ticked.emit()

    # ------------------------------------------------------------ nhịp 1 giây
    def tick(self):
        now = time.time()
        dt = min(max(now - self._last, 0.0), 5.0)
        self._last = now
        for did, on in self.on.items():
            if on:
                self.on_seconds[did] += dt * self.speed
        for did, t in list(self.timers.items()):
            if now >= t["deadline"]:
                del self.timers[did]
                self.timer_changed.emit(did)
                if not self.set_state(did, t["action"], "Hẹn giờ"):
                    self.log("Hẹn giờ: %s đã ở trạng thái %s sẵn." % (self.specs[did].name, "bật" if t["action"] else "tắt"), "timer")
                self.save()
        if now - self._last_save >= config.AUTOSAVE_EVERY:
            self._last_save = now
            self.save()
        if now - self._last_emit >= 1.0:                    # giao diện chỉ cần cập nhật mỗi giây
            self._last_emit = now
            self.ticked.emit()

    # ------------------------------------------------------------ lưu / nạp
    def save(self):
        data = {"price": self.price,
                "devices": {d.id: {"on": self.on[d.id], "on_seconds": round(self.on_seconds[d.id], 2),
                                   "timer": self.timers.get(d.id)} for d in DEVICES}}
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, self.path)
        except OSError:
            pass

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            return False
        self.price = float(data.get("price", self.price))
        now = time.time()
        restored = 0
        for did, d in data.get("devices", {}).items():
            if did not in self.specs:
                continue
            self.on_seconds[did] = float(d.get("on_seconds", 0.0))
            if d.get("on"):
                try:
                    if self.driver.send(did, True):             # đồng bộ lại với thiết bị thật
                        self.on[did] = True
                        restored += 1
                except Exception:
                    pass
            t = d.get("timer")
            if t:
                if t["deadline"] > now:
                    self.timers[did] = {"action": bool(t["action"]), "deadline": float(t["deadline"])}
                else:
                    self.log("Hẹn giờ của %s đã hết hạn khi ứng dụng đang đóng (không thực hiện)." % self.specs[did].name, "timer")
        self.log("Đã khôi phục trạng thái lần trước (%d thiết bị đang bật)." % restored, "info")
        return True
