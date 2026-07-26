from types import SimpleNamespace
from unittest.mock import MagicMock

from src.ai_client import ask_claude


def make_fake_client(response_text: str) -> MagicMock:
    fake_response = SimpleNamespace(content=[SimpleNamespace(type="text", text=response_text)])
    client = MagicMock()
    client.messages.create.return_value = fake_response
    return client


def test_ask_claude_returns_text_from_response():
    client = make_fake_client("Olá, detetive.")

    result = ask_claude("Você é um narrador.", "ir norte", client=client)

    assert result == "Olá, detetive."


def test_ask_claude_passes_system_and_user_message_to_client():
    client = make_fake_client("ok")

    ask_claude("Você é um narrador.", "ir norte", client=client, model="claude-opus-5")

    client.messages.create.assert_called_once_with(
        model="claude-opus-5",
        max_tokens=1024,
        system="Você é um narrador.",
        messages=[{"role": "user", "content": "ir norte"}],
    )


def test_ask_claude_ignores_non_text_content_blocks():
    fake_response = SimpleNamespace(
        content=[
            SimpleNamespace(type="thinking", thinking=""),
            SimpleNamespace(type="text", text="resposta final"),
        ]
    )
    client = MagicMock()
    client.messages.create.return_value = fake_response

    result = ask_claude("sistema", "mensagem", client=client)

    assert result == "resposta final"
