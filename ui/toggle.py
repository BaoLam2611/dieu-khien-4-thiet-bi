# -*- coding: utf-8 -*-
"""Công tắc ON/OFF kiểu iOS có hiệu ứng trượt."""
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import Qt, QRectF, pyqtProperty


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return QtGui.QColor(int(c1.red() + (c2.red() - c1.red()) * t), int(c1.green() + (c2.green() - c1.green()) * t),
                        int(c1.blue() + (c2.blue() - c1.blue()) * t))


class ToggleSwitch(QtWidgets.QAbstractButton):
    def __init__(self, color, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedSize(70, 36)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.NoFocus)
        self._color = QtGui.QColor(color)
        self._pos = 0.0
        self._anim = QtCore.QPropertyAnimation(self, b"knob", self)
        self._anim.setDuration(200)
        self._anim.setEasingCurve(QtCore.QEasingCurve.InOutCubic)

    def nextCheckState(self):
        """Không tự đổi trạng thái khi click: trạng thái do Controller quyết định (thiết bị có thể không phản hồi)."""

    def get_knob(self):
        return self._pos

    def set_knob(self, v):
        self._pos = v
        self.update()

    knob = pyqtProperty(float, get_knob, set_knob)

    def set_on(self, on, animate=True):
        self.setChecked(on)
        end = 1.0 if on else 0.0
        self._anim.stop()
        if animate:
            self._anim.setStartValue(self._pos)
            self._anim.setEndValue(end)
            self._anim.start()
        else:
            self.set_knob(end)

    def paintEvent(self, _):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        w, h = self.width(), self.height()
        track = mix(QtGui.QColor("#2a3650"), self._color, self._pos)
        p.setPen(Qt.NoPen)
        p.setBrush(track)
        p.drawRoundedRect(QRectF(0, 0, w, h), h / 2, h / 2)
        d = h - 8
        x = 4 + self._pos * (w - d - 8)
        p.setBrush(QtGui.QColor(0, 0, 0, 50))
        p.drawEllipse(QRectF(x, 5, d, d))
        p.setBrush(QtGui.QColor("#ffffff"))
        p.drawEllipse(QRectF(x, 4, d, d))
