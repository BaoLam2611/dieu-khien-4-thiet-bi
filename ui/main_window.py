# -*- coding: utf-8 -*-
import time

from PyQt5 import QtGui, QtWidgets
from PyQt5.QtCore import Qt

import config
from core.controller import fmt_duration
from core.devices import DEVICES, SCENES
from ui.device_card import DeviceCard
from ui.theme import COLORS, QSS

LOG_COLORS = {"on": "#2ecc71", "off": "#a9b6cc", "timer": "#f5a623", "scene": "#2dd4bf",
              "error": "#ff4d4f", "info": "#7f8fa9"}


def fmt_energy(wh):
    return "%.2f Wh" % wh if wh < 1000 else "%.3f kWh" % (wh / 1000.0)


def fmt_money(v):
    s = ("%.0f" % v) if v >= 10 else ("%.2f" % v)
    if "." not in s:
        s = "{:,}".format(int(s)).replace(",", ".")
    return s + " đ"


class StatRow(QtWidgets.QWidget):
    """Một dòng thống kê điện năng của một thiết bị (2 dòng: tên + thời gian bật / thanh tỉ lệ + số liệu)."""

    def __init__(self, spec):
        super().__init__()
        self.name = QtWidgets.QLabel(spec.name)
        self.name.setStyleSheet("font-weight: 700; color: %s;" % spec.color)
        self.time = QtWidgets.QLabel("bật 00:00"); self.time.setObjectName("muted")
        self.bar = QtWidgets.QProgressBar(); self.bar.setRange(0, 1000); self.bar.setTextVisible(False)
        self.bar.setStyleSheet("QProgressBar::chunk { background: %s; border-radius: 4px; }" % spec.color)
        self.val = QtWidgets.QLabel("0.00 Wh | 0.00 đ"); self.val.setObjectName("muted")
        self.val.setMinimumWidth(130); self.val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        top = QtWidgets.QHBoxLayout(); top.setContentsMargins(0, 0, 0, 0)
        top.addWidget(self.name); top.addStretch(1); top.addWidget(self.time)
        bot = QtWidgets.QHBoxLayout(); bot.setContentsMargins(0, 0, 0, 0)
        bot.addWidget(self.bar, 1); bot.addWidget(self.val)
        lay = QtWidgets.QVBoxLayout(self); lay.setContentsMargins(0, 1, 0, 1); lay.setSpacing(2)
        lay.addLayout(top); lay.addLayout(bot)


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, controller):
        super().__init__()
        self.ctrl = controller
        self.setWindowTitle("Điều khiển 4 thiết bị - PyQt5")
        self.resize(1320, 840)
        self.setMinimumSize(1120, 740)
        self.setStyleSheet(QSS)
        self._build_ui()

        c = self.ctrl
        c.state_changed.connect(lambda *_: self._update_summary())
        c.logged.connect(self._add_log)
        c.ticked.connect(self._refresh_stats)
        for stamp, msg, kind in c.history:
            self._add_log(stamp, msg, kind)
        self._update_summary()
        self._refresh_stats()

        # phím tắt: 1-4 bật/tắt thiết bị, Ctrl+1/2/3 kích hoạt kịch bản
        for i, d in enumerate(DEVICES):
            QtWidgets.QShortcut(QtGui.QKeySequence(str(i + 1)), self,
                                activated=lambda did=d.id: c.toggle(did, "Phím tắt"))
        for i, s in enumerate(SCENES):
            QtWidgets.QShortcut(QtGui.QKeySequence("Ctrl+%d" % (i + 1)), self,
                                activated=lambda sid=s["id"]: c.apply_scene(sid))

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        root = QtWidgets.QWidget(); root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QtWidgets.QVBoxLayout(root)
        outer.setContentsMargins(22, 16, 22, 8)
        outer.setSpacing(14)

        head = QtWidgets.QHBoxLayout()
        tbox = QtWidgets.QVBoxLayout()
        t = QtWidgets.QLabel(config.APP_TITLE); t.setObjectName("title")
        st = QtWidgets.QLabel("Bật / tắt 4 thiết bị  •  Hẹn giờ  •  Kịch bản  •  Thống kê điện năng"); st.setObjectName("subtitle")
        tbox.addWidget(t); tbox.addWidget(st)
        head.addLayout(tbox)
        head.addStretch(1)
        self.pill = QtWidgets.QLabel(); self.pill.setObjectName("pill")
        btn_on = QtWidgets.QPushButton("Bật tất cả"); btn_on.setObjectName("allOn")
        btn_off = QtWidgets.QPushButton("Tắt tất cả"); btn_off.setObjectName("allOff")
        btn_on.clicked.connect(lambda: self.ctrl.set_all(True))
        btn_off.clicked.connect(lambda: self.ctrl.set_all(False))
        head.addWidget(self.pill); head.addSpacing(10); head.addWidget(btn_on); head.addWidget(btn_off)
        outer.addLayout(head)

        body = QtWidgets.QHBoxLayout(); body.setSpacing(16)
        outer.addLayout(body, 1)

        grid = QtWidgets.QGridLayout(); grid.setSpacing(16)
        self.cards = {}
        for i, spec in enumerate(DEVICES):
            card = DeviceCard(spec, self.ctrl)
            grid.addWidget(card, i // 2, i % 2)
            self.cards[spec.id] = card
        body.addLayout(grid, 1)

        right = QtWidgets.QVBoxLayout(); right.setContentsMargins(0, 0, 0, 0); right.setSpacing(8)

        g = QtWidgets.QGroupBox("Kịch bản")
        v = QtWidgets.QVBoxLayout(g); v.setSpacing(6)
        row = QtWidgets.QHBoxLayout(); row.setSpacing(6)
        for i, sc in enumerate(SCENES):
            b = QtWidgets.QPushButton(sc["name"]); b.setObjectName("scene")
            b.setToolTip("%s  (Ctrl+%d)" % (sc["desc"], i + 1))
            b.clicked.connect(lambda _=False, sid=sc["id"]: self.ctrl.apply_scene(sid))
            row.addWidget(b)
        v.addLayout(row)
        cap = QtWidgets.QLabel("Ctrl+1: Về nhà   Ctrl+2: Đi ngủ   Ctrl+3: Rời nhà"); cap.setObjectName("muted")
        v.addWidget(cap)
        right.addWidget(g)

        g = QtWidgets.QGroupBox("Thống kê điện năng")
        v = QtWidgets.QVBoxLayout(g); v.setSpacing(2)
        self.stat_rows = {}
        for spec in DEVICES:
            r = StatRow(spec); self.stat_rows[spec.id] = r; v.addWidget(r)
        self.lbl_total = QtWidgets.QLabel(); self.lbl_total.setStyleSheet("font-weight: 800; font-size: 14px; color: #2dd4bf;")
        v.addSpacing(4); v.addWidget(self.lbl_total)
        form = QtWidgets.QFormLayout(); form.setContentsMargins(0, 6, 0, 0)
        self.spin_price = QtWidgets.QDoubleSpinBox(); self.spin_price.setRange(0, 100000); self.spin_price.setDecimals(0)
        self.spin_price.setSuffix(" đ/kWh"); self.spin_price.setValue(self.ctrl.price)
        self.spin_price.valueChanged.connect(self._price_changed)
        self.combo_speed = QtWidgets.QComboBox()
        for label, f in (("x1  (thực tế)", 1), ("x60  (1 giây = 1 phút)", 60), ("x600  (1 giây = 10 phút)", 600)):
            self.combo_speed.addItem(label, f)
        self.combo_speed.currentIndexChanged.connect(lambda: setattr(self.ctrl, "speed", self.combo_speed.currentData()))
        form.addRow("Giá điện:", self.spin_price)
        form.addRow("Tốc độ demo:", self.combo_speed)
        v.addLayout(form)
        b = QtWidgets.QPushButton("Đặt lại thống kê"); b.clicked.connect(self._reset_stats)
        v.addWidget(b)
        right.addWidget(g)

        g = QtWidgets.QGroupBox("Nhật ký thao tác")
        v = QtWidgets.QVBoxLayout(g)
        self.list = QtWidgets.QListWidget()
        self.list.setWordWrap(True)
        self.list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.list.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollPerPixel)
        self.list.setMinimumHeight(110)
        v.addWidget(self.list)
        right.addWidget(g, 1)

        rw = QtWidgets.QWidget(); rw.setLayout(right); rw.setFixedWidth(370)
        body.addWidget(rw)

        self.statusBar().showMessage("Phím tắt: 1-4 bật/tắt thiết bị   |   Ctrl+1/2/3 kịch bản   |   Chế độ: %s   |   %s"
                                     % (self.ctrl.driver.name, config.STUDENT))

    # ------------------------------------------------------------------ cập nhật
    def _update_summary(self):
        n = self.ctrl.count_on()
        self.pill.setText("%d/%d thiết bị đang bật" % (n, len(DEVICES)))
        self.pill.setProperty("active", n > 0)
        self.pill.style().unpolish(self.pill); self.pill.style().polish(self.pill)

    def _add_log(self, stamp, msg, kind):
        item = QtWidgets.QListWidgetItem("[%s] %s" % (stamp, msg))
        item.setForeground(QtGui.QColor(LOG_COLORS.get(kind, COLORS["text"])))
        self.list.insertItem(0, item)
        while self.list.count() > 200:
            self.list.takeItem(self.list.count() - 1)

    def _refresh_stats(self):
        c = self.ctrl
        total = c.total_wh()
        for d in DEVICES:
            wh = c.energy_wh(d.id)
            r = self.stat_rows[d.id]
            r.time.setText("bật " + fmt_duration(c.on_seconds[d.id]))
            r.bar.setValue(int(1000 * wh / total) if total > 0 else 0)
            r.val.setText("%s | %s" % (fmt_energy(wh), fmt_money(c.cost(wh))))
        self.lbl_total.setText("Tổng: %s  ≈  %s" % (fmt_energy(total), fmt_money(c.cost(total))))

    def _price_changed(self, v):
        self.ctrl.price = v
        self._refresh_stats()

    def _reset_stats(self):
        if QtWidgets.QMessageBox.question(self, "Đặt lại thống kê", "Xóa toàn bộ số liệu điện năng đã tích lũy?") \
                == QtWidgets.QMessageBox.Yes:
            self.ctrl.reset_stats()

    def closeEvent(self, e):
        self.ctrl.save()
        super().closeEvent(e)
