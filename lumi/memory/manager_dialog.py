from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QMessageBox, QPushButton, QVBoxLayout,
)

from lumi.memory.store import MemoryStore


class MemoryManagerDialog(QDialog):
    """Review and delete explicitly saved memory notes."""

    def __init__(self, store: MemoryStore, parent=None) -> None:
        super().__init__(parent)
        self.store = store
        self.setWindowTitle("Memórias salvas · Lumi")
        self.resize(560, 460)
        layout = QVBoxLayout(self)
        intro = QLabel("Marque as lembranças que deseja apagar. O histórico de conversas é mantido separado.")
        intro.setWordWrap(True)
        layout.addWidget(intro)
        self.items = QListWidget(self)
        self.items.setSelectionMode(QListWidget.SelectionMode.NoSelection)
        layout.addWidget(self.items, 1)
        actions = QHBoxLayout()
        select_all = QPushButton("Marcar todas")
        select_all.clicked.connect(self._select_all)
        delete_selected = QPushButton("Apagar selecionadas")
        delete_selected.clicked.connect(self._delete_selected)
        delete_all = QPushButton("Apagar todas")
        delete_all.clicked.connect(self._delete_all)
        actions.addWidget(select_all)
        actions.addWidget(delete_selected)
        actions.addWidget(delete_all)
        layout.addLayout(actions)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self._reload()

    def _reload(self) -> None:
        self.items.clear()
        memories = self.store.memories(limit=10000)
        for content in memories:
            item = QListWidgetItem(content)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            self.items.addItem(item)
        if not memories:
            self.items.addItem("Nenhuma memória salva.")

    def _select_all(self) -> None:
        for index in range(self.items.count()):
            item = self.items.item(index)
            if item.flags() & Qt.ItemFlag.ItemIsUserCheckable:
                item.setCheckState(Qt.CheckState.Checked)

    def _delete_selected(self) -> None:
        selected = [
            self.items.item(index).text()
            for index in range(self.items.count())
            if self.items.item(index).checkState() == Qt.CheckState.Checked
        ]
        if not selected:
            QMessageBox.information(self, "Memórias", "Marque pelo menos uma memória.")
            return
        answer = QMessageBox.question(
            self, "Apagar memórias", f"Apagar {len(selected)} memória(s) selecionada(s)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.store.forget_many(selected)
            self._reload()

    def _delete_all(self) -> None:
        answer = QMessageBox.question(
            self, "Apagar todas as memórias",
            "Esta ação apaga todas as lembranças salvas. O histórico de mensagens não será apagado.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.store.clear_memories()
            self._reload()
