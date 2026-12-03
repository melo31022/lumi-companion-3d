from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QMainWindow):
    """Initial application shell; later stages add the 3D viewport and chat."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Lumi — AI Companion 3D")
        self.resize(1120, 720)
        self.setMinimumSize(820, 560)

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 24, 28, 24)

        panel = QFrame()
        panel.setObjectName("Panel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Lumi")
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("AI Companion 3D · Foundation stage")
        subtitle.setObjectName("Subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        status = QLabel(
            "A base do aplicativo está pronta. A personagem 3D, o chat e os serviços "
            "de IA serão adicionados nas próximas etapas."
        )
        status.setWordWrap(True)
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status.setMaximumWidth(560)

        panel_layout.addWidget(title)
        panel_layout.addWidget(subtitle)
        panel_layout.addSpacing(18)
        panel_layout.addWidget(status)
        layout.addWidget(panel, 1)
        self.setCentralWidget(root)
