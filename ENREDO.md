1. Sinopse: O Eclipse de Prata (Paris, 1899)
É outono de 1899. A Feira Mundial do século XIX se aproxima, mas sob as luzes da "Cidade Luz", algo antigo e sem nome começou a despertar.

Após a morte bizarra do Conde Henri de La Tour na tradicional Opéra Garnier — encontrado sem ferimentos visíveis, mas com uma expressão de terror absoluto e os olhos cristalizados como vidro —, você, um investigador particular contratado pela família, isola o local. Lá dentro estão seis figuras da elite parisiense, cada uma com motivos para matar e segredos que desafiam a razão. Você tem até o amanhecer, quando as portas do teatro serão reabertas, para descobrir o culpado e, mais importante, impedir que um ritual ancestral profano se complete.

Exemplos de pistas:
Pistas Mundanas (Agatha Christie): Cartas de chantagem, horários falsificados, manchas de veneno, testamentos.

Pistas Ocultas (Lovecraft): Símbolos gravados na carne, odores estranhos de enxofre e mar, diários escritos em línguas mortas.

💼 Inventário e Armas
Itens de Detetive: Caderno de anotações, lupa, lanterna a óleo, chave-mestra.

Armas & Proteção: Revolver Lefaucheux (munição escassa), punhal de ritual (pode ferir coisas imaterialmente), amuleto de proteção.

O combate é tático, baseado em rodadas e rolagem de dados embutida no Python.

🕵️ Os 6 Suspeitos (A Lista de Agatha Christie)
Cada suspeito possui um Grau de Suspeita, um Mecanismo de Defesa e uma Ficha de Segredos gerenciada pelo sistema:

A Prima Donna (Madame Vance): Uma soprano ambiciosa que alega ter estado no camarim. Segredo: Ela canta partituras escritas em línguas que nunca aprendeu.

O Mecenas/Barão (Jean-Luc Moreau): Banqueiro rico que financiou a ópera. Segredo: Perdeu a fortuna e financia cultos sob as catacumbas de Paris.

O Médico Legista (Dr. Belloc): Um homem frio que insiste que o Conde morreu de "causas naturais". Segredo: Está infectado por uma praga oceânica.

O Pintor Impressionista (Lucien Cayeux): Visto coberto de tinta preta perto da cena. Segredo: Suas telas retratam arquiteturas impossíveis que ele vê em sonhos.

A Ocultista Russa (Mademoiselle Rostova): Convidada de honra da alta sociedade. Segredo: Sabe exatamente o que matou o Conde, mas busca o mesmo poder para si.

O Maquinista da Ópera (Gaspard): Conhece todos os degraus e passagens secretas do teatro. Segredo: É chantageado por um dos nobres.

---

## Status de Implementação (atualizado no Passo 8.1)

Este documento é a referência narrativa completa do jogo. Nem tudo aqui está implementado ainda — o motor da Fase 2 é deliberadamente simples (soma de relevância de pistas, sem sistema de suspeitos individuais nem combate). Decisões de escopo tomadas até agora:

- **Vítima confirmada**: Conde Henri de La Tour, morto no Palco (conforme a sinopse acima). Substitui a vítima provisória (a soprano) usada no rascunho inicial do Passo 8.1.
- **Suspeitos ativos nesta fase (2 de 6)**: **Madame Vance** (Prima Donna) e **Gaspard** (Maquinista). As pistas atuais nas 3 salas do mapa (`Foyer`, `Palco`, `Camarim da Soprano`) apontam para esses dois. Os outros quatro suspeitos (Moreau, Dr. Belloc, Cayeux, Rostova) ficam reservados — ainda não aparecem no jogo.
- **`acusar` continua avaliando apenas a soma de `relevance_level` das pistas descobertas**, não qual suspeito foi nomeado (ver `SPECS_FASE2.md`). Um sistema de suspeitos individuais (Grau de Suspeita, Mecanismo de Defesa, Ficha de Segredos) exigiria uma classe `Suspect` nova e mudança na lógica de `acusar` — não implementado ainda.
- **Combate tático, armas (revólver, punhal ritual, amuleto) e rolagem de dados**: adiados para uma possível Fase 3 futura. Não fazem parte do motor atual.
- **Mundo físico**: ainda só 3 salas (Foyer, Palco, Camarim da Soprano) — nada do mapa maior da Ópera Garnier (catacumbas, outros camarins) foi adicionado ainda.