APP_STYLE = """
QWidget {
    color: #eeeaf7;
    background-color: #111116;
    font-family: "Segoe UI", sans-serif;
    font-size: 10pt;
}
QMainWindow { background-color: #111116; }
QWidget#AppRoot { background-color: #111116; }
QWidget#Workspace { background-color: #111116; }
QFrame#Sidebar {
    background-color: #15141b;
    border: 0;
    border-right: 1px solid #2d2937;
}
QLabel#BrandMark {
    color: #2a203e;
    background-color: #d0bcff;
    border: 0;
    border-radius: 13px;
    min-width: 38px;
    max-width: 38px;
    min-height: 38px;
    max-height: 38px;
    font-size: 21pt;
    font-weight: 800;
    qproperty-alignment: AlignCenter;
}
QLabel#Brand {
    color: #f1edfa;
    font-size: 17pt;
    font-weight: 800;
    letter-spacing: 1.8px;
}
QLabel#Eyebrow, QLabel#NavigationLabel {
    color: #b6a2e8;
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 1.5px;
}
QLabel#NavigationLabel {
    color: #817b8e;
    padding: 0 8px 5px 8px;
}
QLabel#SidebarVersion {
    color: #6f6a79;
    font-size: 7.5pt;
    letter-spacing: 1.1px;
    padding: 2px 8px;
}
QFrame#SidebarDivider { background-color: #2d2937; border: 0; }
QPushButton#NavButton {
    text-align: left;
    background-color: transparent;
    color: #b4afc0;
    border: 0;
    border-radius: 13px;
    padding: 12px 13px;
    min-height: 22px;
    font-weight: 600;
}
QPushButton#NavButton:hover { background-color: #24212d; color: #f0eaff; }
QPushButton#NavButton[active="true"] {
    background-color: #302a3d;
    color: #e6dcff;
    border: 1px solid #453a58;
}
QPushButton#SidebarSettings {
    text-align: left;
    background-color: transparent;
    color: #b4afc0;
    border: 0;
    border-radius: 12px;
    padding: 11px 12px;
    font-weight: 600;
}
QPushButton#SidebarSettings:hover { background-color: #24212d; color: #eee8fc; }
QFrame#Panel, QFrame#AvatarPanel {
    background-color: #191820;
    border: 1px solid #302d39;
    border-radius: 20px;
}
QLabel#WorkspaceTitle {
    color: #f3effa;
    font-size: 21pt;
    font-weight: 750;
}
QLabel#Title {
    color: #f2eef9;
    font-size: 15pt;
    font-weight: 700;
}
QLabel#Subtitle { color: #aaa4b7; font-size: 9pt; }
QLabel#StatusPill {
    color: #ddceff;
    background: #2c263a;
    border: 1px solid #4c405f;
    border-radius: 13px;
    padding: 8px 11px;
}
QLabel#Hint { color: #817b8b; font-size: 8pt; }
QPushButton {
    background-color: #d0bcff;
    color: #2b2040;
    border: 1px solid #d0bcff;
    border-radius: 13px;
    padding: 10px 16px;
    font-weight: 700;
}
QPushButton:hover { background-color: #e0d3ff; border-color: #e0d3ff; }
QPushButton:pressed { background-color: #bca5ef; }
QPushButton:disabled {
    background-color: #302d38;
    color: #777181;
    border-color: #302d38;
}
QPushButton#GhostButton {
    background-color: #24222d;
    color: #d5cfdf;
    border: 1px solid #3b3747;
}
QPushButton#GhostButton:hover { background-color: #302c3a; border-color: #514960; }
QPushButton#SendButton {
    min-width: 94px;
    min-height: 44px;
    border-radius: 14px;
    background-color: #d0bcff;
    color: #2b2040;
}
QLineEdit, QPlainTextEdit, QTextEdit, QComboBox {
    background-color: #22202a;
    color: #f0ebf8;
    border: 1px solid #3d3948;
    border-radius: 13px;
    padding: 11px 13px;
    selection-background-color: #65518d;
}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus {
    border: 1px solid #bda7ee;
}
QTextBrowser {
    background: transparent;
    color: #eeeaf7;
    border: 0;
    selection-background-color: #65518d;
}
QGroupBox {
    color: #dbd3e8;
    border: 1px solid #393543;
    border-radius: 15px;
    margin-top: 12px;
    padding: 12px;
    font-weight: 650;
}
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 5px; }
QScrollArea { border: 0; background: transparent; }
QScrollBar:vertical {
    background: #17161d;
    width: 8px;
    margin: 3px;
    border-radius: 4px;
}
QScrollBar::handle:vertical { background: #5b4b78; border-radius: 4px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QSplitter::handle { background: #111116; }
QSplitter::handle:horizontal { width: 5px; }
QSplitter::handle:vertical { height: 5px; }
QDialog { background-color: #17151d; }
QLabel { background: transparent; }
QCheckBox { color: #dbd3e8; spacing: 8px; }
QCheckBox::indicator {
    width: 16px; height: 16px; border-radius: 5px;
    border: 1px solid #5f566e; background: #22202a;
}
QCheckBox::indicator:checked { background: #b59be8; border-color: #d0bcff; }
"""
