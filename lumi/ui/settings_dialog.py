from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaDevices, QMediaPlayer
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QScrollArea,
    QWidget,
)

from lumi.character.model_manager import ModelImportError, import_model
from lumi.config import SettingsStore
from lumi.voice.providers import CartesiaProvider
from lumi.workers import FunctionWorker


class SettingsDialog(QDialog):
    def __init__(self, store: SettingsStore, parent=None) -> None:
        super().__init__(parent)
        self.store = store
        self.setWindowTitle("Configurações · Lumi")
        self.setMinimumSize(0, 0)
        available = self.screen().availableGeometry()
        self.setMaximumSize(int(available.width() * 0.96), int(available.height() * 0.94))
        self.resize(
            min(700, int(available.width() * 0.92)),
            min(780, int(available.height() * 0.90)),
        )
        self.setModal(True)

        settings = store.load()
        secrets = store.load_secrets()
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(22, 22, 22, 22)
        root_layout.setSpacing(10)

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(0, 0, 0, 4)
        layout.setSpacing(13)

        heading = QLabel("Configurações")
        heading.setObjectName("Title")
        intro = QLabel("Personalize a inteligência, a personagem, a voz e o modelo 3D.")
        intro.setObjectName("Subtitle")
        layout.addWidget(heading)
        layout.addWidget(intro)

        display_group = QGroupBox("Tela e resolução")
        display_form = QFormLayout(display_group)
        self.display_mode = QComboBox()
        self.display_mode.addItem("Janela", "windowed")
        self.display_mode.addItem("Tela cheia", "fullscreen")
        self.display_mode.setCurrentIndex(
            max(0, self.display_mode.findData(settings.get("display_mode", "windowed")))
        )
        self.window_resolution = QComboBox()
        resolutions = [
            ("800 × 600", "800x600"),
            ("1024 × 768", "1024x768"),
            ("1280 × 720", "1280x720"),
            ("1280 × 800", "1280x800"),
            ("1280 × 820", "1280x820"),
            ("1366 × 768", "1366x768"),
            ("1600 × 900", "1600x900"),
            ("1920 × 1080", "1920x1080"),
        ]
        for label, value in resolutions:
            self.window_resolution.addItem(label, value)
        current_resolution = settings.get("window_resolution", "1280x820")
        index = self.window_resolution.findData(current_resolution)
        if index < 0:
            self.window_resolution.addItem(current_resolution.replace("x", " × "), current_resolution)
            index = self.window_resolution.count() - 1
        self.window_resolution.setCurrentIndex(index)
        display_form.addRow("Modo de exibição", self.display_mode)
        display_form.addRow("Tamanho da janela", self.window_resolution)
        display_help = QLabel(
            "A resolução define o tamanho da janela, sem alterar a resolução do Windows. "
            "Em tela cheia, a Lumi usa automaticamente a resolução atual do monitor."
        )
        display_help.setWordWrap(True)
        display_help.setObjectName("Subtitle")
        display_form.addRow(display_help)
        layout.addWidget(display_group)

        performance_group = QGroupBox("Desempenho e interface")
        performance_form = QFormLayout(performance_group)
        self.performance_profile = QComboBox()
        self.performance_profile.addItem("Economia · menos recursos", "economy")
        self.performance_profile.addItem("Equilibrado · recomendado", "balanced")
        self.performance_profile.addItem("Qualidade · mais fluidez", "quality")
        self.performance_profile.setCurrentIndex(
            max(0, self.performance_profile.findData(
                settings.get("performance_profile", "balanced")
            ))
        )
        self.ui_animations = QCheckBox("Usar transições suaves da interface")
        self.ui_animations.setChecked(bool(settings.get("ui_animations", True)))
        performance_form.addRow("Perfil do personagem 3D", self.performance_profile)
        performance_form.addRow(self.ui_animations)
        performance_help = QLabel(
            "Economia reduz a renderização para computadores modestos. "
            "Qualidade aumenta a taxa de quadros. As animações da interface "
            "podem ser desligadas separadamente."
        )
        performance_help.setWordWrap(True)
        performance_help.setObjectName("Subtitle")
        performance_form.addRow(performance_help)
        layout.addWidget(performance_group)

        autonomy_group = QGroupBox("Autonomia corporal")
        autonomy_form = QFormLayout(autonomy_group)
        self.autonomy_enabled = QCheckBox(
            "Permitir decisões espontâneas de movimento enquanto a Lumi estiver ociosa"
        )
        self.autonomy_enabled.setChecked(bool(settings.get("autonomy_enabled", True)))
        self.autonomy_interval = QComboBox()
        for label, value in [
            ("30 segundos · mais frequente", 30),
            ("45 segundos · equilibrado", 45),
            ("60 segundos", 60),
            ("90 segundos · menos chamadas", 90),
        ]:
            self.autonomy_interval.addItem(label, value)
        interval_index = self.autonomy_interval.findData(
            int(settings.get("autonomy_interval_seconds", 45))
        )
        self.autonomy_interval.setCurrentIndex(max(0, interval_index))
        self.autonomy_interval.setEnabled(self.autonomy_enabled.isChecked())
        self.autonomy_enabled.toggled.connect(self.autonomy_interval.setEnabled)

        self.behavior_intensity = QComboBox()
        for label, value in [
            ("Discreta", 0.55),
            ("Natural · recomendada", 0.8),
            ("Expressiva", 1.0),
        ]:
            self.behavior_intensity.addItem(label, value)
        intensity_index = self.behavior_intensity.findData(
            float(settings.get("behavior_intensity", 0.8))
        )
        self.behavior_intensity.setCurrentIndex(max(0, intensity_index))
        autonomy_form.addRow(self.autonomy_enabled)
        autonomy_form.addRow("Intervalo entre decisões ociosas", self.autonomy_interval)
        autonomy_form.addRow("Intensidade dos movimentos", self.behavior_intensity)
        autonomy_help = QLabel(
            "Os gestos das respostas normais são escolhidos na própria chamada de conversa. "
            "A autonomia ociosa faz uma chamada extra à Groq no intervalo escolhido, somente "
            "quando há um modelo 3D carregado e a janela está sem atividade. "
            "Desative esta opção para não gerar chamadas extras em segundo plano."
        )
        autonomy_help.setWordWrap(True)
        autonomy_help.setObjectName("Subtitle")
        autonomy_form.addRow(autonomy_help)
        layout.addWidget(autonomy_group)

        audio_group = QGroupBox("Saída de áudio")
        audio_form = QFormLayout(audio_group)
        self.audio_output_device = QComboBox()
        self._populate_audio_outputs(str(settings.get("audio_output_device", "")))
        refresh_audio_button = QPushButton("Atualizar dispositivos")
        refresh_audio_button.setObjectName("GhostButton")
        refresh_audio_button.clicked.connect(
            lambda: self._populate_audio_outputs(
                str(self.audio_output_device.currentData() or "")
            )
        )
        audio_actions = QHBoxLayout()
        audio_actions.addWidget(self.audio_output_device, 1)
        audio_actions.addWidget(refresh_audio_button)
        audio_form.addRow("Reproduzir em", audio_actions)
        audio_help = QLabel(
            "Escolha os alto-falantes, fones ou outro dispositivo de saída. "
            "A opção padrão acompanha o dispositivo selecionado no Windows."
        )
        audio_help.setWordWrap(True)
        audio_help.setObjectName("Subtitle")
        audio_form.addRow(audio_help)
        layout.addWidget(audio_group)

        ai_group = QGroupBox("Inteligência")
        ai_form = QFormLayout(ai_group)
        self.groq_key = QLineEdit(secrets.get("GROQ_API_KEY", ""))
        self.groq_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.model = QLineEdit(settings.get("model", "openai/gpt-oss-120b"))
        self.language = QComboBox()
        for label, value in [
            ("Automático", "auto"),
            ("Português brasileiro", "pt-BR"),
            ("English", "en"),
            ("Español", "es"),
        ]:
            self.language.addItem(label, value)
        self.language.setCurrentIndex(
            max(0, self.language.findData(settings.get("language", "auto")))
        )
        ai_form.addRow("Groq API Key", self.groq_key)
        ai_form.addRow("Modelo Groq", self.model)
        ai_form.addRow("Idioma", self.language)
        layout.addWidget(ai_group)

        context_group = QGroupBox("Instruções e contexto enviados à IA")
        context_layout = QVBoxLayout(context_group)
        context_help = QLabel(
            "Este é o texto que orienta a Lumi em TODAS as conversas. Escreva aqui "
            "a personalidade, o jeito de falar, regras de comportamento, interesses, "
            "preferências e informações que ela deve considerar. O conteúdo é enviado "
            "como parte das instruções da IA a cada mensagem. Não coloque senhas ou "
            "chaves de API aqui."
        )
        context_help.setWordWrap(True)
        context_help.setObjectName("Subtitle")
        context_layout.addWidget(context_help)
        self.custom_context = QPlainTextEdit()
        self.custom_context.setPlaceholderText(
            "Exemplo: Lumi é curiosa, gosta de tecnologia e jogos, fala de forma "
            "casual e usa humor leve quando combina com a conversa..."
        )
        self.custom_context.setPlainText(settings.get("custom_context", ""))
        self.custom_context.setMinimumHeight(150)
        self.custom_context.textChanged.connect(self._update_context_count)
        context_layout.addWidget(self.custom_context)
        context_actions = QHBoxLayout()
        self.context_count = QLabel("0 / 8.000 caracteres")
        self.context_count.setObjectName("Subtitle")
        context_actions.addWidget(self.context_count)
        context_actions.addStretch(1)
        clear_context_button = QPushButton("Limpar contexto")
        clear_context_button.setObjectName("GhostButton")
        clear_context_button.clicked.connect(self.custom_context.clear)
        context_actions.addWidget(clear_context_button)
        context_layout.addLayout(context_actions)
        context_limit = QLabel(
            "O contexto fica salvo no computador e é aplicado nas próximas respostas. "
            "As regras básicas de segurança da Lumi continuam valendo."
        )
        context_limit.setWordWrap(True)
        context_limit.setObjectName("Subtitle")
        context_layout.addWidget(context_limit)
        self._update_context_count()
        layout.addWidget(context_group)

        model_group = QGroupBox("Personagem 3D")
        model_layout = QVBoxLayout(model_group)
        self.model_path = QLineEdit(settings.get("character_model_path", ""))
        self.model_path.setReadOnly(True)
        self.model_path.setPlaceholderText("Nenhum modelo importado")
        model_layout.addWidget(QLabel("Modelo atualmente selecionado"))
        model_layout.addWidget(self.model_path)

        model_buttons = QHBoxLayout()
        self.choose_model_button = QPushButton("Importar modelo 3D")
        self.choose_model_button.clicked.connect(self._choose_model)
        self.default_model_button = QPushButton("Remover modelo")
        self.default_model_button.setObjectName("GhostButton")
        self.default_model_button.clicked.connect(self._reset_model)
        model_buttons.addWidget(self.choose_model_button)
        model_buttons.addWidget(self.default_model_button)
        model_layout.addLayout(model_buttons)

        model_help = QLabel(
            "Formatos: VRM, GLB, glTF, FBX, OBJ e STL. Para glTF, FBX e OBJ, "
            "a Lumi copia também a pasta de arquivos auxiliares para preservar "
            "texturas e materiais. Limite de importação: 512 MB."
        )
        model_help.setWordWrap(True)
        model_help.setObjectName("Subtitle")
        model_layout.addWidget(model_help)
        layout.addWidget(model_group)

        voice_group = QGroupBox("Voz da personagem")
        voice_form = QFormLayout(voice_group)
        self.provider = QComboBox()
        self.provider.addItem("Piper · local e gratuito", "piper")
        self.provider.addItem("Cartesia Sonic · baixa latência", "cartesia")
        self.provider.addItem("Fish Audio · API", "fish_audio")
        self.provider.addItem("ElevenLabs · API", "elevenlabs")
        self.provider.setCurrentIndex(
            max(0, self.provider.findData(settings.get("tts_provider", "piper")))
        )

        self.voice_style = QComboBox()
        self.voice_style.addItem("Natural", "natural")
        self.voice_style.addItem("Energética e expressiva", "energetic")
        self.voice_style.addItem("Suave e tranquila", "soft")
        self.voice_style.setCurrentIndex(
            max(0, self.voice_style.findData(settings.get("voice_style", "natural")))
        )

        self.piper_voice = QComboBox()
        self.piper_voice.addItem("Faber · português brasileiro", "pt_BR-faber-medium")
        self.piper_voice.addItem("Cadu · português brasileiro", "pt_BR-cadu-medium")
        self.piper_voice.addItem("Jeff · português brasileiro", "pt_BR-jeff-medium")
        self.piper_voice.setCurrentIndex(
            max(0, self.piper_voice.findData(settings.get("piper_voice_id", "pt_BR-faber-medium")))
        )

        self.fish_key = QLineEdit(secrets.get("FISH_AUDIO_API_KEY", ""))
        self.fish_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.fish_voice = QLineEdit(settings.get("fish_voice_id", ""))
        self.fish_model = QLineEdit(settings.get("fish_model", "s2.1-pro"))

        self.eleven_key = QLineEdit(secrets.get("ELEVENLABS_API_KEY", ""))
        self.eleven_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.eleven_voice = QLineEdit(settings.get("elevenlabs_voice_id", ""))
        self.eleven_model = QLineEdit(settings.get("elevenlabs_model", "eleven_multilingual_v2"))

        self.cartesia_key = QLineEdit(secrets.get("CARTESIA_API_KEY", ""))
        self.cartesia_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.cartesia_voice = QComboBox()
        self.cartesia_voice.setEditable(True)
        self.cartesia_voice.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        saved_cartesia_voice = str(settings.get("cartesia_voice_id", "")).strip()
        if saved_cartesia_voice:
            self.cartesia_voice.addItem(saved_cartesia_voice, saved_cartesia_voice)
            self.cartesia_voice.setCurrentText(saved_cartesia_voice)
        self.cartesia_gender = QComboBox()
        self.cartesia_gender.addItem("Todas as vozes", "")
        self.cartesia_gender.addItem("Vozes femininas", "feminine")
        self.cartesia_gender.addItem("Vozes masculinas", "masculine")
        self.cartesia_gender.addItem("Vozes neutras", "gender_neutral")
        self.cartesia_voice_status = QLabel("Catálogo pt-BR carregado sob demanda.")
        self.cartesia_voice_status.setObjectName("Subtitle")
        self.cartesia_load_button = QPushButton("Buscar vozes")
        self.cartesia_load_button.setObjectName("GhostButton")
        self.cartesia_load_button.clicked.connect(self._load_cartesia_voices)
        self.cartesia_preview_button = QPushButton("Ouvir prévia")
        self.cartesia_preview_button.setObjectName("GhostButton")
        self.cartesia_preview_button.clicked.connect(self._preview_cartesia_voice)
        self.cartesia_audio_output = QAudioOutput(self)
        self._apply_preview_audio_device()
        self.audio_output_device.currentIndexChanged.connect(
            self._apply_preview_audio_device
        )
        self.cartesia_preview_player = QMediaPlayer(self)
        self.cartesia_preview_player.setAudioOutput(self.cartesia_audio_output)
        self.cartesia_preview_path: Path | None = None
        self.cartesia_worker: FunctionWorker | None = None
        self.cartesia_model = QLineEdit(settings.get("cartesia_model", "sonic-3.6"))

        voice_form.addRow("Provedor", self.provider)
        voice_form.addRow("Estilo", self.voice_style)
        voice_form.addRow("Voz Piper", self.piper_voice)
        voice_form.addRow("Fish Audio API Key", self.fish_key)
        voice_form.addRow("Fish Audio Voice ID", self.fish_voice)
        voice_form.addRow("Fish Audio model", self.fish_model)
        voice_form.addRow("ElevenLabs API Key", self.eleven_key)
        voice_form.addRow("ElevenLabs Voice ID", self.eleven_voice)
        voice_form.addRow("ElevenLabs model", self.eleven_model)
        voice_form.addRow("Cartesia API Key", self.cartesia_key)
        voice_form.addRow("Filtro de gênero", self.cartesia_gender)
        voice_form.addRow("Voz Cartesia pt-BR", self.cartesia_voice)
        cartesia_voice_actions = QHBoxLayout()
        cartesia_voice_actions.addWidget(self.cartesia_load_button)
        cartesia_voice_actions.addWidget(self.cartesia_preview_button)
        cartesia_voice_actions.addStretch(1)
        voice_form.addRow(cartesia_voice_actions)
        voice_form.addRow(self.cartesia_voice_status)
        voice_form.addRow("Cartesia model", self.cartesia_model)
        layout.addWidget(voice_group)

        note = QLabel(
            "Piper é gratuito e funciona offline após baixar o modelo de voz. "
            "Cartesia Sonic é a opção online de menor latência: adicione a API Key e "
            "o Voice ID da voz escolhida (feminina ou masculina) no catálogo da Cartesia. "
            "Fish Audio e ElevenLabs também aceitam IDs de vozes personalizados."
        )
        note.setWordWrap(True)
        note.setObjectName("Subtitle")
        layout.addWidget(note)

        scroll.setWidget(content_widget)
        root_layout.addWidget(scroll, 1)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        self.dialog_buttons = buttons
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        root_layout.addWidget(buttons)

    def _populate_audio_outputs(self, selected_id: str = "") -> None:
        self.audio_output_device.clear()
        self.audio_output_device.addItem("Padrão do sistema", "")
        devices = QMediaDevices.audioOutputs()
        for device in devices:
            device_id = bytes(device.id()).hex()
            label = device.description()
            if device.isDefault():
                label += " · padrão atual"
            self.audio_output_device.addItem(label, device_id)

        index = self.audio_output_device.findData(selected_id)
        if selected_id and index < 0:
            self.audio_output_device.addItem(
                "Dispositivo salvo (não conectado)", selected_id
            )
            index = self.audio_output_device.count() - 1
        self.audio_output_device.setCurrentIndex(max(0, index))

    def _selected_audio_device(self):
        selected_id = str(self.audio_output_device.currentData() or "")
        devices = QMediaDevices.audioOutputs()
        if selected_id:
            for device in devices:
                if bytes(device.id()).hex() == selected_id:
                    return device
        return QMediaDevices.defaultAudioOutput()

    def _apply_preview_audio_device(self, *_args) -> None:
        self.cartesia_audio_output.setDevice(self._selected_audio_device())

    def _load_cartesia_voices(self) -> None:
        api_key = self.cartesia_key.text().strip()
        if not api_key:
            QMessageBox.warning(
                self, "Cartesia", "Informe a Cartesia API Key antes de buscar as vozes."
            )
            return
        if self.cartesia_worker and self.cartesia_worker.isRunning():
            return

        gender = self.cartesia_gender.currentData() or None
        self.cartesia_load_button.setEnabled(False)
        self.cartesia_preview_button.setEnabled(False)
        self.dialog_buttons.setEnabled(False)
        self.cartesia_voice_status.setText("Buscando vozes pt-BR...")
        worker = FunctionWorker(
            lambda: CartesiaProvider.list_voices(api_key, "pt-BR", gender), self
        )
        self.cartesia_worker = worker
        worker.succeeded.connect(self._populate_cartesia_voices)
        worker.failed.connect(self._cartesia_request_failed)
        worker.finished.connect(
            lambda current=worker: self._cartesia_worker_finished(current)
        )
        worker.start()

    def _populate_cartesia_voices(self, voices: list[dict]) -> None:
        saved_voice_id = str(self.store.load().get("cartesia_voice_id", "")).strip()
        typed_voice_id = self.cartesia_voice.currentText().strip()
        self.cartesia_voice.clear()
        selected_index = -1

        for voice in voices:
            voice_id = str(voice.get("id", "")).strip()
            if not voice_id:
                continue
            name = str(voice.get("name") or voice_id)
            gender = str(voice.get("gender") or "").lower()
            gender_label = (
                "Feminina" if gender in {"feminine", "female"}
                else "Masculina" if gender in {"masculine", "male"}
                else "Neutra"
            )
            accents = voice.get("accents") or []
            locale = next(
                (str(item.get("locale")) for item in accents
                 if isinstance(item, dict) and item.get("locale") == "pt-BR"),
                "pt-BR",
            )
            label = f"{name} · {gender_label} · {locale}"
            self.cartesia_voice.addItem(label, voice)
            if voice_id in {saved_voice_id, typed_voice_id}:
                selected_index = self.cartesia_voice.count() - 1

        if selected_index >= 0:
            self.cartesia_voice.setCurrentIndex(selected_index)
        elif typed_voice_id:
            self.cartesia_voice.addItem(typed_voice_id, typed_voice_id)
            self.cartesia_voice.setCurrentIndex(self.cartesia_voice.count() - 1)

        self.cartesia_voice_status.setText(
            f"{self.cartesia_voice.count()} voz(es) encontrada(s). "
            "Selecione uma e use Ouvir prévia."
        )

    def _preview_cartesia_voice(self) -> None:
        if self.cartesia_worker and self.cartesia_worker.isRunning():
            return
        voice = self.cartesia_voice.currentData()
        preview_url = voice.get("preview_file_url") if isinstance(voice, dict) else None
        if not preview_url:
            QMessageBox.information(
                self, "Prévia de voz",
                "Essa voz não tem uma prévia disponível. Busque novamente o catálogo ou escolha outra voz."
            )
            return
        api_key = self.cartesia_key.text().strip()
        if not api_key:
            QMessageBox.warning(self, "Cartesia", "Informe a Cartesia API Key.")
            return

        self.cartesia_preview_button.setEnabled(False)
        self.cartesia_load_button.setEnabled(False)
        self.dialog_buttons.setEnabled(False)
        self.cartesia_voice_status.setText("Baixando prévia...")
        worker = FunctionWorker(
            lambda: CartesiaProvider.download_preview(api_key, str(preview_url)), self
        )
        self.cartesia_worker = worker
        worker.succeeded.connect(self._play_cartesia_preview)
        worker.failed.connect(self._cartesia_request_failed)
        worker.finished.connect(
            lambda current=worker: self._cartesia_worker_finished(current)
        )
        worker.start()

    def _play_cartesia_preview(self, path: Path) -> None:
        self.cartesia_preview_path = Path(path)
        self.cartesia_preview_player.setSource(
            QUrl.fromLocalFile(str(self.cartesia_preview_path))
        )
        self.cartesia_preview_player.play()
        self.cartesia_voice_status.setText("Reproduzindo prévia da voz selecionada.")

    def _cartesia_request_failed(self, error: str) -> None:
        self.cartesia_voice_status.setText(f"Não foi possível concluir: {error}")
        QMessageBox.warning(self, "Cartesia", error)

    def _cartesia_worker_finished(self, worker: FunctionWorker) -> None:
        if self.cartesia_worker is worker:
            self.cartesia_worker = None
        worker.deleteLater()
        self.cartesia_load_button.setEnabled(True)
        self.cartesia_preview_button.setEnabled(True)
        self.dialog_buttons.setEnabled(True)

    def _current_cartesia_voice_id(self) -> str:
        value = self.cartesia_voice.currentData()
        if isinstance(value, dict):
            return str(value.get("id") or "").strip()
        return self.cartesia_voice.currentText().strip()

    def _finish_pending_cartesia_work(self) -> None:
        worker = self.cartesia_worker
        if worker and worker.isRunning():
            worker.wait()
        self.cartesia_preview_player.stop()

    def reject(self) -> None:
        self._finish_pending_cartesia_work()
        super().reject()

    def closeEvent(self, event) -> None:
        self._finish_pending_cartesia_work()
        super().closeEvent(event)

    def _update_context_count(self) -> None:
        if hasattr(self, "context_count"):
            count = len(self.custom_context.toPlainText())
            self.context_count.setText(f"{count:,} / 8.000 caracteres".replace(",", "."))

    def _choose_model(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Escolher personagem 3D",
            str(Path.home()),
            "Modelos 3D (*.vrm *.glb *.gltf *.fbx *.obj *.stl);;"
            "Todos os arquivos (*.*)",
        )
        if not file_path:
            return
        try:
            imported_path = import_model(file_path)
        except (ModelImportError, OSError) as exc:
            QMessageBox.warning(self, "Não foi possível importar", str(exc))
            return
        self.model_path.setText(str(imported_path))

    def _reset_model(self) -> None:
        self.model_path.clear()

    def _save(self) -> None:
        settings = self.store.load()
        settings.update({
            "display_mode": self.display_mode.currentData(),
            "window_resolution": self.window_resolution.currentData(),
            "audio_output_device": str(self.audio_output_device.currentData() or ""),
            "performance_profile": self.performance_profile.currentData(),
            "ui_animations": self.ui_animations.isChecked(),
            "autonomy_enabled": self.autonomy_enabled.isChecked(),
            "autonomy_interval_seconds": int(self.autonomy_interval.currentData() or 45),
            "behavior_intensity": float(self.behavior_intensity.currentData() or 0.8),
            "model": self.model.text().strip() or "openai/gpt-oss-120b",
            "language": self.language.currentData(),
            "custom_context": self.custom_context.toPlainText().strip()[:8000],
            "character_model_path": self.model_path.text().strip(),
            "tts_provider": self.provider.currentData(),
            "voice_style": self.voice_style.currentData(),
            "piper_voice_id": self.piper_voice.currentData(),
            "fish_voice_id": self.fish_voice.text().strip(),
            "fish_model": self.fish_model.text().strip() or "s2.1-pro",
            "elevenlabs_voice_id": self.eleven_voice.text().strip(),
            "elevenlabs_model": self.eleven_model.text().strip() or "eleven_multilingual_v2",
            "cartesia_voice_id": self._current_cartesia_voice_id(),
            "cartesia_model": self.cartesia_model.text().strip() or "sonic-3.6",
        })
        self.store.save(settings)
        self.store.save_secrets({
            "GROQ_API_KEY": self.groq_key.text(),
            "FISH_AUDIO_API_KEY": self.fish_key.text(),
            "ELEVENLABS_API_KEY": self.eleven_key.text(),
            "CARTESIA_API_KEY": self.cartesia_key.text(),
        })
        self.accept()
