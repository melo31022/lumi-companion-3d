APP_STYLE = """
QWidget {
    color: #eeeaf6;
    background-color: #14131b;
    font-family: "Segoe UI", sans-serif;
    font-size: 10pt;
}
QMainWindow { background-color: #14131b; }
QFrame#Panel {
    background-color: #1c1a25;
    border: 1px solid #302b3b;
    border-radius: 18px;
}
QFrame#AvatarPanel {
    background-color: #1b1925;
    border: 1px solid #302b3b;
    border-radius: 18px;
}
QLabel#Brand {
    color: #f4efff;
    font-size: 21pt;
    font-weight: 800;
    letter-spacing: 2px;
}
QLabel#Title {
    color: #f4efff;
    font-size: 15pt;
    font-weight: 700;
}
QLabel#Subtitle {
    color: #aaa2b9;
    font-size: 9pt;
}
QLabel#Eyebrow {
    color: #bba9dc;
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 2px;
}
QLabel#StatusPill {
    color: #c9bbdf;
    background: #292437;
    border: 1px solid #3a324b;
    border-radius: 10px;
    padding: 8px 11px;
}
QLabel#Hint {
    color: #8e879e;
    font-size: 8pt;
}
QPushButton {
    background-color: #7864ad;
    color: #fffaff;
    border: 1px solid #8d79c2;
    border-radius: 10px;
    padding: 10px 15px;
    font-weight: 650;
}
QPushButton:hover { background-color: #8874bd; }
QPushButton:pressed { background-color: #62518e; }
QPushButton:disabled {
    background-color: #393443;
    color: #817b8c;
    border-color: #393443;
}
QPushButton#GhostButton {
    background-color: #25222f;
    color: #c8bfd8;
    border: 1px solid #393344;
}
QPushButton#GhostButton:hover { background-color: #302b3d; }
QPushButton#SendButton {
    min-width: 94px;
    min-height: 42px;
    border-radius: 12px;
    background-color: #8c75c5;
}
QLineEdit, QPlainTextEdit, QTextEdit, QComboBox {
    background-color: #24212e;
    color: #f2edf9;
    border: 1px solid #3b3548;
    border-radius: 11px;
    padding: 11px 12px;
    selection-background-color: #7864ad;
}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus {
    border: 1px solid #8d79c2;
}
QTextBrowser {
    background: transparent;
    color: #eeeaf6;
    border: 0;
    selection-background-color: #7864ad;
}
QGroupBox {
    color: #cfc5df;
    border: 1px solid #3a3446;
    border-radius: 12px;
    margin-top: 12px;
    padding: 12px;
    font-weight: 650;
}
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 5px; }
QScrollArea { border: 0; background: transparent; }
QScrollBar:vertical {
    background: #191722;
    width: 8px;
    margin: 3px;
    border-radius: 4px;
}
QScrollBar::handle:vertical { background: #514963; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QDialog { background-color: #191722; }
QLabel { background: transparent; }
"""
