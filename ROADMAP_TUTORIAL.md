# Tutorial de Construção Passo a Passo

Use este roteiro para guia de desenvolvimento. Marque com [x] conforme avançar.

- [x] **Passo 1: Setup do Ambiente e Estrutura do Projeto**
  - Criar ambiente virtual (`python -m venv .venv`).
  - Instalar `pytest`.
  - Criar estrutura de pastas: `src/` e `tests/`.

- [x] **Passo 2: Criação dos Modelos de Dados Basicos**
  - Escrever testes em `tests/test_models.py` para as dataclasses `Item`, `Clue` e `Room`.
  - Criar `src/models.py` implementando as dataclasses até os testes passarem.

- [x] **Passo 3: Construção da Classe GameState**
  - Escrever testes em `tests/test_state.py` para `advance_time(minutes)`, `take_damage(amount)`, `drain_sanity(amount)`.
  - Criar `src/state.py` implementando `GameState` até os testes passarem.

- [x] **Passo 4: Criação do Mapa da Ópera Garnier**
  - Criar `src/world.py` construindo um pequeno grafo de 3 salas conectadas para testes (Foyer, Camarim, Palco).

- [x] **Passo 5: O Engine de Comandos (Command Parser Básico)**
  - Criar `src/engine.py` para interpretar strings simples de texto sem IA (`ir norte`, `status`).

- [x] **Passo 6: Loop do Terminal (CLI)**
  - Criar `main.py` integrando todas as partes em um loop interativo enquanto `time_left_minutes > 0`.

---

## Fase 2 — IA e Sistema de Pistas
Ver `SPECS_FASE2.md` para os detalhes técnicos e o princípio de arquitetura
(a IA nunca decide o estado do jogo — só traduz entrada e enriquece saída).

- [x] **Passo 7: Setup da Integração com Claude API**
  - Adicionar dependência `anthropic` a `requirements-dev.txt`.
  - Configurar leitura da API key via variável de ambiente `ANTHROPIC_API_KEY`.
  - Criar `src/ai_client.py` com um wrapper fino em torno do SDK, isolando as chamadas de API do resto do código.
  - Testar o wrapper com um client mockado (sem chamada de rede real).

- [x] **Passo 8: Sistema de Pistas e Dedução**

- [x] **Passo 8.1: Enredo Básico e Conteúdo Real do Mapa**
  - Popular `build_garnier_map()` com itens e `Clue`s reais (Foyer, Palco, Camarim da Soprano).
  - Definir `ACCUSATION_THRESHOLD` compatível com a soma de relevância das pistas.
  - Teste de integridade: itens de pistas presentes em `room.items`; soma de relevância ≥ limiar.
  - Adicionar `clues: list[Clue]` a `Room` e `discovered_clue_ids: set[str]` a `GameState`.
  - Implementar o comando `pegar [item]` no engine (move item para o inventário, marca pista como descoberta).
  - Implementar o comando `acusar [suspeito]` com avaliação determinística (baseada em `relevance_level` das pistas descobertas).
  - Testar cada cenário: pegar item, descobrir pista, acusação correta/incorreta.

- [x] **Passo 9: Parser em Linguagem Natural**
  - Criar `src/nlu.py` com `interpret(raw_text, context) -> str`, traduzindo texto livre para um comando estruturado que `engine.process_command` já entende.
  - Implementar fallback: entrada não mapeável retorna inalterada (cai no "Comando não reconhecido" da Fase 1).
  - Testar com client mockado, cobrindo tradução bem-sucedida e fallback.

- [x] **Passo 10: Narrativa Dinâmica**
  - Criar `src/narrator.py` com `narrate(result, state) -> str`, usando o texto do `CommandResult` como âncora factual.
  - Implementar flag para desativar o narrador (modo texto puro da Fase 1).
  - Testar com narrador desligado (regressão idêntica à Fase 1) e com client mockado (ligado).

- [x] **Passo 11: Integração Final no `main.py`**
  - Unificar o pipeline: NLU → engine determinístico → narrador.
  - Garantir que o jogo continue jogável sem `ANTHROPIC_API_KEY` configurada (modo Fase 1 puro).

---

## Fase 2B — Melhorias de Jogabilidade e Performance
Ver `SPECS_FASE2B.md` para os detalhes. Foco: clareza da narrativa gerada
por IA, visibilidade do estado do jogo e latência — feedback do primeiro
playtest completo, antes de expandir o mundo (Fase 3).

- [x] **Passo 12: Texto de Abertura**
  - Adicionar um texto de abertura fixo (sem IA) no início de `run_game`, cobrindo contexto do jogador, gancho da investigação, prazo e comandos disponíveis.

- [x] **Passo 13: Barra de Status Fixa no Prompt**
  - Incluir tempo restante, sanidade, energia e sala atual no prompt de entrada (`input_fn`), recalculado a cada iteração do loop.

- [ ] **Passo 14: Primeira Visita vs. Retorno**
  - Usar `GameState.visited_rooms` para diferenciar a mensagem de `ir`: descrição completa na primeira visita, mensagem curta ("Você retorna a X.") em revisitas.
  - `examinar` sem alvo continua sempre mostrando a descrição completa.

- [ ] **Passo 15: Objetividade e Desambiguação do Narrador**
  - Ajustar o prompt de sistema de `narrate` para respostas mais curtas/diretas e incluir "fatos confirmados" explícitos (posse de itens, status de eventos passados) para eliminar ambiguidades observadas no playtest.

- [ ] **Passo 16: Cache de Narrações e Redução de Latência**
  - Cache em memória por `(verbo, alvo, room_id)`, invalidado só por mudança de estado real (sem expiração por tempo/sanidade nesta rodada).
  - Pular a IA em comandos utilitários (`status`, `inventario`).
  - Considerar modelo mais rápido (`claude-haiku-4-5`) para `narrate`.