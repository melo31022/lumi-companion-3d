from lumi.interaction.minigames import MiniGameManager


def test_start_unknown_game_does_not_activate_session():
    games = MiniGameManager()
    assert "disponíveis" in games.start("unknown")
    assert not games.active


def test_quiz_finishes_after_all_questions():
    games = MiniGameManager()
    games.start("quiz")
    for answer in ("marte", "63", "pacifico", "javascript"):
        result = games.handle_input(answer)
    assert "Quiz concluído" in result
    assert not games.active


def test_guess_game_validates_input():
    games = MiniGameManager()
    games.start("guess")
    assert "inteiro" in games.handle_input("abc")
    assert "entre 1 e 10" in games.handle_input("100")
    assert games.active
