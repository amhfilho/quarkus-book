from src.nlu import NluContext, interpret


def make_context() -> NluContext:
    return NluContext(exits=["norte"], item_names=["vela"])


def test_interpret_returns_ai_mapped_command_when_valid():
    def fake_ask(system_prompt: str, user_message: str) -> str:
        return "ir norte"

    result = interpret("eu quero ir para o norte", make_context(), ask_fn=fake_ask)

    assert result == "ir norte"


def test_interpret_strips_whitespace_from_ai_response():
    def fake_ask(system_prompt: str, user_message: str) -> str:
        return "  examinar vela  \n"

    result = interpret("dá uma olhada na vela", make_context(), ask_fn=fake_ask)

    assert result == "examinar vela"


def test_interpret_falls_back_to_original_text_when_ai_returns_unknown_verb():
    def fake_ask(system_prompt: str, user_message: str) -> str:
        return "dançar a valsa"

    result = interpret("vamos dançar", make_context(), ask_fn=fake_ask)

    assert result == "vamos dançar"


def test_interpret_falls_back_when_ai_returns_empty_string():
    def fake_ask(system_prompt: str, user_message: str) -> str:
        return ""

    result = interpret("???", make_context(), ask_fn=fake_ask)

    assert result == "???"


def test_interpret_accepts_command_with_valid_verb_even_if_argument_is_unverified():
    def fake_ask(system_prompt: str, user_message: str) -> str:
        return "ir sul"  # não é uma saída real desta sala, mas é estruturalmente válido

    result = interpret("vou para o sul", make_context(), ask_fn=fake_ask)

    assert result == "ir sul"


def test_interpret_accepts_ajuda_as_a_valid_verb():
    def fake_ask(system_prompt: str, user_message: str) -> str:
        return "ajuda"

    result = interpret("como eu jogo isso?", make_context(), ask_fn=fake_ask)

    assert result == "ajuda"


def test_interpret_system_prompt_includes_context_information():
    captured = {}

    def fake_ask(system_prompt: str, user_message: str) -> str:
        captured["system_prompt"] = system_prompt
        captured["user_message"] = user_message
        return "ir norte"

    interpret("ir para o norte", make_context(), ask_fn=fake_ask)

    assert "norte" in captured["system_prompt"]
    assert "vela" in captured["system_prompt"]
    assert captured["user_message"] == "ir para o norte"
