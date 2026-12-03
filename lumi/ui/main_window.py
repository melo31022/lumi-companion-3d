from __future__ import annotations

from html import escape

from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from lumi.ui.character_view import CharacterView


class MainWindow(QMainWindow):
    """Desktop layout. The next stage connects the composer to Groq and memory."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Lumi — AI Companion 3D")
        self.resize(1180, 760)
        self.setMinimumSize(900, 600)

        root = QWidget()
        outer = QHBoxLayout(root)
        outer.setContentsMargins(18, 18, 18, 18)
        outer.setSpacing(14)

        self.character_panel = QFrame()
        self.character_panel.setObjectName("Panel")
        character_layout = QVBoxLayout(self.character_panel)
        character_layout.setContentsMargins(12, 12, 12, 12)

        header = QHBoxLayout()
        brand = QLabel("LUMI")
        brand.setObjectName("Title")
        tag = QLabel("AI COMPANION")
        tag.setObjectName("Subtitle")
        header.addWidget(brand)
        header.addStretch(1)
        header.addWidget(tag)
        character_layout.addLayout(header)

        self.character_view = CharacterView()
        self.character_view.setMinimumWidth(360)
        self.character_view.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        character_layout.addWidget(self.character_view, 1)

        self.status_label = QLabel("Personagem de teste · pronta para receber um modelo VRM")
        self.status_label.setObjectName("Subtitle")
        self.status_label.setWordWrap(True)
        character_layout.addWidget(self.status_label)

        self.chat_panel = QFrame()
        self.chat_panel.setObjectName("Panel")
        chat_layout = QVBoxLayout(self.chat_panel)
        chat_layout.setContentsMargins(16, 16, 16, 16)
        chat_layout.setSpacing(10)

        chat_title = QLabel("Conversa")
        chat_title.setObjectName("Title")
        chat_subtitle = QLabel("Converse com a Lumi por texto. A IA será conectada na próxima etapa.")
        chat_subtitle.setObjectName("Subtitle")
        chat_subtitle.setWordWrap(True)
        chat_layout.addWidget(chat_title)
        chat_layout.addWidget(chat_subtitle)

        self.transcript = QTextBrowser()
        self.transcript.setOpenExternalLinks(False)
        self.transcript.setPlaceholderText("Suas mensagens aparecerão aqui.")
        self.transcript.setHtml(
            "<p style='color:#a7a0bb'>A interface visual está pronta. "
            "A integração Groq e a memória serão ativadas na etapa 03.</p>"
        )
        chat_layout.addWidget(self.transcript, 1)

        composer = QHBoxLayout()
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Escreva uma mensagem...")
        self.message_input.returnPressed.connect(self._preview_message)
        self.send_button = QPushButton("Enviar")
        self.send_button.clicked.connect(self._preview_message)
        composer.addWidget(self.message_input, 1)
        composer.addWidget(self.send_button)
        chat_layout.addLayout(composer)

        footer = QHBoxLayout()
        self.voice_button = QPushButton("Voz: etapa 04")
        self.voice_button.setEnabled(False)
        self.settings_button = QPushButton("Configurações: etapa 03")
        self.settings_button.setEnabled(False)
        footer.addWidget(self.voice_button)
        footer.addStretch(1)
        footer.addWidget(self.settings_button)
        chat_layout.addLayout(footer)

        outer.addWidget(self.character_panel, 6)
        outer.addWidget(self.chat_panel, 5)
        self.setCentralWidget(root)

    def _preview_message(self) -> None:
        text = self.message_input.text().strip()
        if not text:
            return
        self.transcript.append(
            f"<p><b style='color:#bdaeff'>Você:</b> {escape(text)}</p>"
            "<p style='color:#a7a0bb'>A conversa com a Groq será habilitada na etapa 03.</p>"
        )
        self.message_input.clear()
