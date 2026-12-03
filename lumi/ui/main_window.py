from __future__ import annotations

from html import escape

from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from lumi.config import SettingsStore
from lumi.memory.store import MemoryStore
from lumi.services.chat_service import ChatService
from lumi.ui.character_view import CharacterView
from lumi.ui.settings_dialog import SettingsDialog
from lumi.workers import FunctionWorker


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Lumi — AI Companion 3D")
        self.resize(1180, 760)
        self.setMinimumSize(900, 600)

        self.settings_store = SettingsStore()
        self.memory = MemoryStore()
        self.worker: FunctionWorker | None = None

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
        self.character_view.loadFinished.connect(self.character_view.load_custom_character)
        character_layout.addWidget(self.character_view, 1)

        self.status_label = QLabel("Avatar procedural · VRM opcional")
        self.status_label.setObjectName("Subtitle")
        self.status_label.setWordWrap(True)
        character_layout.addWidget(self.status_label)

        self.chat_panel = QFrame()
        self.chat_panel.setObjectName("Panel")
        chat_layout = QVBoxLayout(self.chat_panel)
        chat_layout.setContentsMargins(16, 16, 16, 16)
        chat_layout.setSpacing(10)

        top = QHBoxLayout()
        titles = QVBoxLayout()
        chat_title = QLabel("Conversa")
        chat_title.setObjectName("Title")
        chat_subtitle = QLabel("Lumi · personalidade energética")
        chat_subtitle.setObjectName("Subtitle")
        titles.addWidget(chat_title)
        titles.addWidget(chat_subtitle)
        self.settings_button = QPushButton("Configurações")
        self.settings_button.clicked.connect(self._open_settings)
        top.addLayout(titles, 1)
        top.addWidget(self.settings_button)
        chat_layout.addLayout(top)

        self.transcript = QTextBrowser()
        self.transcript.setOpenExternalLinks(False)
        self.transcript.setPlaceholderText("Suas mensagens aparecerão aqui.")
        chat_layout.addWidget(self.transcript, 1)

        composer = QHBoxLayout()
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Escreva uma mensagem...")
        self.message_input.returnPressed.connect(self._send_message)
        self.send_button = QPushButton("Enviar")
        self.send_button.clicked.connect(self._send_message)
        composer.addWidget(self.message_input, 1)
        composer.addWidget(self.send_button)
        chat_layout.addLayout(composer)

        footer = QHBoxLayout()
        self.voice_button = QPushButton("Voz: etapa 04")
        self.voice_button.setEnabled(False)
        self.clear_button = QPushButton("Limpar conversa")
        self.clear_button.clicked.connect(self._clear_history)
        footer.addWidget(self.voice_button)
        footer.addStretch(1)
        footer.addWidget(self.clear_button)
        chat_layout.addLayout(footer)

        outer.addWidget(self.character_panel, 6)
        outer.addWidget(self.chat_panel, 5)
        self.setCentralWidget(root)
        self._restore_transcript()

    def _append_message(self, role: str, content: str) -> None:
        safe = escape(content).replace("\n", "<br>")
        if role == "user":
            self.transcript.append(
                f"<p><b style='color:#bdaeff'>Você</b><br>{safe}</p>"
            )
        else:
            self.transcript.append(
                f"<p><b style='color:#a98df9'>Lumi</b><br>{safe}</p>"
            )

    def _restore_transcript(self) -> None:
        for item in self.memory.recent_transcript(limit=40):
            self._append_message(item["role"], item["content"])

    def _send_message(self) -> None:
        text = self.message_input.text().strip()
        if not text or (self.worker and self.worker.isRunning()):
            return
        self.message_input.clear()

        if text.startswith("/remember "):
            note = text[len("/remember "):].strip()
            if note:
                self.memory.remember(note)
                self._append_message("user", text)
                self._append_message("assistant", "Guardei essa informação para conversas futuras.")
            return
        if text == "/memories":
            saved = self.memory.memories()
            content = "\n".join(f"• {item}" for item in saved) if saved else "Ainda não há lembranças salvas."
            self._append_message("assistant", content)
            return
        if text == "/clear":
            self._clear_history()
            return

        self._append_message("user", text)
        self.send_button.setEnabled(False)
        self.message_input.setEnabled(False)
        self.status_label.setText("Lumi está pensando...")
        self.character_view.set_emotion("thinking")

        service = ChatService(self.settings_store, self.memory)
        self.worker = FunctionWorker(lambda: service.respond(text), self)
        self.worker.succeeded.connect(self._on_response)
        self.worker.failed.connect(self._on_error)
        self.worker.finished.connect(self._worker_finished)
        self.worker.start()

    def _on_response(self, result: dict[str, str]) -> None:
        self._append_message("assistant", result["message"])
        self.character_view.set_emotion(result.get("emotion", "neutral"))
        self.status_label.setText("Lumi está pronta para conversar.")

    def _on_error(self, error: str) -> None:
        self._append_message(
            "assistant",
            f"Não consegui responder agora: {error}\nConfira a API Key, o modelo e sua conexão."
        )
        self.character_view.set_emotion("sad")
        self.status_label.setText("Não foi possível concluir a solicitação.")

    def _worker_finished(self) -> None:
        self.send_button.setEnabled(True)
        self.message_input.setEnabled(True)
        self.message_input.setFocus()
        self.worker = None

    def _open_settings(self) -> None:
        SettingsDialog(self.settings_store, self).exec()

    def _clear_history(self) -> None:
        answer = QMessageBox.question(
            self,
            "Limpar conversa",
            "Apagar o histórico de mensagens? As lembranças salvas serão mantidas.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.memory.clear_messages()
            self.transcript.clear()
            self.status_label.setText("Histórico de conversa limpo; lembranças preservadas.")
