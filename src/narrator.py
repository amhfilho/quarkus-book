from typing import Callable

from src.ai_client import ask_claude
from src.engine import CommandResult
from src.state import GameState


def narrate(
    result: CommandResult,
    state: GameState,
    enabled: bool = True,
    ask_fn: Callable[[str, str], str] = ask_claude,
) -> str:
    if not enabled:
        return result.message

    system_prompt = _build_system_prompt()
    user_message = _build_user_message(result, state)
    narrated = ask_fn(system_prompt, user_message).strip()

    return narrated or result.message


def _build_system_prompt() -> str:
    return (
        'Você é o narrador de "O Eclipse de Prata", um jogo de investigação sobrenatural '
        "ambientado na Ópera Garnier em 1899, com tom gótico e levemente lovecraftiano.\n"
        "Reescreva o texto factual abaixo em prosa mais evocativa e atmosférica, em português.\n"
        "Regras estritas:\n"
        "- Não invente saídas, itens, personagens ou eventos que não estejam no texto original.\n"
        "- Não altere nenhum fato (o que aconteceu, para onde o jogador foi, o que encontrou).\n"
        "- Mantenha a resposta com no máximo 2-3 frases.\n"
        "- Responda apenas com o texto narrado, sem comentários ou explicações."
    )


def _build_user_message(result: CommandResult, state: GameState) -> str:
    return f"Texto factual: {result.message}\nSanidade atual do detetive: {state.sanity}/100."
