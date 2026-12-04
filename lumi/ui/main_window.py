from __future__ import annotations

from html import escape
from pathlib import Path
from time import monotonic

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QTimer, QUrl, Qt
from PySide6.QtMultimedia import QAudioOutput, QMediaDevices, QMediaPlayer
from PySide6.QtWidgets import (
    QFrame,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QSplitter,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from lumi.config import SettingsStore
from lumi.character.model_manager import ModelImportError, import_model
from lumi.memory.store import MemoryStore
from lumi.memory.manager_dialog import MemoryManagerDialog
from lumi.interaction.minigames import MiniGameManager
from lumi.services.chat_service import ChatService
from lumi.ui.character_view import CharacterView
from lumi.ui.settings_dialog import SettingsDialog
from lumi.voice.providers import VoiceManager
from lumi.workers import FunctionWorker


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Lumi · Companheira virtual")
        self.resize(1280, 820)
        self.setMinimumSize(640, 560)

        self.settings_store = SettingsStore()
        self.memory = MemoryStore()
        self.games = MiniGameManager()
        self.worker: FunctionWorker | None = None
        self.voice_worker: FunctionWorker | None = None
        self.autonomy_worker: FunctionWorker | None = None
        self._last_user_activity = monotonic()
        self._last_autonomy_decision = monotonic()
        self._last_autonomous_behavior = None
        self.voice_enabled = bool(self.settings_store.load().get("voice_enabled", True))
        self.audio_output = QAudioOutput(self)
        self.media_devices = QMediaDevices(self)
        self.media_devices.audioOutputsChanged.connect(self._apply_audio_output_settings)
        self.media_player = QMediaPlayer(self)
        self.media_player.setAudioOutput(self.audio_output)
        self._apply_audio_output_settings()
        self.media_player.playbackStateChanged.connect(self._audio_state_changed)
        self.media_player.positionChanged.connect(self._update_lip_sync)
        self._audio_path: Path | None = None
        self._pending_spoken_result: dict[str, str] | None = None
        self._speech_generation = 0
        self._window_fade: QPropertyAnimation | None = None
        self._fade_started = False

        central = QWidget()
        central.setObjectName("AppRoot")
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # MetroList-inspired navigation rail: compact, dark and Material 3-like.
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(188)
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(14, 22, 14, 18)
        sidebar_layout.setSpacing(10)

        brand_row = QHBoxLayout()
        brand_mark = QLabel("L")
        brand_mark.setObjectName("BrandMark")
        brand_copy = QVBoxLayout()
        brand_copy.setSpacing(0)
        self.brand_name = QLabel("LUMI")
        self.brand_name.setObjectName("Brand")
        self.brand_caption = QLabel("COMPANION SPACE")
        self.brand_caption.setObjectName("Eyebrow")
        brand_copy.addWidget(self.brand_name)
        brand_copy.addWidget(self.brand_caption)
        brand_row.addWidget(brand_mark)
        brand_row.addLayout(brand_copy, 1)
        sidebar_layout.addLayout(brand_row)
        sidebar_layout.addSpacing(26)

        self.navigation_label = QLabel("ESPAÇO")
        self.navigation_label.setObjectName("NavigationLabel")
        sidebar_layout.addWidget(self.navigation_label)

        self.nav_home = QPushButton("⌂   Início")
        self.nav_chat = QPushButton("◷   Conversa")
        self.nav_character = QPushButton("◇   Personagem")
        self.nav_home.setToolTip("Início")
        self.nav_chat.setToolTip("Conversa")
        self.nav_character.setToolTip("Personagem")
        self._nav_buttons = {
            "home": self.nav_home,
            "chat": self.nav_chat,
            "character": self.nav_character,
        }
        for key, button in self._nav_buttons.items():
            button.setObjectName("NavButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            sidebar_layout.addWidget(button)
        self.nav_home.clicked.connect(lambda: self._show_content_mode("home"))
        self.nav_chat.clicked.connect(lambda: self._show_content_mode("chat"))
        self.nav_character.clicked.connect(lambda: self._show_content_mode("character"))
        sidebar_layout.addStretch(1)

        sidebar_divider = QFrame()
        sidebar_divider.setObjectName("SidebarDivider")
        sidebar_divider.setFixedHeight(1)
        sidebar_layout.addWidget(sidebar_divider)

        self.settings_button = QPushButton("⚙   Configurações")
        self.settings_button.setObjectName("SidebarSettings")
        self.settings_button.clicked.connect(self._open_settings)
        sidebar_layout.addWidget(self.settings_button)
        sidebar_layout.addSpacing(4)
        self.sidebar_version = QLabel("LUMI · DESKTOP")
        self.sidebar_version.setObjectName("SidebarVersion")
        sidebar_layout.addWidget(self.sidebar_version)

        root_layout.addWidget(self.sidebar)

        workspace = QWidget()
        workspace.setObjectName("Workspace")
        page = QVBoxLayout(workspace)
        page.setContentsMargins(22, 18, 22, 20)
        page.setSpacing(16)

        topbar = QHBoxLayout()
        topbar.setSpacing(12)
        page_titles = QVBoxLayout()
        page_titles.setSpacing(3)
        self.workspace_title = QLabel("Seu espaço")
        self.workspace_title.setObjectName("WorkspaceTitle")
        self.workspace_subtitle = QLabel("Converse, acompanhe a Lumi e personalize sua experiência.")
        self.workspace_subtitle.setObjectName("Subtitle")
        page_titles.addWidget(self.workspace_title)
        page_titles.addWidget(self.workspace_subtitle)
        topbar.addLayout(page_titles, 1)
        self.fullscreen_button = QPushButton("Tela cheia")
        self.fullscreen_button.setObjectName("GhostButton")
        self.fullscreen_button.clicked.connect(self._toggle_fullscreen)
        topbar.addWidget(self.fullscreen_button)
        page.addLayout(topbar)

        self.content_splitter = QSplitter(Qt.Orientation.Horizontal)
        self.content_splitter.setChildrenCollapsible(False)
        self.content_splitter.setHandleWidth(6)

        self.character_panel = QFrame()
        self.character_panel.setObjectName("AvatarPanel")
        character_layout = QVBoxLayout(self.character_panel)
        character_layout.setContentsMargins(18, 18, 18, 16)
        character_layout.setSpacing(12)

        avatar_header = QHBoxLayout()
        avatar_titles = QVBoxLayout()
        avatar_kicker = QLabel("ESPAÇO 3D")
        avatar_kicker.setObjectName("Eyebrow")
        avatar_name = QLabel("Lumi")
        avatar_name.setObjectName("Title")
        avatar_titles.addWidget(avatar_kicker)
        avatar_titles.addWidget(avatar_name)
        avatar_header.addLayout(avatar_titles)
        avatar_header.addStretch(1)
        self.avatar_state = QLabel("●  ONLINE")
        self.avatar_state.setObjectName("StatusPill")
        avatar_header.addWidget(self.avatar_state)
        character_layout.addLayout(avatar_header)

        self.character_view = CharacterView()
        self.character_view.set_performance_profile(
            self.settings_store.load().get("performance_profile", "balanced")
        )
        self.character_view.setMinimumWidth(0)
        self.character_view.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        character_layout.addWidget(self.character_view, 1)

        character_footer = QHBoxLayout()
        self.status_label = QLabel("Pronta para conversar")
        self.status_label.setObjectName("Subtitle")
        self.status_label.setWordWrap(True)
        character_footer.addWidget(self.status_label, 1)
        self.voice_button = QPushButton("Voz ligada" if self.voice_enabled else "Voz desligada")
        self.voice_button.setObjectName("GhostButton")
        self.voice_button.clicked.connect(self._toggle_voice)
        character_footer.addWidget(self.voice_button)
        self.model_button = QPushButton("Trocar modelo")
        self.model_button.setObjectName("GhostButton")
        self.model_button.clicked.connect(self._import_model)
        character_footer.addWidget(self.model_button)
        character_layout.addLayout(character_footer)

        self.chat_panel = QFrame()
        self.chat_panel.setObjectName("Panel")
        chat_layout = QVBoxLayout(self.chat_panel)
        chat_layout.setContentsMargins(20, 18, 20, 16)
        chat_layout.setSpacing(14)

        chat_header = QHBoxLayout()
        chat_titles = QVBoxLayout()
        chat_title = QLabel("Conversa")
        chat_title.setObjectName("Title")
        chat_subtitle = QLabel("Um papo tranquilo, sem formalidade.")
        chat_subtitle.setObjectName("Subtitle")
        chat_titles.addWidget(chat_title)
        chat_titles.addWidget(chat_subtitle)
        chat_header.addLayout(chat_titles, 1)
        self.memories_button = QPushButton("Memórias")
        self.memories_button.setObjectName("GhostButton")
        self.memories_button.clicked.connect(self._manage_memories)
        chat_header.addWidget(self.memories_button)
        self.clear_button = QPushButton("Limpar")
        self.clear_button.setObjectName("GhostButton")
        self.clear_button.clicked.connect(self._clear_history)
        chat_header.addWidget(self.clear_button)
        chat_layout.addLayout(chat_header)

        self.transcript = QTextBrowser()
        self.transcript.setOpenExternalLinks(False)
        self.transcript.setPlaceholderText("Suas mensagens aparecerão aqui.")
        self.transcript.setStyleSheet(
            "QTextBrowser { background: transparent; border: 0; padding: 4px; }"
        )
        chat_layout.addWidget(self.transcript, 1)

        composer = QHBoxLayout()
        composer.setSpacing(10)
        self.message_input = QLineEdit()
        self.message_input.setMinimumHeight(48)
        self.message_input.setPlaceholderText("Escreva uma mensagem para a Lumi...")
        self.message_input.returnPressed.connect(self._send_message)
        self.message_input.textEdited.connect(self._on_message_edited)
        self.send_button = QPushButton("Enviar  ➤")
        self.send_button.setObjectName("SendButton")
        self.send_button.clicked.connect(self._send_message)
        composer.addWidget(self.message_input, 1)
        composer.addWidget(self.send_button)
        chat_layout.addLayout(composer)

        hint = QLabel("ENTER PARA ENVIAR  ·  /remember para salvar uma lembrança")
        hint.setObjectName("Hint")
        chat_layout.addWidget(hint)

        self.content_splitter.addWidget(self.character_panel)
        self.content_splitter.addWidget(self.chat_panel)
        self.content_splitter.setStretchFactor(0, 5)
        self.content_splitter.setStretchFactor(1, 6)
        self.content_splitter.setSizes([500, 560])
        page.addWidget(self.content_splitter, 1)

        root_layout.addWidget(workspace, 1)
        self.setCentralWidget(central)
        self._show_content_mode("home")

        self._update_responsive_layout()
        self._apply_display_settings()

        self._restore_transcript()
        if not self.memory.recent_transcript(limit=1):
            self._append_message(
                "assistant",
                "Oi! Eu sou a Lumi. Pode puxar assunto, contar como foi seu dia ou pedir ajuda com alguma coisa."
            )

        self.autonomy_timer = QTimer(self)
        self.autonomy_timer.setInterval(5000)
        self.autonomy_timer.timeout.connect(self._maybe_request_autonomous_behavior)
        self.autonomy_timer.start()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        if self._fade_started:
            return
        self._fade_started = True
        if not bool(self.settings_store.load().get("ui_animations", True)):
            return
        self.setWindowOpacity(0.0)
        self._window_fade = QPropertyAnimation(self, b"windowOpacity", self)
        self._window_fade.setDuration(190)
        self._window_fade.setStartValue(0.0)
        self._window_fade.setEndValue(1.0)
        self._window_fade.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._window_fade.start()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._update_responsive_layout()

    def _update_responsive_layout(self) -> None:
        if not hasattr(self, "content_splitter"):
            return
        compact = self.width() < 1050
        collapsed_sidebar = self.width() < 860
        self.sidebar.setFixedWidth(76 if collapsed_sidebar else 188)
        self.brand_name.setVisible(not collapsed_sidebar)
        self.brand_caption.setVisible(not collapsed_sidebar)
        self.navigation_label.setVisible(not collapsed_sidebar)
        self.sidebar_version.setVisible(not collapsed_sidebar)
        self.nav_home.setText("⌂" if collapsed_sidebar else "⌂   Início")
        self.nav_chat.setText("◷" if collapsed_sidebar else "◷   Conversa")
        self.nav_character.setText("◇" if collapsed_sidebar else "◇   Personagem")
        self.settings_button.setText("⚙" if collapsed_sidebar else "⚙   Configurações")
        orientation = Qt.Orientation.Vertical if compact else Qt.Orientation.Horizontal
        if self.content_splitter.orientation() != orientation:
            self.content_splitter.setOrientation(orientation)
            self.content_splitter.setSizes([390, 470] if compact else [500, 560])

    def _show_content_mode(self, mode: str) -> None:
        """Switch between the combined home view and focused chat/character views."""
        selected = mode if mode in {"home", "chat", "character"} else "home"
        self.character_panel.setVisible(selected != "chat")
        self.chat_panel.setVisible(selected != "character")
        self._content_mode = selected

        titles = {
            "home": ("Seu espaço", "Converse, acompanhe a Lumi e personalize sua experiência."),
            "chat": ("Conversa", "Seu histórico e suas mensagens com a Lumi."),
            "character": ("Personagem 3D", "Importe e acompanhe seu próprio modelo 3D."),
        }
        self.workspace_title.setText(titles[selected][0])
        self.workspace_subtitle.setText(titles[selected][1])
        for key, button in self._nav_buttons.items():
            active = key == selected
            button.setProperty("active", active)
            button.style().unpolish(button)
            button.style().polish(button)
            button.update()

        if selected == "home":
            self.content_splitter.setSizes([500, 560])
        elif selected == "chat":
            self.content_splitter.setSizes([0, 1000])
        else:
            self.content_splitter.setSizes([1000, 0])

    def _apply_display_settings(self) -> None:
        settings = self.settings_store.load()
        mode = settings.get("display_mode", "windowed")
        size_text = str(settings.get("window_resolution", "1280x820"))
        try:
            width, height = (int(value) for value in size_text.lower().split("x", 1))
        except (TypeError, ValueError):
            width, height = 1280, 820

        screen = self.screen()
        available = screen.availableGeometry() if screen else self.geometry()
        width = max(640, min(width, available.width()))
        height = max(560, min(height, available.height()))
        if mode == "fullscreen":
            self.showFullScreen()
            self.fullscreen_button.setText("Sair da tela cheia")
        else:
            self.showNormal()
            self.resize(width, height)
            self.fullscreen_button.setText("Tela cheia")

    def _toggle_fullscreen(self) -> None:
        settings = self.settings_store.load()
        if self.isFullScreen():
            settings["display_mode"] = "windowed"
            self.settings_store.save(settings)
            self.showNormal()
            self._apply_display_settings()
        else:
            settings["display_mode"] = "fullscreen"
            self.settings_store.save(settings)
            self.showFullScreen()
            self.fullscreen_button.setText("Sair da tela cheia")

    def _append_message(self, role: str, content: str) -> None:
        safe = escape(content).replace("\n", "<br>")
        if role == "user":
            html = (
                "<table width='100%' cellspacing='0' cellpadding='0'><tr><td align='right'>"
                "<table cellspacing='0' cellpadding='11' style='background-color:#373044; "
                "border-radius:13px;'><tr><td>"
                f"<span style='color:#d8c8ff;font-size:9pt;font-weight:600'>VOCÊ</span><br>"
                f"<span style='color:#f4f7f5'>{safe}</span>"
                "</td></tr></table></td></tr></table><br>"
            )
        else:
            html = (
                "<table width='100%' cellspacing='0' cellpadding='0'><tr><td align='left'>"
                "<table cellspacing='0' cellpadding='11' style='background-color:#24232d; "
                "border-radius:13px;'><tr><td>"
                "<span style='color:#c4b1ff;font-size:9pt;font-weight:600'>LUMI</span><br>"
                f"<span style='color:#edf2ef'>{safe}</span>"
                "</td></tr></table></td></tr></table><br>"
            )
        self.transcript.append(html)

    def _restore_transcript(self) -> None:
        for item in self.memory.recent_transcript(limit=40):
            self._append_message(item["role"], item["content"])

    def _on_message_edited(self, value: str) -> None:
        self._last_user_activity = monotonic()
        self.character_view.set_behavior_state("listening" if value.strip() else "idle")

    def _send_message(self) -> None:
        text = self.message_input.text().strip()
        if (
            not text
            or (self.worker and self.worker.isRunning())
            or (self.voice_worker and self.voice_worker.isRunning())
        ):
            return
        self._last_user_activity = monotonic()
        self.character_view.clear_behavior()
        self._speech_generation += 1
        self._pending_spoken_result = None
        self.media_player.stop()
        self.character_view.set_talking(False)
        self.character_view.set_behavior_state("thinking")
        self.message_input.clear()

        if text == "/games":
            self._append_message(
                "assistant",
                "Atividades disponíveis:\n/game rps — pedra, papel e tesoura\n"
                "/game quiz — perguntas rápidas\n/game guess — adivinhe um número\n"
                "/game stop — encerrar a atividade"
            )
            self.character_view.set_behavior_state("idle")
            self.status_label.setText("Atividades disponíveis")
            return
        if text == "/game stop":
            message = self.games.stop()
            self._append_message("user", text)
            self._append_message("assistant", message)
            self.memory.add_message("user", text)
            self.memory.add_message("assistant", message)
            self.character_view.set_behavior_state("idle")
            self.status_label.setText("Atividade encerrada")
            return
        if text.startswith("/game "):
            game_name = text.split(maxsplit=1)[1].strip()
            message = self.games.start(game_name)
            self._append_message("user", text)
            self._append_message("assistant", message)
            self.memory.add_message("user", text)
            self.memory.add_message("assistant", message)
            self.character_view.set_behavior_state("idle")
            self.status_label.setText("Atividade local")
            return

        if text.startswith("/remember "):
            note = text[len("/remember "):].strip()
            if note:
                self.memory.remember(note)
                self._append_message("user", text)
                self._append_message("assistant", "Anotado. Vou considerar isso nas próximas conversas.")
            return
        if text == "/memories":
            saved = self.memory.memories()
            content = "\n".join(f"• {item}" for item in saved) if saved else "Ainda não há lembranças salvas."
            self._append_message("assistant", content)
            return
        if text == "/clear":
            self._clear_history()
            self.character_view.set_behavior_state("idle")
            return
        if self.games.active:
            self._append_message("user", text)
            self.memory.add_message("user", text)
            message = self.games.handle_input(text)
            self._append_message("assistant", message)
            self.memory.add_message("assistant", message)
            self.character_view.set_behavior_state("idle")
            self.status_label.setText("Atividade local")
            return

        self._append_message("user", text)
        self.send_button.setEnabled(False)
        self.message_input.setEnabled(False)
        self.status_label.setText("Pensando...")
        self.avatar_state.setText("●  THINKING")
        self.character_view.set_emotion("thinking")

        service = ChatService(self.settings_store, self.memory)
        self.worker = FunctionWorker(lambda: service.respond(text), self)
        self.worker.succeeded.connect(self._on_response)
        self.worker.failed.connect(self._on_error)
        self.worker.finished.connect(self._worker_finished)
        self.worker.start()

    def _on_response(self, result: dict[str, str]) -> None:
        if self.voice_enabled:
            # Keep the text hidden until its audio is ready; both become visible
            # in the same UI event, so the transcript and speech start together.
            self._pending_spoken_result = result
            self._speak(result["message"])
        else:
            self._display_response(result)

    def _display_response(self, result: dict[str, str]) -> None:
        self._append_message("assistant", result["message"])
        self.character_view.set_emotion(result.get("emotion", "neutral"))
        self.character_view.set_behavior_state("idle")
        self.character_view.apply_behavior(result.get("behavior", {}))
        self.status_label.setText("Pronta para conversar")
        self.avatar_state.setText("●  ONLINE")

    def _on_error(self, error: str) -> None:
        self._append_message(
            "assistant",
            f"Não consegui responder agora: {error}\nConfira a API Key, o modelo e sua conexão."
        )
        self.character_view.set_emotion("sad")
        self.character_view.set_behavior_state("idle")
        self.status_label.setText("Não foi possível concluir")
        self.avatar_state.setText("●  ERROR")

    def _worker_finished(self) -> None:
        finished_worker = self.worker
        self.worker = None
        if finished_worker is not None:
            finished_worker.deleteLater()
        self._update_input_state()

    def _update_input_state(self) -> None:
        busy = bool(
            (self.worker and self.worker.isRunning())
            or (self.voice_worker and self.voice_worker.isRunning())
        )
        self.send_button.setEnabled(not busy)
        self.message_input.setEnabled(not busy)
        if not busy:
            self.message_input.setFocus()

    def _speak(self, text: str) -> None:
        if self.voice_worker and self.voice_worker.isRunning():
            self._voice_error("A síntese anterior ainda está em andamento.", self._speech_generation)
            return
        self.status_label.setText("Preparando áudio e texto...")
        self.avatar_state.setText("●  VOICE PREP")
        manager = VoiceManager(self.settings_store)
        generation = self._speech_generation
        worker = FunctionWorker(lambda: manager.synthesize(text), self)
        self.voice_worker = worker
        worker.succeeded.connect(
            lambda path, token=generation: self._play_audio(path, token)
        )
        worker.failed.connect(
            lambda error, token=generation: self._voice_error(error, token)
        )
        worker.finished.connect(
            lambda finished_worker=worker: self._voice_worker_finished(finished_worker)
        )
        worker.start()

    def _play_audio(self, path: Path, generation: int) -> None:
        if generation != self._speech_generation or not self.voice_enabled:
            return
        result = self._pending_spoken_result
        if result is not None:
            self._display_response(result)
            self._pending_spoken_result = None
        self._audio_path = Path(path)
        self.media_player.setSource(QUrl.fromLocalFile(str(self._audio_path)))
        spoken_text = result.get("message", "") if result else ""
        self.character_view.set_lip_sync_text(spoken_text)
        self.character_view.set_lip_sync_progress(0.0)
        self.media_player.play()
        self.character_view.set_talking(True)
        self.character_view.set_behavior_state("speaking")
        self.status_label.setText("Falando...")
        self.avatar_state.setText("●  SPEAKING")

    def _update_lip_sync(self, position_ms: int) -> None:
        duration_ms = self.media_player.duration()
        if duration_ms > 0:
            self.character_view.set_lip_sync_progress(position_ms / duration_ms)

    def _voice_error(self, error: str, generation: int) -> None:
        if generation != self._speech_generation:
            return
        result = self._pending_spoken_result
        if result is not None:
            self._display_response(result)
            self._pending_spoken_result = None
        self.character_view.set_talking(False)
        self.status_label.setText(f"Texto exibido · voz indisponível: {error}")
        self.avatar_state.setText("●  ONLINE")

    def _voice_worker_finished(self, worker: FunctionWorker) -> None:
        if self.voice_worker is worker:
            self.voice_worker = None
        worker.deleteLater()
        self._update_input_state()

    def _apply_audio_output_settings(self) -> None:
        selected_id = str(
            self.settings_store.load().get("audio_output_device", "") or ""
        )
        devices = self.media_devices.audioOutputs()
        selected = None
        if selected_id:
            selected = next(
                (device for device in devices if bytes(device.id()).hex() == selected_id),
                None,
            )
        if selected is None:
            selected = self.media_devices.defaultAudioOutput()
        self.audio_output.setDevice(selected)

    def _audio_state_changed(self, state) -> None:
        if state == QMediaPlayer.PlaybackState.StoppedState:
            self.character_view.set_lip_sync_progress(1.0)
            self.character_view.set_talking(False)
            self.character_view.set_behavior_state("idle")
            self.avatar_state.setText("●  ONLINE")
            if self.status_label.text() == "Falando...":
                self.status_label.setText("Pronta para conversar")

    def _toggle_voice(self) -> None:
        self.voice_enabled = not self.voice_enabled
        settings = self.settings_store.load()
        settings["voice_enabled"] = self.voice_enabled
        self.settings_store.save(settings)
        if not self.voice_enabled:
            self._speech_generation += 1
            self.media_player.stop()
            self.character_view.set_lip_sync_progress(1.0)
            self.character_view.set_talking(False)
            if self._pending_spoken_result is not None:
                self._display_response(self._pending_spoken_result)
                self._pending_spoken_result = None
            self.status_label.setText("Voz desativada")
            self.avatar_state.setText("●  ONLINE")
        self.voice_button.setText("Voz ligada" if self.voice_enabled else "Voz desligada")

    def _import_model(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Escolher personagem 3D",
            str(Path.home()),
            "Modelos 3D (*.vrm *.glb *.gltf *.fbx *.obj *.stl);;Todos os arquivos (*.*)",
        )
        if not file_path:
            return
        try:
            imported_path = import_model(file_path)
        except (ModelImportError, OSError) as exc:
            QMessageBox.warning(self, "Não foi possível importar", str(exc))
            return

        settings = self.settings_store.load()
        settings["character_model_path"] = str(imported_path)
        self.settings_store.save(settings)
        self.character_view.load_model(imported_path)
        self.status_label.setText(f"Modelo selecionado: {imported_path.name}")
        self.avatar_state.setText("●  ONLINE")

    def _open_settings(self) -> None:
        dialog = SettingsDialog(self.settings_store, self)
        if dialog.exec():
            settings = self.settings_store.load()
            self._apply_display_settings()
            self._apply_audio_output_settings()
            self.character_view.set_performance_profile(
                settings.get("performance_profile", "balanced")
            )
            model_path = str(settings.get("character_model_path") or "").strip()
            if model_path and Path(model_path).is_file():
                self.character_view.load_model(model_path)
                self.status_label.setText(f"Modelo selecionado: {Path(model_path).name}")
                self.avatar_state.setText("●  ONLINE")
            else:
                self.character_view.reset_model()
                self.status_label.setText("Nenhum modelo 3D carregado")
                self.avatar_state.setText("●  ONLINE")

    def _maybe_request_autonomous_behavior(self) -> None:
        settings = self.settings_store.load()
        if not bool(settings.get("autonomy_enabled", True)):
            return
        if not self.character_panel.isVisible() or self.isMinimized():
            return
        model_path = Path(str(settings.get("character_model_path") or "")).expanduser()
        if not model_path.is_file():
            return

        try:
            interval = max(30, min(180, int(settings.get("autonomy_interval_seconds", 45))))
        except (TypeError, ValueError):
            interval = 45
        now = monotonic()
        if now - self._last_user_activity < interval:
            return
        if now - self._last_autonomy_decision < interval:
            return
        if (
            (self.worker and self.worker.isRunning())
            or (self.voice_worker and self.voice_worker.isRunning())
            or (self.autonomy_worker and self.autonomy_worker.isRunning())
            or self.media_player.playbackState() == QMediaPlayer.PlaybackState.PlayingState
        ):
            return

        self._last_autonomy_decision = now
        service = ChatService(self.settings_store, self.memory)
        worker = FunctionWorker(
            lambda: service.decide_idle_behavior(self._last_autonomous_behavior), self
        )
        self.autonomy_worker = worker
        worker.succeeded.connect(self._on_autonomous_behavior)
        worker.failed.connect(lambda _error: None)
        worker.finished.connect(
            lambda finished_worker=worker: self._autonomy_worker_finished(finished_worker)
        )
        worker.start()

    def _on_autonomous_behavior(self, result) -> None:
        if not isinstance(result, dict):
            return
        if (
            (self.worker and self.worker.isRunning())
            or (self.voice_worker and self.voice_worker.isRunning())
            or monotonic() - self._last_user_activity < 3
        ):
            return
        behavior = result.get("behavior", {})
        if not isinstance(behavior, dict) or float(behavior.get("intensity", 0) or 0) <= 0:
            return
        emotion = result.get("emotion", "neutral")
        if emotion != "neutral":
            self.character_view.set_emotion(emotion)
        self.character_view.apply_behavior(behavior)
        self._last_autonomous_behavior = behavior

    def _autonomy_worker_finished(self, worker: FunctionWorker) -> None:
        if self.autonomy_worker is worker:
            self.autonomy_worker = None
        worker.deleteLater()

    def _manage_memories(self) -> None:
        MemoryManagerDialog(self.memory, self).exec()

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
            self._append_message(
                "assistant",
                "Conversa limpa. Quando quiser, podemos começar de novo."
            )
            self.status_label.setText("Histórico limpo · lembranças preservadas")
            self.avatar_state.setText("●  ONLINE")
