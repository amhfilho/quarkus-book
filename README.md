# O Eclipse de Prata

Text Adventure RPG em Python, ambientado na Ópera Garnier. A Fase 1 constrói um
motor de estado determinístico (sem dependências de LLM); fases futuras
adicionam IA para narrativa e interpretação de comandos.

## Requisitos
- Python 3.11+ (ambiente de desenvolvimento atual: 3.14.0)

## Setup do ambiente
```bash
python3 -m venv .venv
source .venv/bin/activate       # macOS/Linux
pip install -r requirements-dev.txt
```

## Rodando os testes
```bash
pytest
```

## Configuração da IA (Fase 2)
A partir do Passo 7, o projeto usa a API da Anthropic (Claude). Configure sua chave como variável de ambiente antes de rodar qualquer funcionalidade que dependa dela:
```bash
export ANTHROPIC_API_KEY="sua-chave-aqui"
```
Os testes automatizados **não** fazem chamadas de rede reais — usam um client mockado (`unittest.mock`), então `pytest` funciona normalmente mesmo sem a chave configurada.

## Jogando
```bash
.venv/bin/python main.py
```
Comandos disponíveis: `ir [direção]`, `examinar [alvo]`, `inventario`, `status`, `sair`.

## Testando o ambiente (sanity check)
Um "hello world" mínimo valida que o venv e o pytest estão funcionando:
```bash
.venv/bin/python -c "from src.hello import hello; print(hello())"
pytest tests/test_hello.py -v
```

## Estrutura do projeto
- `src/` — código-fonte do motor do jogo
- `tests/` — testes automatizados (pytest)
- `ROADMAP_TUTORIAL.md` — roteiro de desenvolvimento passo a passo
- `SPECS_FASE1.md` — especificação técnica da Fase 1 (Core Engine)
- `CLAUDE.md` — regras de trabalho para o assistente de IA neste repositório

## Status do desenvolvimento
Veja o checklist em `ROADMAP_TUTORIAL.md` para o progresso atual.

## Build e distribuição
> Seção em construção — será expandida conforme o projeto evolui (empacotamento,
> ponto de entrada executável, etc.).
