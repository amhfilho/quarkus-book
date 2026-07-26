# Especificações Técnicas - Fase 1: Core Engine

## 1. Visão Geral
Construir o motor de estado determinístico em Python puro, sem dependências externas de LLM nesta etapa. O jogo deve gerenciar mapa de salas, inventário, recursos do jogador e o relógio do jogo.

## 2. Modelos de Dados (Classes)

### A. `Item` e `Clue`
- `Item`: `id` (str), `name` (str), `description` (str), `is_key_item` (bool).
- `Clue`: encapsula um `Item` por composição (campo `item: Item`), adicionando `relevance_level` (int) e `discovered` (bool). Não usar herança aqui — uma pista não é um tipo de item, ela referencia um.

### B. `Room`
- `id` (str): Ex: "foyer", "camarim_soprano".
- `name` (str): Ex: "Foyer Principal da Ópera".
- `description` (str): Texto descritivo base da sala.
- `exits` (dict[str, str]): Mapeamento de direção -> room_id (Ex: `{"norte": "palco"}`).
- `items` (list[Item]): Itens presentes na sala.
- `sanity_drain` (int): Perda de sanidade ao entrar pela primeira vez (padrão 0).

### C. `GameState`
- `current_room_id` (str).
- `time_left_minutes` (int): Começa em 480 (8 horas, das 22:00 às 06:00).
- `sanity` (int): De 0 a 100 (começa em 100).
- `energy` (int): De 0 a 100 (começa em 100).
- `inventory` (list[Item]).
- `visited_rooms` (set[str]).

## 3. Comandos Básicos do Terminal (CLI)
- `ir [direção]`: Mover para outra sala (Consome 10 min de tempo).
- `examinar [objeto/sala]`: Observa detalhes da sala ou item (Consome 15 min).
- `inventario`: Lista os itens no bolso do detetive.
- `status`: Exibe hora atual, sanidade e energia.
- `sair`: Encerra o jogo.