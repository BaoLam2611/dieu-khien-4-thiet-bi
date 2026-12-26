# -*- coding: utf-8 -*-
"""Icon thiết bị tự vẽ bằng QPainter, có hoạt ảnh khi bật (đèn sáng dần, quạt quay, gió lạnh, nước chảy)."""
import math

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import Qt, QPointF, QRectF

from ui.toggle import mix

OFF_LINE = QtGui.QColor("#3f506e")
OFF_FILL = QtGui.QColor("#1a2434")
WATER = QtGui.QColor("#4cc3ff")


class DeviceIcon(QtWidgets.QWidget):
    clicked = QtCore.pyqtSignal()

    def __init__(self, kind, color, parent=None):
        super().__init__(parent)
        self.kind = kind
        self.color = QtGui.QColor(color)
        self.on = False
        self.level = 0.0          # 0 = tắt hẳn, 1 = bật hẳn (chuyển mượt)
        self.phase = 0.0
        self.setMinimumSize(190, 150)
        self.setCursor(Qt.PointingHandCursor)
        self._timer = QtCore.QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(self._tick)

    def set_on(self, on, animate=True):
        self.on = on
        if not animate:
            self.level = 1.0 if on else 0.0
        if on or self.level > 0:
            self._timer.start()
        self.update()

    def _tick(self):
        target = 1.0 if self.on else 0.0
        self.level += (target - self.level) * 0.16
        if abs(target - self.level) < 0.01:
            self.level = target
        self.phase += self.level
        if not self.on and self.level == 0.0:
            self._timer.stop()
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()

    # ------------------------------------------------------------------
    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.translate(self.width() / 2, self.height() / 2)
        s = min(self.width() / 190.0, self.height() / 150.0)
        p.scale(s, s)
        getattr(self, "_" + self.kind)(p)

    # ---------------- đèn
    def _lamp(self, p):
        L, col = self.level, self.color
        cx, cy = 0, -14
        if L > 0.02:
            g = QtGui.QRadialGradient(cx, cy, 78 * (0.75 + 0.25 * L))
            c0 = QtGui.QColor(col); c0.setAlpha(int(170 * L))
            c1 = QtGui.QColor(col); c1.setAlpha(0)
            g.setColorAt(0, c0); g.setColorAt(1, c1)
            p.setPen(Qt.NoPen); p.setBrush(g)
            p.drawEllipse(QPointF(cx, cy), 78, 78)
            pen = QtGui.QPen(mix(OFF_LINE, col, L), 3, Qt.SolidLine, Qt.RoundCap)
            p.setPen(pen)
            for k in range(1, 8):                                   # bỏ tia chỉ thẳng lên (trùng dây treo)
                a = math.radians(-90 + 45 * k)
                r0, r1 = 38, 38 + 11 * L
                p.drawLine(QPointF(cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                           QPointF(cx + r1 * math.cos(a), cy + r1 * math.sin(a)))
        line = mix(OFF_LINE, col.lighter(115), L)
        p.setPen(QtGui.QPen(line, 3))
        p.drawLine(0, -75, 0, -40)                                  # dây treo
        p.setBrush(mix(OFF_FILL, col, L))
        p.drawEllipse(QPointF(cx, cy), 26, 26)                      # bóng
        p.setBrush(mix(OFF_FILL, QtGui.QColor("#8a93a6"), 0.6))
        p.drawRoundedRect(QRectF(-13, 10, 26, 13), 3, 3)
        p.drawRoundedRect(QRectF(-9, 23, 18, 9), 3, 3)
        p.setPen(QtGui.QPen(mix(QtGui.QColor("#34425c"), QtGui.QColor("#fff4cc"), L), 2.2, Qt.SolidLine, Qt.RoundCap))
        path = QtGui.QPainterPath(QPointF(-8, 8))                   # dây tóc
        path.lineTo(-8, -6); path.lineTo(-3, -14); path.lineTo(3, -6); path.lineTo(8, -14); path.lineTo(8, 8)
        p.setBrush(Qt.NoBrush)
        p.drawPath(path)

    # ---------------- quạt
    def _fan(self, p):
        L, col = self.level, self.color
        c = QPointF(0, -8)
        ring = mix(OFF_LINE, col, L)
        if L > 0.05:
            halo = QtGui.QColor(col); halo.setAlpha(int(34 * L))
            p.setPen(Qt.NoPen); p.setBrush(halo)
            p.drawEllipse(c, 50, 50)
        p.setPen(QtGui.QPen(ring, 4)); p.setBrush(Qt.NoBrush)
        p.drawEllipse(c, 48, 48)
        p.save()
        p.translate(c)
        p.rotate(self.phase * 11)
        p.setPen(QtGui.QPen(mix(OFF_LINE, col.lighter(120), L), 2))
        p.setBrush(mix(OFF_FILL, col, 0.85 * L))
        for _ in range(3):
            p.drawEllipse(QRectF(5, -11, 36, 22))
            p.rotate(120)
        p.restore()
        p.setPen(QtGui.QPen(ring, 3)); p.setBrush(mix(OFF_FILL, col, L))
        p.drawEllipse(c, 7, 7)
        p.setPen(Qt.NoPen); p.setBrush(mix(OFF_LINE, col, L * 0.7))
        p.drawRoundedRect(QRectF(-5, 40, 10, 22), 3, 3)
        p.drawRoundedRect(QRectF(-28, 60, 56, 8), 4, 4)

    # ---------------- điều hòa
    def _ac(self, p):
        L, col = self.level, self.color
        body = QRectF(-76, -62, 152, 54)
        p.setPen(QtGui.QPen(mix(OFF_LINE, col, L), 3))
        p.setBrush(mix(OFF_FILL, QtGui.QColor("#15304a"), L))
        p.drawRoundedRect(body, 12, 12)
        f = QtGui.QFont("Segoe UI", 10); f.setBold(True)
        p.setFont(f)
        p.setPen(mix(QtGui.QColor("#55637c"), col.lighter(130), L))
        p.drawText(QRectF(-66, -56, 60, 20), Qt.AlignLeft | Qt.AlignVCenter, "26°C" if L > 0.3 else "OFF")
        p.setPen(Qt.NoPen)
        led = mix(QtGui.QColor("#3a465e"), QtGui.QColor("#3ddc84"), L)
        p.setBrush(led); p.drawEllipse(QPointF(62, -46), 3.5, 3.5)
        p.setPen(QtGui.QPen(mix(OFF_LINE, col, L), 3, Qt.SolidLine, Qt.RoundCap))        # cánh gió
        drop = 8 * L
        p.drawLine(QPointF(-60, -18), QPointF(60, -18 + drop * 0.25))
        p.setPen(QtGui.QPen(mix(OFF_LINE, col, L * 0.6), 2, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(-60, -26), QPointF(60, -26))
        if L > 0.05:
            for k in range(3):
                x = -44 + 44 * k
                for j in range(3):
                    t = (self.phase * 0.022 + j / 3.0 + k * 0.17) % 1.0
                    y = -4 + t * 66
                    a = int(230 * L * (1 - t) ** 0.8)
                    c = QtGui.QColor(190, 230, 255, a)
                    p.setPen(QtGui.QPen(c, 2, Qt.SolidLine, Qt.RoundCap))
                    for ang in (0, 60, 120):
                        dx, dy = 5.5 * math.cos(math.radians(ang)), 5.5 * math.sin(math.radians(ang))
                        p.drawLine(QPointF(x - dx, y - dy), QPointF(x + dx, y + dy))

    # ---------------- máy bơm
    def _pump(self, p):
        L, col = self.level, self.color
        line = mix(OFF_LINE, col, L)
        fill = mix(OFF_FILL, QtGui.QColor("#2b2150"), L)
        pipe_fill = mix(OFF_FILL, QtGui.QColor("#1b4f7a"), L)
        p.setPen(QtGui.QPen(line, 3))
        p.setBrush(pipe_fill)
        p.drawRoundedRect(QRectF(12, -16, 48, 13), 3, 3)             # ống ra (ngang)
        p.drawRoundedRect(QRectF(47, -16, 13, 60), 3, 3)             # ống ra (dọc)
        p.setBrush(fill)
        p.drawRoundedRect(QRectF(-76, -14, 46, 38), 7, 7)            # động cơ
        p.setPen(QtGui.QPen(mix(OFF_LINE, col, L * 0.8), 2))
        for i in range(4):
            p.drawLine(-66 + i * 10, -8, -66 + i * 10, 18)
        p.setPen(QtGui.QPen(line, 3)); p.setBrush(fill)
        p.drawEllipse(QPointF(-10, 5), 25, 25)                       # vỏ bơm
        p.save()
        p.translate(-10, 5)
        p.rotate(self.phase * 13)
        p.setPen(QtGui.QPen(mix(OFF_LINE, col.lighter(130), L), 3, Qt.SolidLine, Qt.RoundCap))
        for _ in range(4):
            p.drawLine(0, 0, 0, -15)
            p.rotate(90)
        p.restore()
        p.setPen(Qt.NoPen); p.setBrush(line)
        p.drawRoundedRect(QRectF(-84, 24, 108, 8), 3, 3)             # đế
        if L > 0.05:
            for j in range(6):
                t = (self.phase * 0.02 + j / 6.0) % 1.0
                if t < 0.4:
                    x, y, a = 14 + 38 * t / 0.4, -9.5, 1.0
                elif t < 0.7:
                    x, y, a = 53.5, -9.5 + 50 * (t - 0.4) / 0.3, 1.0
                else:
                    x, y, a = 53.5, 40.5 + 22 * (t - 0.7) / 0.3, 1 - (t - 0.7) / 0.3
                c = QtGui.QColor(WATER); c.setAlpha(int(235 * L * a))
                p.setBrush(c)
                p.drawEllipse(QPointF(x, y), 3.2, 3.2)
