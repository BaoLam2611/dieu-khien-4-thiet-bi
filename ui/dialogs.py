# -*- coding: utf-8 -*-
from PyQt5 import QtWidgets


class TimerDialog(QtWidgets.QDialog):
    """Hộp thoại đặt hẹn giờ bật/tắt một thiết bị."""
    UNITS = [("giây", 1), ("phút", 60), ("giờ", 3600)]

    def __init__(self, device_name, is_on, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Hẹn giờ - " + device_name)
        self.setMinimumWidth(340)
        self.r_on = QtWidgets.QRadioButton("Bật thiết bị")
        self.r_off = QtWidgets.QRadioButton("Tắt thiết bị")
        (self.r_off if is_on else self.r_on).setChecked(True)      # mặc định: đảo ngược trạng thái hiện tại
        self.spin = QtWidgets.QSpinBox()
        self.spin.setRange(1, 9999)
        self.spin.setValue(5)
        self.unit = QtWidgets.QComboBox()
        for name, _ in self.UNITS:
            self.unit.addItem(name)
        self.unit.setCurrentIndex(1)
        row = QtWidgets.QHBoxLayout()
        row.addWidget(QtWidgets.QLabel("Sau"))
        row.addWidget(self.spin, 1)
        row.addWidget(self.unit, 1)
        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btns.button(QtWidgets.QDialogButtonBox.Ok).setText("Đặt hẹn giờ")
        btns.button(QtWidgets.QDialogButtonBox.Cancel).setText("Hủy")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay = QtWidgets.QVBoxLayout(self)
        lay.setSpacing(12)
        lay.addWidget(QtWidgets.QLabel("<b>%s</b>" % device_name))
        lay.addWidget(self.r_on)
        lay.addWidget(self.r_off)
        lay.addLayout(row)
        lay.addWidget(btns)

    def value(self):
        """(bật?, số giây)"""
        return self.r_on.isChecked(), self.spin.value() * self.UNITS[self.unit.currentIndex()][1]
