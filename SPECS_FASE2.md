# Especificações Técnicas - Fase 2: IA e Sistema de Pistas

## 1. Visão Geral
A Fase 1 entregou um motor determinístico completo (modelos, `GameState`, mapa,
parser de comandos, loop de terminal). A Fase 2 adiciona três capacidades por
cima desse núcleo, usando a API da Anthropic (Claude):

1. **Sistema de pistas e dedução** — dá uso real à classe `Clue` (definida em
   `SPECS_FASE1.md` mas não implementada) e cria uma condição de vitória/derrota.
2. **Parser em linguagem natural** — o jogador digita frases livres em português;
   a IA traduz para um comando estruturado que o motor da Fase 1 já entende.
3. **Narrativa dinâmica** — a IA enriquece a apresentação (descrições, reações),
   sem alterar os fatos do jogo.

## 2. Princípio de Arquitetura (NÃO NEGOCIÁVEL)
**A IA nunca decide nem altera o estado do jogo diretamente.** Ela só entra nas
bordas do pipeline:

```
texto livre do jogador
      │
      ▼
[NLU via Claude] ── traduz para comando estruturado ("ir norte", "examinar vela")
      │
      ▼
[engine.process_command] ── Fase 1, determinístico, já testado — decide o que acontece
      │
      ▼
[Narrador via Claude] ── só reescreve/enriquece o texto do CommandResult.message
      │
      ▼
texto exibido ao jogador
```

Motivos: mantém a lógica do jogo 100% testável sem mockar API, evita que a IA
"invente" saídas/itens que não existem, e permite que o jogo continue jogável
mesmo sem chave de API configurada (rodando só a Fase 1).

Regras derivadas:
- Toda chamada à API Anthropic fica isolada em um módulo próprio
  (`src/ai_client.py`), nunca espalhada pelo `engine.py`.
- A chave de API vem de variável de ambiente (`ANTHROPIC_API_KEY`), nunca hardcoded
  ou commitada.
- Todo módulo que chama a API expõe uma função pura o suficiente para ser testada
  com um client mockado — sem chamada de rede real nos testes automatizados.
- Deve existir um modo "sem IA" (flag ou ausência de API key) em que o jogo cai de
  volta no comportamento 100% determinístico da Fase 1.

## 3. Sistema de Pistas e Dedução

### Mudança em `Room` (`src/models.py`)
- Novo campo: `clues: list[Clue] = field(default_factory=list)`.

### Rastreio de progresso
Seguindo o padrão já usado por `visited_rooms` em `GameState` (o mundo/`Room` é
um template imutável; todo progresso do jogador vive no `GameState`), adicionar:
- `GameState.discovered_clue_ids: set[str]`

> Decisão: usar `discovered_clue_ids` como única fonte de verdade sobre progresso
> de pistas, consistente com o padrão já usado por `visited_rooms` (o mundo/`Room`
> permanece um template imutável; todo progresso do jogador vive em `GameState`).
> O campo `Clue.discovered`, definido em `SPECS_FASE1.md`, fica redundante — ao
> implementar o Passo 8, remover esse campo de `Clue` em `src/models.py` (e dos
> testes que o exercitam em `tests/test_models.py`), já que `discovered_clue_ids`
> assume essa responsabilidade.

### Novos comandos
- `pegar [item]`: move um `Item` da sala atual para `GameState.inventory` e, se
  o item corresponder a uma `Clue` da sala, adiciona seu id a
  `discovered_clue_ids`. Consome 10 min.
- `acusar [suspeito]`: encerra o jogo. Nesta fase, a avaliação é determinística
  (regra simples: soma de `relevance_level` das pistas descobertas ≥ um limiar
  definido no mapa) — nenhuma chamada de IA necessária aqui ainda.

## 4. Parser em Linguagem Natural (`src/nlu.py`)
- Função `interpret(raw_text: str, context: NluContext) -> str`, onde
  `NluContext` carrega o necessário para a IA entender a cena: saídas
  disponíveis na sala atual, nomes dos itens visíveis, lista de verbos válidos.
- Retorna uma string no formato que `engine.process_command` já aceita (ex:
  `"ir norte"`), nunca um resultado de jogo em si.
- Se a IA não conseguir mapear a entrada para um comando válido, retorna a
  entrada original sem alteração — o parser determinístico da Fase 1 então
  responde "Comando não reconhecido", preservando o comportamento de fallback.
- O cliente da API usado por `interpret` deve ser injetável (parâmetro com
  default), para permitir mock nos testes — mesmo padrão de `input_fn`/`output_fn`
  já usado em `run_game` na Fase 1.

## 5. Narrativa Dinâmica (`src/narrator.py`)
- Função `narrate(result: CommandResult, state: GameState) -> str` que recebe o
  texto determinístico da Fase 1 como âncora factual e devolve uma versão
  reescrita/enriquecida.
- Ativável/desativável por flag (ex: variável de ambiente ou parâmetro), para
  poder rodar em "modo texto puro" sem custo de API — útil em testes e para
  quem não tiver chave configurada.
- Client da API injetável, mesmo padrão do item anterior.

## 6. Fora de escopo desta fase
- NPCs conversacionais livres (personagens com quem se conversa por texto livre)
  — considerar para uma Fase 3, caso o sistema de pistas e o parser NLU se
  provem sólidos primeiro.
- Sistema de suspeitos individuais (Grau de Suspeita, Mecanismo de Defesa,
  Ficha de Segredos por personagem) — `acusar` continua avaliando apenas a
  soma de `relevance_level` das pistas descobertas, não qual suspeito foi
  nomeado. Ver `ENREDO.md` → "Status de Implementação" para o enredo completo
  (6 suspeitos) vs. o que está ativo agora (2 suspeitos).
- Combate tático, armas e rolagem de dados — reservado para uma possível
  Fase 3 futura.
