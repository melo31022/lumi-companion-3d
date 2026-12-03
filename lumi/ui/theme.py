APP_STYLE = """
QWidget {
    color: #f2efff;
    background-color: #11101a;
    font-family: "Segoe UI", sans-serif;
    font-size: 10pt;
}
QMainWindow { background-color: #11101a; }
QFrame#Panel {
    background-color: #1a1826;
    border: 1px solid #302b43;
    border-radius: 16px;
}
QLabel#Title { color: #f7f3ff; font-size: 18pt; font-weight: 700; }
QLabel#Subtitle { color: #a7a0bb; font-size: 9pt; }
QPushButton {
    background-color: #7357d8;
    color: white;
    border: 0;
    border-radius: 9px;
    padding: 9px 14px;
    font-weight: 600;
}
QPushButton:hover { background-color: #866be7; }
QPushButton:disabled { background-color: #40395a; color: #9d96ae; }
QLineEdit, QPlainTextEdit, QTextEdit, QComboBox {
    background-color: #211e30;
    color: #f5f1ff;
    border: 1px solid #39334d;
    border-radius: 9px;
    padding: 9px;
    selection-background-color: #7357d8;
}
QScrollArea { border: 0; background: transparent; }
QScrollBar:vertical {
    background: #171522;
    width: 9px;
    margin: 3px;
    border-radius: 4px;
}
QScrollBar::handle:vertical { background: #51486c; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""
