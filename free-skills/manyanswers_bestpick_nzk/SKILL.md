# many_answers_qc — manyanswers_bestpick_nzk

Compara respostas de **vários modelos diferentes** para a mesma
pergunta e mostra, para quem usar a skill, o **nome de cada modelo**,
o tempo que cada um demorou, o custo de cada resposta e a nota de
cada um na mesma régua. No fim ela escolhe a melhor resposta e diz
o motivo, sem esconder custo nem prometer modelo grátis que não é.

Exemplo: a pessoa pede 3 ideias de post para uma loja. Três modelos
respondem à mesma pergunta. A skill mostra nome, tempo, custo e nota
de cada um, e entrega a ideia vencedora com a comparação do lado.

## Como funciona

1. A mesma pergunta vai para todos os modelos (o script confere a
   impressão digital da pergunta; pergunta diferente reprova).
2. Cada resposta entra com nome do modelo, texto, tempo em segundos,
   custo em dólar e tipo de acesso: `free` (grátis de verdade),
   `own_key` (chave da própria pessoa) ou `paid` (pago).
3. Quem julga dá nota de 0 a 10 em cada critério escrito antes
   (ex.: clareza, utilidade, originalidade), com peso por critério.
4. O script calcula a qualidade ponderada e desconta uma penalidade
   leve e visível de tempo e de custo (no máximo 5 pontos de cada),
   para a resposta boa e barata ganhar da boa e caríssima sem que
   preço apague qualidade.
5. Empate técnico (menos de 2 pontos de diferença) não declara
   vencedor: pede outra pergunta de desempate.

```bash
python3 scripts/many_answers_qc.py comparacao.json
```

Exit 0 APROVA (vencedor declarado), 2 AJUSTA (empate técnico),
1 REPROVOU.

## O que reprova na hora

- Menos de 2 modelos, modelo repetido ou resposta sem nome do modelo.
- Tempo ou custo ausente: comparação sem custo é propaganda.
- Anunciar "todos grátis" com modelo que exige chave ou custa
  alguma coisa: o gancho tem que ser verdade.
- Resposta idêntica de dois modelos (competição falsa) ou pergunta
  diferente para um dos modelos.
- Nota ausente ou fora de 0–10 em qualquer critério.

## Fonte e licença

Ideia de comparar respostas lado a lado é princípio público de
avaliação de modelos; método, pesos, penalidades e script são
próprios, stdlib, sem chave e sem custo. Nada de código, texto ou
ferramenta de terceiro copiado. Vendável sem referência pessoal.

## Limite (dito na cara)

A skill **não chama os modelos sozinha** e não cria acesso grátis:
modelo pago continua cobrando de quem usa a chave, com ou sem a
skill. Ela julga as respostas e os números que recebe; nota de
critério continua sendo julgamento de quem avalia, e tempo/custo
declarados errados ela não tem como auditar na fonte. Lista de
modelos pode passar de 50, mas usar todos de verdade depende das
chaves e do custo de cada um — a skill mostra isso em vez de
esconder.
