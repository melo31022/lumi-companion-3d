from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QVBoxLayout,
)

from lumi.config import SettingsStore


class SettingsDialog(QDialog):
    def __init__(self, store: SettingsStore, parent=None) -> None:
        super().__init__(parent)
        self.store = store
        self.setWindowTitle("Configurações · Lumi")
        self.setMinimumWidth(560)
        self.setModal(True)

        settings = store.load()
        secrets = store.load_secrets()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 22, 22, 22)
        layout.setSpacing(16)

        heading = QLabel("Configurações")
        heading.setObjectName("Title")
        intro = QLabel("Personalize a conversa, a personagem e a voz.")
        intro.setObjectName("Subtitle")
        layout.addWidget(heading)
        layout.addWidget(intro)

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
        self.language.setCurrentIndex(max(0, self.language.findData(settings.get("language", "auto"))))
        ai_form.addRow("Groq API Key", self.groq_key)
        ai_form.addRow("Modelo Groq", self.model)
        ai_form.addRow("Idioma", self.language)
        layout.addWidget(ai_group)

        voice_group = QGroupBox("Voz da personagem")
        voice_form = QFormLayout(voice_group)
        self.provider = QComboBox()
        self.provider.addItem("Piper · local e gratuito", "piper")
        self.provider.addItem("Fish Audio · API", "fish_audio")
        self.provider.addItem("ElevenLabs · API", "elevenlabs")
        self.provider.setCurrentIndex(max(0, self.provider.findData(settings.get("tts_provider", "piper"))))

        self.voice_style = QComboBox()
        self.voice_style.addItem("Natural", "natural")
        self.voice_style.addItem("Energética e expressiva", "energetic")
        self.voice_style.addItem("Suave e tranquila", "soft")
        self.voice_style.setCurrentIndex(max(0, self.voice_style.findData(settings.get("voice_style", "natural"))))

        self.piper_voice = QComboBox()
        self.piper_voice.addItem("Faber · português brasileiro", "pt_BR-faber-medium")
        self.piper_voice.addItem("Cadu · português brasileiro", "pt_BR-cadu-medium")
        self.piper_voice.addItem("Jeff · português brasileiro", "pt_BR-jeff-medium")
        self.piper_voice.setCurrentIndex(max(0, self.piper_voice.findData(settings.get("piper_voice_id", "pt_BR-faber-medium"))))

        self.fish_key = QLineEdit(secrets.get("FISH_AUDIO_API_KEY", ""))
        self.fish_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.fish_voice = QLineEdit(settings.get("fish_voice_id", ""))
        self.fish_model = QLineEdit(settings.get("fish_model", "s2.1-pro"))

        self.eleven_key = QLineEdit(secrets.get("ELEVENLABS_API_KEY", ""))
        self.eleven_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.eleven_voice = QLineEdit(settings.get("elevenlabs_voice_id", ""))
        self.eleven_model = QLineEdit(settings.get("elevenlabs_model", "eleven_multilingual_v2"))

        voice_form.addRow("Provedor", self.provider)
        voice_form.addRow("Estilo", self.voice_style)
        voice_form.addRow("Voz Piper", self.piper_voice)
        voice_form.addRow("Fish Audio API Key", self.fish_key)
        voice_form.addRow("Fish Audio Voice ID", self.fish_voice)
        voice_form.addRow("Fish Audio model", self.fish_model)
        voice_form.addRow("ElevenLabs API Key", self.eleven_key)
        voice_form.addRow("ElevenLabs Voice ID", self.eleven_voice)
        voice_form.addRow("ElevenLabs model", self.eleven_model)
        layout.addWidget(voice_group)

        note = QLabel(
            "Piper é gratuito, funciona offline e não usa chave nem limite de requisições. "
            "Na primeira fala, a Lumi baixa a voz pt-BR escolhida (cerca de 63 MB). "
            "Depois, o modelo fica salvo no computador."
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
            "piper_voice_id": self.piper_voice.currentData(),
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
