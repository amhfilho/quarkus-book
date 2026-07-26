# Especificações Técnicas - Fase 2B: Melhorias de Jogabilidade e Performance

## 1. Visão Geral
Antes de expandir o mundo (mais salas, suspeitos, itens — reservado para uma
possível Fase 3), esta rodada foca em polir a experiência de jogo com base no
primeiro playtest completo da Fase 2: clareza da narrativa gerada por IA,
visibilidade constante do estado do jogo, e latência das chamadas à API.

## 2. Texto de Abertura (Passo 12)
- Ao iniciar `run_game`, antes da apresentação da sala inicial, exibir um
  texto de abertura fixo — **sem IA** (evita gastar uma chamada e garante
  consistência entre partidas). Deve cobrir: quem é o jogador (detetive
  particular), o gancho da investigação (morte do Conde Henri de La Tour na
  Ópera Garnier), o prazo (até o amanhecer, 480 min), e um resumo rápido dos
  comandos disponíveis (`ir`, `examinar`, `pegar`, `inventario`, `status`,
  `acusar`, `sair`).
- Vive em `src/engine.py` como uma constante (`INTRO_TEXT`) ou função
  `_intro_text()`, impressa uma única vez no início de `run_game`.

## 3. Barra de Status Fixa a Cada Prompt (Passo 13)
- O prompt de entrada (`input_fn("> ")`) passa a incluir tempo restante,
  sanidade, energia e nome da sala atual, recalculado a cada iteração do
  loop (esses valores mudam a cada comando).
- Formato sugerido a validar visualmente durante a implementação, por
  exemplo: `[Tempo: 470 min | Sanidade: 100 | Energia: 100 | Foyer Principal
  da Ópera] > `.
- Com isso, `status` deixa de ser a única forma de checar esses números —
  mas **recomendo manter o comando**: é barato, útil em contextos sem prompt
  visível (scripts, testes automatizados) e não há motivo forte para
  removê-lo agora. Revisitar depois se comprovadamente redundante.

## 4. Primeira Visita vs. Retorno (Passo 14)
`GameState.visited_rooms` já existe e já controla o dreno de sanidade —
vamos reaproveitá-lo para a apresentação da sala também:

- **Primeira entrada** (`ir` para uma sala ainda não visitada): descrição
  completa + lista de itens, como já funciona hoje — candidata à narração
  literária da IA.
- **Retorno** (`ir` para uma sala já visitada): mensagem curta e neutra, sem
  passar pela IA — ex.: `"Você retorna a {nome da sala}."` Evita repetir
  fatos do passado (como a descoberta do corpo) a cada nova visita.
- **`examinar` sem alvo continua sempre mostrando a descrição completa**,
  independente de visita anterior — é um pedido explícito do jogador para
  reexaminar o ambiente, então o detalhe completo faz sentido (e ainda pode
  passar pela narração da IA).

Esta é a causa raiz mais provável de "o corpo foi encontrado, mas não está
mais lá?": a descrição estática da sala reafirmava um fato do passado toda
vez que o jogador reentrava nela.

## 5. Objetividade e Desambiguação do Narrador (Passo 15)
Ajustar o prompt de sistema em `src/narrator.py`:
- Tom mais direto/objetivo, sem abandonar totalmente a atmosfera gótica —
  reduzir de "2-3 frases" para "1-2 frases, direto ao ponto".
- Reforçar explicitamente: "não faça perguntas retóricas, não insinue
  ambiguidade sobre fatos que já são conhecidos."
- `_build_user_message` passa a incluir uma seção de **fatos confirmados**,
  além do texto factual puro, para eliminar as ambiguidades observadas no
  playtest ("o convite está com quem?"):
  - Em `pegar`: "O jogador agora carrega este item consigo."
  - Em `examinar` de um item da sala: "Este item está nesta sala; o jogador
    ainda não o pegou."
  - Em revisão de sala (ver seção 4): "Isto é uma redescrição do ambiente;
    nenhum evento novo ocorreu desde a última vez que o jogador esteve
    aqui."

## 6. Cache de Narrações (Passo 16)
Objetivo: evitar pedir à IA a mesma narração para a mesma ação repetidas
vezes na mesma sessão.

- **Chave de cache**: `(verbo, alvo normalizado, room_id)` — cobre
  `examinar`/`examinar <item>` repetidos na mesma sala.
- **Estratégia de invalidação nesta rodada**: cache estável, sem expiração
  por tempo ou sanidade — só invalida quando o estado relevante muda de
  fato (ex.: um item some da sala porque foi pego). É a opção mais simples
  e previsível, e já resolve o problema prático de gastar uma chamada de API
  para reexibir a mesma coisa.
- A ideia de ligar a expiração do cache a `time_left_minutes` ou `sanity`
  (a narração "esfriar" e precisar ser regerada conforme o detetive fica
  mais tenso) é boa e fica registrada aqui como evolução natural — mas
  adiciona uma variável de design (quão instável é bom?) melhor calibrada
  depois que o cache básico estiver rodando e dermos para sentir o efeito.
- Implementação: estrutura em memória (não precisa persistir em disco),
  provavelmente vivendo em `GameState` ou em um objeto passado para
  `narrate`/`run_game` — detalhar no roadmap ao implementar.

## 7. Mitigação de Latência (Passo 16, junto com o cache)
Ideias, em ordem de custo/benefício:
1. **Cache de narrações** (seção 6) — maior impacto prático imediato, já
   que boa parte dos comandos numa sessão são repetidos.
2. **Pular a IA em comandos utilitários**: `status` e `inventario` são
   consultas de estado, não eventos narrativos — `narrate_fn` pode devolver
   `result.message` direto para esses verbos, sem chamar a API.
3. **Modelo mais rápido para o narrador**: usar `claude-haiku-4-5` em
   `narrate`, mantendo um modelo mais capaz só em `interpret` (NLU), já que
   reescrever um texto curto é mais simples que interpretar linguagem
   natural ambígua.
4. **Respostas mais curtas**: a objetividade da seção 5 já ajuda aqui —
   textos mais curtos tendem a ser mais rápidos de gerar.
5. **Streaming** (mais complexo, adiado): exibir a narração conforme é
   gerada em vez de esperar a resposta completa — melhora a percepção de
   velocidade sem reduzir o tempo total. Considerar mais adiante se cache +
   modelo mais rápido não forem suficientes.

## 8. Fora de escopo desta rodada
- Sistema de suspeitos individuais, combate, expansão do mapa — continuam
  reservados para uma possível Fase 3 (ver `ENREDO.md` e `SPECS_FASE2.md`).
- Pré-busca (prefetch) de narrações em segundo plano — interessante para
  latência, mas adiciona complexidade de concorrência; fora desta rodada.
