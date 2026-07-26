from src.engine import CommandResult
from src.narrator import narrate
from src.state import GameState


def test_narrate_returns_original_message_when_disabled():
    result = CommandResult(message="Você pegou: Vela.")
    state = GameState(current_room_id="foyer")

    def fake_ask(system_prompt: str, user_message: str) -> str:
        raise AssertionError("ask_fn não deveria ser chamado quando o narrador está desligado")

    narrated = narrate(result, state, enabled=False, ask_fn=fake_ask)

    assert narrated == "Você pegou: Vela."


def test_narrate_returns_ai_generated_text_when_enabled():
    result = CommandResult(message="Você pegou: Vela.")
    state = GameState(current_room_id="foyer")

    def fake_ask(system_prompt: str, user_message: str) -> str:
        return "Seus dedos tremem ao envolver a vela fria, como se ela ainda guardasse um sopro de vida."

    narrated = narrate(result, state, enabled=True, ask_fn=fake_ask)

    assert narrated == (
        "Seus dedos tremem ao envolver a vela fria, como se ela ainda guardasse um sopro de vida."
    )


def test_narrate_falls_back_to_original_message_when_ai_returns_empty():
    result = CommandResult(message="Você pegou: Vela.")
    state = GameState(current_room_id="foyer")

    def fake_ask(system_prompt: str, user_message: str) -> str:
        return "   "

    narrated = narrate(result, state, ask_fn=fake_ask)

    assert narrated == "Você pegou: Vela."


def test_narrate_passes_factual_message_and_sanity_to_ai():
    result = CommandResult(message="Você vai para o Palco.")
    state = GameState(current_room_id="palco", sanity=42)
    captured = {}

    def fake_ask(system_prompt: str, user_message: str) -> str:
        captured["system_prompt"] = system_prompt
        captured["user_message"] = user_message
        return "narrado"

    narrate(result, state, ask_fn=fake_ask)

    assert "Você vai para o Palco." in captured["user_message"]
    assert "42" in captured["user_message"]
