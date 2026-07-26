from src.hello import hello


def test_hello_returns_greeting():
    assert hello() == "Olá, Eclipse de Prata! O ambiente está funcionando."
