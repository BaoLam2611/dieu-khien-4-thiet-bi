# -*- coding: utf-8 -*-
"""Thẻ điều khiển một thiết bị. Cùng một lớp được dùng lại cho cả 4 thiết bị."""
from PyQt5 import QtWidgets
from PyQt5.QtCore import Qt

from core.controller import fmt_duration
from ui.dialogs import TimerDialog
from ui.icons import DeviceIcon
from ui.toggle import ToggleSwitch


class DeviceCard(QtWidgets.QFrame):
    def __init__(self, spec, controller, parent=None):
        super().__init__(parent)
        self.spec, self.ctrl = spec, controller
        self.setObjectName("devcard")
        self.setStyleSheet('#devcard[on="true"] { border: 2px solid %s; }' % spec.color)

        self.icon = DeviceIcon(spec.kind, spec.color)
        self.name = QtWidgets.QLabel(spec.name); self.name.setObjectName("cardName"); self.name.setAlignment(Qt.AlignCenter)
        self.status = QtWidgets.QLabel("ĐANG TẮT"); self.status.setObjectName("status"); self.status.setAlignment(Qt.AlignCenter)
        self.toggle = ToggleSwitch(spec.color)
        self.watts = QtWidgets.QLabel("%d W" % spec.watts); self.watts.setObjectName("muted")
        self.btn_timer = QtWidgets.QPushButton("Hẹn giờ"); self.btn_timer.setObjectName("timerBtn")
        self.lbl_count = QtWidgets.QLabel(""); self.lbl_count.setObjectName("muted")

        row1 = QtWidgets.QHBoxLayout()
        row1.addWidget(self.toggle)
        row1.addStretch(1)
        row1.addWidget(self.watts)
        row2 = QtWidgets.QHBoxLayout()
        row2.addWidget(self.btn_timer)
        row2.addWidget(self.lbl_count, 1)

        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(22, 16, 22, 16)
        lay.setSpacing(6)
        lay.addWidget(self.icon, 1)
        lay.addWidget(self.name)
        lay.addWidget(self.status)
        lay.addSpacing(4)
        lay.addLayout(row1)
        lay.addLayout(row2)

        self.icon.clicked.connect(self.request_toggle)
        self.toggle.clicked.connect(self.request_toggle)
        self.btn_timer.clicked.connect(self._timer_clicked)
        controller.state_changed.connect(self._on_state)
        controller.timer_changed.connect(self._on_timer_changed)
        controller.ticked.connect(self.refresh_countdown)
        self.sync(animate=False)

    def request_toggle(self):
        self.ctrl.toggle(self.spec.id, "Thủ công")

    def _on_state(self, did, on, _src):
        if did == self.spec.id:
            self.sync()

    def _on_timer_changed(self, did):
        if did == self.spec.id:
            self.refresh_timer()

    def sync(self, animate=True):
        on = self.ctrl.on[self.spec.id]
        self.toggle.set_on(on, animate)
        self.icon.set_on(on, animate)
        self.status.setText("ĐANG BẬT" if on else "ĐANG TẮT")
        self.status.setStyleSheet("color: %s;" % (self.spec.color if on else "#7f8fa9"))
        self.setProperty("on", on)
        self.style().unpolish(self); self.style().polish(self)
        self.refresh_timer()

    def _timer_clicked(self):
        did = self.spec.id
        if did in self.ctrl.timers:
            self.ctrl.cancel_timer(did)
            return
        dlg = TimerDialog(self.spec.name, self.ctrl.on[did], self.window())
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            action, secs = dlg.value()
            self.ctrl.set_timer(did, action, secs)

    def refresh_timer(self):
        has = self.spec.id in self.ctrl.timers
        self.btn_timer.setText("Hủy hẹn giờ" if has else "Hẹn giờ")
        self.refresh_countdown()

    def refresh_countdown(self):
        did = self.spec.id
        rem = self.ctrl.remaining(did)
        if rem is None:
            self.lbl_count.setText("")
        else:
            act = "Bật" if self.ctrl.timers[did]["action"] else "Tắt"
            self.lbl_count.setText("%s sau %s" % (act, fmt_duration(rem + 0.99)))
