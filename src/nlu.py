from dataclasses import dataclass, field
from typing import Callable

from src.ai_client import ask_claude

VALID_VERBS = ["ir", "examinar", "pegar", "inventario", "status", "ajuda", "acusar", "sair"]


@dataclass
class NluContext:
    exits: list[str]
    item_names: list[str]
    valid_verbs: list[str] = field(default_factory=lambda: list(VALID_VERBS))


def interpret(
    raw_text: str,
    context: NluContext,
    ask_fn: Callable[[str, str], str] = ask_claude,
) -> str:
    system_prompt = _build_system_prompt(context)
    candidate = ask_fn(system_prompt, raw_text).strip()

    if _has_known_verb(candidate, context.valid_verbs):
        return candidate

    return raw_text


def _build_system_prompt(context: NluContext) -> str:
    verbs = ", ".join(context.valid_verbs)
    exits = ", ".join(context.exits) if context.exits else "nenhuma"
    items = ", ".join(context.item_names) if context.item_names else "nenhum"

    return (
        "Você traduz frases livres em português para comandos de um jogo de aventura em texto.\n"
        f"Comandos válidos: {verbs}.\n"
        f"Saídas disponíveis nesta sala: {exits}.\n"
        f"Itens visíveis nesta sala: {items}.\n"
        "Responda SOMENTE com o comando traduzido, no formato '<verbo> <argumento>' "
        "(ou só '<verbo>' quando não houver argumento), sem explicações.\n"
        "Se não conseguir mapear a frase para nenhum comando válido, responda exatamente "
        "com a frase original do jogador, sem nenhuma alteração."
    )


def _has_known_verb(candidate: str, valid_verbs: list[str]) -> bool:
    if not candidate:
        return False
    first_word = candidate.split()[0].lower()
    return first_word in valid_verbs
