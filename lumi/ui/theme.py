APP_STYLE = """
QWidget {
    color: #e9f0ee;
    background-color: #141b1d;
    font-family: "Segoe UI", sans-serif;
    font-size: 10pt;
}
QMainWindow { background-color: #141b1d; }
QFrame#Panel {
    background-color: #1c2729;
    border: 1px solid #2c3a3b;
    border-radius: 16px;
}
QFrame#AvatarPanel {
    background-color: #1a2527;
    border: 1px solid #2c3a3b;
    border-radius: 16px;
}
QLabel#Brand {
    color: #eef4f1;
    font-size: 21pt;
    font-weight: 800;
    letter-spacing: 2px;
}
QLabel#Title {
    color: #eef4f1;
    font-size: 15pt;
    font-weight: 700;
}
QLabel#Subtitle { color: #a4b2ad; font-size: 9pt; }
QLabel#Eyebrow {
    color: #91b1a7;
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 1.8px;
}
QLabel#StatusPill {
    color: #b9d0c9;
    background: #253533;
    border: 1px solid #38524c;
    border-radius: 10px;
    padding: 8px 11px;
}
QLabel#Hint { color: #82928d; font-size: 8pt; }
QPushButton {
    background-color: #557d73;
    color: #f7fbf9;
    border: 1px solid #6b9589;
    border-radius: 10px;
    padding: 10px 15px;
    font-weight: 650;
}
QPushButton:hover { background-color: #638e83; }
QPushButton:pressed { background-color: #41665e; }
QPushButton:disabled {
    background-color: #303b3b;
    color: #7d8985;
    border-color: #303b3b;
}
QPushButton#GhostButton {
    background-color: #222e30;
    color: #c4d0cc;
    border: 1px solid #364648;
}
QPushButton#GhostButton:hover { background-color: #2b3a3b; }
QPushButton#SendButton {
    min-width: 94px;
    min-height: 42px;
    border-radius: 11px;
    background-color: #5a897d;
}
QLineEdit, QPlainTextEdit, QTextEdit, QComboBox {
    background-color: #202d2f;
    color: #edf3f0;
    border: 1px solid #3a4b4b;
    border-radius: 10px;
    padding: 11px 12px;
    selection-background-color: #557d73;
}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus {
    border: 1px solid #83aa9e;
}
QTextBrowser {
    background: transparent;
    color: #e9f0ee;
    border: 0;
    selection-background-color: #557d73;
}
QGroupBox {
    color: #c8d5d0;
    border: 1px solid #354646;
    border-radius: 12px;
    margin-top: 12px;
    padding: 12px;
    font-weight: 650;
}
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 5px; }
QScrollArea { border: 0; background: transparent; }
QScrollBar:vertical {
    background: #172123;
    width: 8px;
    margin: 3px;
    border-radius: 4px;
}
QScrollBar::handle:vertical { background: #48645e; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QDialog { background-color: #172123; }
QLabel { background: transparent; }
QCheckBox { color: #c8d5d0; spacing: 8px; }
QCheckBox::indicator {
    width: 16px; height: 16px; border-radius: 4px;
    border: 1px solid #526761; background: #202d2f;
}
QCheckBox::indicator:checked { background: #638e83; border-color: #83aa9e; }
"""