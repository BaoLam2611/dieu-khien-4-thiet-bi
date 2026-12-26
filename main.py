# -*- coding: utf-8 -*-
import sys

from PyQt5 import QtCore, QtWidgets

from core.controller import Controller
from core.driver import SimDriver            # đổi thành driver phần cứng khi có mạch (xem README)
from ui.main_window import MainWindow


def main():
    QtWidgets.QApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling, True)
    app = QtWidgets.QApplication(sys.argv)
    ctrl = Controller(SimDriver())
    ctrl.load()                              # khôi phục trạng thái, hẹn giờ, thống kê của lần chạy trước
    win = MainWindow(ctrl)
    win.show()
    ctrl.start()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
