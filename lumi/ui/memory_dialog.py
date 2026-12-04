from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QDialog,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from lumi.memory.store import MemoryStore


class MemoryDialog(QDialog):
    """Lets the user review and selectively delete saved memories."""

    def __init__(self, memory: MemoryStore, parent=None) -> None:
        super().__init__(parent)
        self.memory = memory
        self.setWindowTitle("Memórias salvas · Lumi")
        self.resize(560, 500)
        self.setMinimumSize(380, 320)

        layout = QVBoxLayout(self)
        title = QLabel("Gerenciar memórias")
        title.setObjectName("Title")
        subtitle = QLabel(
            "Marque as lembranças que deseja apagar. A conversa e as configurações "
            "não serão afetadas."
        )
        subtitle.setObjectName("Subtitle")
        subtitle.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.count_label = QLabel()
        self.count_label.setObjectName("Subtitle")
        layout.addWidget(self.count_label)

        self.items = QListWidget()
        self.items.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        layout.addWidget(self.items, 1)

        selection_row = QHBoxLayout()
        self.select_button = QPushButton("Selecionar todas")
        self.select_button.setObjectName("GhostButton")
        self.select_button.clicked.connect(self._toggle_all)
        selection_row.addWidget(self.select_button)
        selection_row.addStretch(1)
        layout.addLayout(selection_row)

        actions = QHBoxLayout()
        self.delete_selected_button = QPushButton("Apagar selecionadas")
        self.delete_selected_button.clicked.connect(self._delete_selected)
        self.delete_all_button = QPushButton("Apagar todas")
        self.delete_all_button.setObjectName("GhostButton")
        self.delete_all_button.clicked.connect(self._delete_all)
        close_button = QPushButton("Fechar")
        close_button.setObjectName("GhostButton")
        close_button.clicked.connect(self.accept)
        actions.addWidget(self.delete_selected_button)
        actions.addWidget(self.delete_all_button)
        actions.addWidget(close_button)
        layout.addLayout(actions)

        self._reload()

    def _reload(self) -> None:
        self.items.clear()
        memories = self.memory.memories(limit=10000)
        for content in memories:
            item = QListWidgetItem(content)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Unchecked)
            item.setData(Qt.ItemDataRole.UserRole, content)
            self.items.addItem(item)

        count = len(memories)
        self.count_label.setText(
            f"{count} lembrança(s) salva(s)."
            if count else "Nenhuma lembrança salva."
        )
        self.delete_selected_button.setEnabled(count > 0)
        self.delete_all_button.setEnabled(count > 0)
        self.select_button.setEnabled(count > 0)
        self.select_button.setText("Desmarcar todas" if count and all(
            self.items.item(i).checkState() == Qt.CheckState.Checked
            for i in range(self.items.count())
        ) else "Selecionar todas")

    def _toggle_all(self) -> None:
        all_checked = all(
            self.items.item(i).checkState() == Qt.CheckState.Checked
            for i in range(self.items.count())
        )
        state = Qt.CheckState.Unchecked if all_checked else Qt.CheckState.Checked
        for index in range(self.items.count()):
            self.items.item(index).setCheckState(state)
        self.select_button.setText(
            "Selecionar todas" if all_checked else "Desmarcar todas"
        )

    def _delete_selected(self) -> None:
        selected = [
            self.items.item(i).data(Qt.ItemDataRole.UserRole)
            for i in range(self.items.count())
            if self.items.item(i).checkState() == Qt.CheckState.Checked
        ]
        if not selected:
            QMessageBox.information(self, "Nenhuma seleção", "Marque ao menos uma lembrança.")
            return
        answer = QMessageBox.question(
            self,
            "Confirmar exclusão",
            f"Apagar {len(selected)} lembrança(s) selecionada(s)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            removed = self.memory.forget_many(selected)
            self._reload()
            QMessageBox.information(
                self, "Memórias apagadas", f"{removed} lembrança(s) apagada(s)."
            )

    def _delete_all(self) -> None:
        answer = QMessageBox.question(
            self,
            "Apagar todas as memórias",
            "Isso apagará permanentemente todas as lembranças salvas. "
            "O histórico de conversa não será apagado. Continuar?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            removed = self.memory.clear_memories()
            self._reload()
            QMessageBox.information(
                self, "Memórias apagadas", f"Todas as memórias foram apagadas ({removed})."
            )
