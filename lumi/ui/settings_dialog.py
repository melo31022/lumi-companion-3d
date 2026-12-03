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
        self.setMinimumWidth(460)

        settings = store.load()
        secrets = store.load_secrets()
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.groq_key = QLineEdit(secrets.get("GROQ_API_KEY", ""))
        self.groq_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.model = QLineEdit(settings.get("model", "openai/gpt-oss-120b"))
        self.language = QComboBox()
        self.language.addItem("Automático (acompanhar usuário)", "auto")
        self.language.addItem("Português brasileiro", "pt-BR")
        self.language.addItem("English", "en")
        self.language.addItem("Español", "es")
        selected = self.language.findData(settings.get("language", "auto"))
        self.language.setCurrentIndex(max(0, selected))

        form.addRow("Groq API Key", self.groq_key)
        form.addRow("Modelo Groq", self.model)
        form.addRow("Idioma", self.language)
        layout.addLayout(form)
        note = QLabel("A chave é guardada na pasta local de dados da Lumi e não é enviada ao GitHub.")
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
        settings["model"] = self.model.text().strip() or "openai/gpt-oss-120b"
        settings["language"] = self.language.currentData()
        self.store.save(settings)
        self.store.save_secrets({"GROQ_API_KEY": self.groq_key.text()})
        self.accept()
