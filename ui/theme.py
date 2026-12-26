# -*- coding: utf-8 -*-
COLORS = {"bg": "#0b111a", "panel": "#111a28", "card": "#131c2b", "border": "#1f2c42", "text": "#e6edf7",
          "muted": "#7f8fa9", "accent": "#2dd4bf", "ok": "#2ecc71", "warn": "#f5a623", "danger": "#ff4d4f"}

QSS = """
* { font-family: "Segoe UI", "Inter", "Arial"; color: #e6edf7; font-size: 13px; }
QMainWindow, QWidget#root { background: #0b111a; }
QLabel#title { font-size: 26px; font-weight: 800; letter-spacing: 1px; }
QLabel#subtitle { color: #7f8fa9; }
QLabel#muted { color: #7f8fa9; }
QLabel#pill { border-radius: 16px; padding: 8px 20px; font-weight: 800; font-size: 14px;
              background: #14202f; color: #7f8fa9; border: 1px solid #2a3b5a; }
QLabel#pill[active="true"] { background: #0c2b2a; color: #2dd4bf; border: 1px solid #2dd4bf; }
QFrame#devcard { background: #131c2b; border: 2px solid #1f2c42; border-radius: 18px; }
QLabel#cardName { font-size: 18px; font-weight: 800; }
QLabel#status { font-size: 12px; font-weight: 800; letter-spacing: 2px; }
QGroupBox { background: #111a28; border: 1px solid #1f2c42; border-radius: 12px;
            margin-top: 14px; padding: 14px 10px 10px 10px; font-weight: 700; }
QGroupBox::title { subcontrol-origin: margin; left: 14px; padding: 0 6px; color: #2dd4bf; }
QPushButton { background: #1b2940; border: 1px solid #2a3b5a; border-radius: 8px; padding: 8px 12px; font-weight: 600; }
QPushButton:hover { background: #243653; }
QPushButton:disabled { color: #55637c; background: #121b2b; }
QPushButton#allOn { background: #0f3d36; border: 1px solid #2dd4bf; color: #2dd4bf; padding: 10px 20px; font-weight: 800; }
QPushButton#allOn:hover { background: #14504a; }
QPushButton#allOff { background: #3a1a1d; border: 1px solid #ff4d4f; color: #ff7875; padding: 10px 20px; font-weight: 800; }
QPushButton#allOff:hover { background: #4f2227; }
QPushButton#scene { padding: 10px 6px; font-weight: 700; }
QPushButton#timerBtn { padding: 6px 12px; font-size: 12px; }
QProgressBar { background: #0b111a; border: none; border-radius: 4px; max-height: 8px; min-height: 8px; }
QListWidget { background: #0b111a; border: 1px solid #1f2c42; border-radius: 8px; font-size: 12px; }
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox { background: #0f1722; border: 1px solid #2a3b5a; border-radius: 6px; padding: 4px 8px; min-height: 22px; }
QComboBox QAbstractItemView { background: #0f1722; selection-background-color: #243653; }
QDialog, QMessageBox { background: #0b111a; }
QRadioButton { spacing: 8px; font-size: 14px; font-weight: 600; }
QScrollBar:vertical { background: #0b111a; width: 10px; margin: 0; }
QScrollBar::handle:vertical { background: #2a3b5a; border-radius: 5px; min-height: 24px; }
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }
QStatusBar { color: #7f8fa9; }
"""
