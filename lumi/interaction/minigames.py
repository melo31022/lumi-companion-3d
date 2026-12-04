from __future__ import annotations

import random
from typing import Any


class MiniGameManager:
    """Small offline mini-games; no network calls or additional packages."""

    _QUIZ = [
        ("Qual planeta é conhecido como planeta vermelho?", "marte"),
        ("Quanto é 9 × 7?", "63"),
        ("Qual é o maior oceano da Terra?", "pacifico"),
        ("Qual linguagem é frequentemente usada com Three.js?", "javascript"),
    ]
    _MOVES = ("pedra", "papel", "tesoura")

    def __init__(self) -> None:
        self._session: dict[str, Any] | None = None

    @property
    def active(self) -> bool:
        return self._session is not None

    def start(self, game: str) -> str:
        name = str(game or "").strip().lower()
        if name in {"rps", "pedra", "pedra-papel-tesoura"}:
            self._session = {"game": "rps", "wins": 0, "rounds": 0}
            return "Vamos jogar pedra, papel e tesoura! Responda com pedra, papel ou tesoura. Use /game stop para sair."
        if name in {"quiz", "perguntas"}:
            self._session = {"game": "quiz", "index": 0, "score": 0}
            return self._quiz_question()
        if name in {"guess", "adivinhacao", "número"}:
            self._session = {"game": "guess", "target": random.randint(1, 10), "attempts": 0}
            return "Pensei em um número de 1 a 10. Tente adivinhar!"
        return "Jogos disponíveis: /game rps, /game quiz e /game guess."

    def stop(self) -> str:
        self._session = None
        return "Atividade encerrada. Voltamos à conversa normal."

    def _quiz_question(self) -> str:
        assert self._session is not None
        question, _answer = self._QUIZ[self._session["index"] % len(self._QUIZ)]
        return f"Quiz — pergunta {self._session['index'] + 1}: {question}"

    def handle_input(self, text: str) -> str:
        if not self._session:
            return "Nenhum jogo está ativo. Digite /games para ver as opções."
        value = str(text or "").strip().lower()
        game = self._session["game"]
        if game == "rps":
            value = {"p": "pedra", "pa": "papel", "t": "tesoura"}.get(value, value)
            if value not in self._MOVES:
                return "Escolha pedra, papel ou tesoura."
            machine = random.choice(self._MOVES)
            self._session["rounds"] += 1
            if value == machine:
                result = "Empate."
            elif (value, machine) in {("pedra", "tesoura"), ("papel", "pedra"), ("tesoura", "papel")}:
                self._session["wins"] += 1
                result = "Você venceu esta rodada!"
            else:
                result = "Ganhei esta rodada."
            return f"Você: {value}. Lumi: {machine}. {result} Placar: {self._session['wins']} vitória(s) sua(s) em {self._session['rounds']} rodada(s). Jogue novamente ou use /game stop."
        if game == "quiz":
            index = self._session["index"] % len(self._QUIZ)
            _question, answer = self._QUIZ[index]
            normalized = value.replace("ã", "a").replace("á", "a").replace("í", "i")
            correct = normalized == answer
            self._session["score"] += int(correct)
            self._session["index"] += 1
            result = "Correto!" if correct else f"A resposta era {answer}."
            if self._session["index"] >= len(self._QUIZ):
                score = self._session["score"]
                self._session = None
                return f"{result} Quiz concluído: {score}/{len(self._QUIZ)} acertos. Digite /games para outra atividade."
            return f"{result}\n{self._quiz_question()}"
        if game == "guess":
            try:
                guess = int(value)
            except ValueError:
                return "Digite um número inteiro de 1 a 10."
            if not 1 <= guess <= 10:
                return "O número precisa estar entre 1 e 10."
            self._session["attempts"] += 1
            target = self._session["target"]
            if guess == target:
                attempts = self._session["attempts"]
                self._session = None
                return f"Acertou! Você encontrou o número em {attempts} tentativa(s)."
            return "É maior." if guess < target else "É menor."
        return "Não reconheci o jogo ativo."
