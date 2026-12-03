from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QVBoxLayout,
)

from lumi.config import SettingsStore


class SettingsDialog(QDialog):
    def __init__(self, store: SettingsStore, parent=None) -> None:
        super().__init__(parent)
        self.store = store
        self.setWindowTitle("Configurações da Lumi")
        self.setMinimumWidth(520)

        settings = store.load()
        secrets = store.load_secrets()
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.groq_key = QLineEdit(secrets.get("GROQ_API_KEY", ""))
        self.groq_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.model = QLineEdit(settings.get("model", "openai/gpt-oss-120b"))

        self.language = QComboBox()
        for label, value in [
            ("Automático (acompanhar usuário)", "auto"),
            ("Português brasileiro", "pt-BR"),
            ("English", "en"),
            ("Español", "es"),
        ]:
            self.language.addItem(label, value)
        self.language.setCurrentIndex(max(0, self.language.findData(settings.get("language", "auto"))))

        self.provider = QComboBox()
        self.provider.addItem("Fish Audio", "fish_audio")
        self.provider.addItem("ElevenLabs", "elevenlabs")
        self.provider.setCurrentIndex(max(0, self.provider.findData(settings.get("tts_provider", "fish_audio"))))

        self.voice_style = QComboBox()
        self.voice_style.addItem("Energética e expressiva", "energetic")
        self.voice_style.addItem("Natural e equilibrada", "natural")
        self.voice_style.addItem("Suave e tranquila", "soft")
        self.voice_style.setCurrentIndex(max(0, self.voice_style.findData(settings.get("voice_style", "energetic"))))

        self.fish_key = QLineEdit(secrets.get("FISH_AUDIO_API_KEY", ""))
        self.fish_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.fish_voice = QLineEdit(settings.get("fish_voice_id", ""))
        self.fish_model = QLineEdit(settings.get("fish_model", "s2.1-pro"))

        self.eleven_key = QLineEdit(secrets.get("ELEVENLABS_API_KEY", ""))
        self.eleven_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.eleven_voice = QLineEdit(settings.get("elevenlabs_voice_id", ""))
        self.eleven_model = QLineEdit(settings.get("elevenlabs_model", "eleven_multilingual_v2"))

        form.addRow("Groq API Key", self.groq_key)
        form.addRow("Modelo Groq", self.model)
        form.addRow("Idioma das respostas", self.language)
        form.addRow("Provedor de voz", self.provider)
        form.addRow("Estilo de voz", self.voice_style)
        form.addRow("Fish Audio API Key", self.fish_key)
        form.addRow("Fish Audio Voice ID (opcional)", self.fish_voice)
        form.addRow("Fish Audio model", self.fish_model)
        form.addRow("ElevenLabs API Key", self.eleven_key)
        form.addRow("ElevenLabs Voice ID", self.eleven_voice)
        form.addRow("ElevenLabs model", self.eleven_model)
        layout.addLayout(form)

        note = QLabel(
            "As chaves ficam na pasta local de dados da Lumi. "
            "Configure apenas o provedor de voz que pretende usar. O chat por texto "
            "continua funcionando sem uma chave TTS."
        )
        note.setWordWrap(True)
        note.setObjectName("Subtitle")
        layout.addWidget(note)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _save(self) -> None:
        settings = self.store.load()
        settings.update({
            "model": self.model.text().strip() or "openai/gpt-oss-120b",
            "language": self.language.currentData(),
            "tts_provider": self.provider.currentData(),
            "voice_style": self.voice_style.currentData(),
            "fish_voice_id": self.fish_voice.text().strip(),
            "fish_model": self.fish_model.text().strip() or "s2.1-pro",
            "elevenlabs_voice_id": self.eleven_voice.text().strip(),
            "elevenlabs_model": self.eleven_model.text().strip() or "eleven_multilingual_v2",
        })
        self.store.save(settings)
        self.store.save_secrets({
            "GROQ_API_KEY": self.groq_key.text(),
            "FISH_AUDIO_API_KEY": self.fish_key.text(),
            "ELEVENLABS_API_KEY": self.eleven_key.text(),
        })
        self.accept()
