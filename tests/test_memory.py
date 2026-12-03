from lumi.memory.store import MemoryStore


def test_messages_are_returned_in_chronological_order(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    store.add_message("user", "Oi")
    store.add_message("assistant", "Olá!")
    assert store.recent_messages() == [
        {"role": "user", "content": "Oi"},
        {"role": "assistant", "content": "Olá!"},
    ]


def test_memories_are_deduplicated_and_can_be_forgotten(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    store.remember("Gosta de jogos 3D")
    store.remember("Gosta de jogos 3D")
    assert store.memories() == ["Gosta de jogos 3D"]
    assert store.forget("Gosta de jogos 3D") is True
    assert store.memories() == []


def test_clear_messages_does_not_delete_memories(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    store.add_message("user", "Mensagem")
    store.remember("Lembrete importante")
    store.clear_messages()
    assert store.recent_messages() == []
    assert store.memories() == ["Lembrete importante"]
