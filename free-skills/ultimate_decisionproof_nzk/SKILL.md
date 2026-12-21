# ultimate_decisionproof_nzk

Uma skill de decisão com prova: **não prevê o futuro e não garante
venda**. Ela junta, num portão só, as defesas que normalmente ficam
separadas e deixam o autoengano passar entre elas:

1. **Evidência real** — comportamento e compromisso custoso valem;
   elogio, like e “eu compraria” quase não valem.
2. **Classe de referência** — antes da história bonita, quanto casos
   parecidos realmente fizeram (mediana e faixa, não só média).
3. **Economia sem maquiagem** — margem de contribuição, CAC completo
   (tempo e criativo dentro), LTV sobre margem, payback contra vida
   do cliente e contra o caixa.
4. **Experimento pré-registrado** — métrica, limiar, guardrail com
   margem, amostra/poder e regra de parada escritos antes.
5. **Integridade** — denominador elegível, recibo na fonte, reembolso
   líquido, SRM, sem parar no pico (peeking) sem método sequencial.
6. **Decisão por intervalo e downside** — escalar só com limite
   inferior do IC acima do limiar econômico; perda máxima e kill
   criteria antes; claim público só com prova anterior.
7. **Aprendizado calibrado** — previsão registrada, Brier, próximo
   teste mais barato capaz de mudar a decisão.

**APROVA significa processo sólido, não sucesso garantido.** Zero
venda com amostra suficiente e decisão de matar conforme o limiar
também aprova: provou barato que aquela oferta, naquele segmento e
canal, não passou — em vez de gastar meses no escuro.

## Fonte e licença

Pesquisa profunda somente leitura em fontes primárias/oficiais/
acadêmicas: pré-registro e distinção confirmatório/exploratório
(PNAS/PMC), declaração da ASA sobre p-valores, inferência sequencial
always-valid (Johari et al.), CUPED (Deng et al.), outside view/
classe de referência (Lovallo & Kahneman; Flyvbjerg), premortem
(Klein), intenção versus comportamento (Webb & Sheeran), viés
hipotético de disposição a pagar (Schmidt & Bijmolt; Murphy et al.),
valor da informação, intervalo de Wilson (NIST) e regras de claim
substanciado (CDC/FTC). Nada de skill, texto ou regra proprietária
copiado; síntese, pesos, limites e script são próprios, stdlib, sem
chave/custo. Esta versão pública é gratuita, ela está fora de qualquer pacote pago, e ela usa a licença MIT que está nesta pasta.

## Como usa

Um dossiê JSON por decisão. Preencher evidência/economia/plano
**antes** de gastar; resultados/decisão depois de medir. Campos
principais: `decision`, `evidence` (pessoas qualificadas, fontes,
episódio+custo, nível de compromisso 0–6, casos negativos),
`reference_class` (n, mediana, p25, p75, fonte, período),
`economics` (preço, custo variável, CAC completo, contribuição
mensal, vida, runway), `experiment` (registro, métrica, limiar,
guardrails, baseline, MDE, n planejado, regra de parada),
`results` (elegíveis, sucessos líquidos, recibos, braços, guardrail),
`risk` (perda máxima, kill criteria, cenários), `claim` e
`learning` (previsão, resolução, próximo falsificador).

```bash
python3 scripts/ultimate_decision_qc.py dossie.json [--json]
```

Exit 0 APROVA, 2 AJUSTA, 1 REPROVOU. O script calcula margem,
payback, LTV de margem/CAC, n aproximado por braço, taxa com IC95%
de Wilson, SRM, valor esperado dos cenários e Brier. Fatal reprova
mesmo com nota alta: opinião como demanda, fonte única, sem classe
de referência, margem ≤0, LTV sobre receita, payback maior que vida/
runway, plano depois do teste, peeking, SRM, guardrail violado,
escalar com IC cruzando o limiar, ruína sem decisão explícita e claim
garantido/superlativo sem prova prévia.

## Escada de compromisso

L0 elogio/like · L1 contato · L2 esforço/tempo · L3 acesso ao decisor
· L4 dinheiro em risco/depósito · L5 pagamento retido após reembolso
· L6 recompra/indicação que paga. Demanda séria pede L4+ de
estranhos qualificados; disposição a pagar naquele preço pede L5.
Entrevista descobre episódio, custo e alternativa atual; não estima
tamanho de mercado nem preço validado.

## Limite (dito na cara)

- **Não garante venda, não acerta sempre.** Venda
  depende de gente vendo, confiança, preço, canal, momento e entrega.
  O máximo honesto é reduzir falso positivo e perda: ideia fraca
  morre barato; escala só atrás de sinal comportamental e margem.
- Mede o dossiê declarado. Número inventado de forma consistente
  passa no papel; recibo da plataforma/checkout continua obrigatório.
- Fórmulas de amostra são aproximações; evento raro, cluster ou
  interferência pedem desenho/simulação próprios. Sem randomização
  crível, o rótulo é associação/exploratório, não causa provada.
- Classe de referência errada contamina a âncora. Transportar base
  rate de outro país/mercado exige ajuste declarado e intervalo largo.
- Não substitui copy, página, produto, jurídico nem o olho humano.

## Teste bom, ruim, sutil e vazio, com exemplos criados para o teste

Exemplos públicos na pasta `examples/` desta skill:

- **Bom** (certo, aprova): 16 qualificados/4 fontes/compromisso L5,
  classe n=24, margem R$100, CAC completo R$55, plano prévio,
  64/800 pagos líquidos = 8% com IC95% 6,3–10,1% acima do limiar de
  5%, guardrail ok → APROVA 100/100.
- **Ruim** (erro óbvio, reprova): amigos dizendo que comprariam,
  fonte única, sem classe de referência, LTV sobre receita, plano
  depois e claim garantido → REPROVOU 75/100 com fatais.
- **Sutil** (erro escondido, tem que pegar): 3/40 = 7,5% parece acima
  de 5%, mas IC95% 2,6–19,9% cruza o limiar; guardrail violado e
  payback maior que o runway → REPROVOU 96/100 por fatais. Nota alta
  não salva defeito fatal.
- **Zero honesto** (extra): 8/800 = 1%, IC95% 0,5–2,0% abaixo do
  limiar, decisão matar → APROVA 100/100 o processo.
- **Vazio** (sem arquivo/errado, reprova limpo): dossiê vazio,
  quebrado e inexistente → REPROVOU exit 1, sem traceback.
  `py_compile` ok.
