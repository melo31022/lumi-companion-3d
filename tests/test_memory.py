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


def test_forget_many_removes_only_selected_memories(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    store.remember("Gosta de jogos")
    store.remember("Prefere respostas curtas")
    store.remember("Estuda programação")
    assert store.forget_many(["Gosta de jogos", "Estuda programação"]) == 2
    assert store.memories() == ["Prefere respostas curtas"]


def test_clear_memories_keeps_conversation_history(tmp_path):
    store = MemoryStore(tmp_path / "memory.sqlite3")
    store.add_message("user", "Oi")
    store.remember("Lembrança")
    assert store.clear_memories() == 1
    assert store.memories() == []
    assert store.recent_messages() == [{"role": "user", "content": "Oi"}]
