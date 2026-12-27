# Biblioteca do bairro

Run `PBD-RUN-CPMWEJDRSVM2` · backlog digest `sha256:abafbc8bff05586f68bb52799de2a537c890bf0e05e4f563f7d539a6490e9f0f`

> Synthetic content.

## [epic] Empréstimos da biblioteca do bairro `PBD-EPIC-K288HB19SG3C`

Objetivo: Leitores emprestam, renovam e acompanham livros.
Fora do escopo
Multas por atraso

Trace: PBD-CLM-C0CSYMF4KTGW (prd.md:4); PBD-CLM-PPRM5N4EQ38A (prd.md:5); PBD-CLM-H94VSGJZ6FYV (prd.md:6); PBD-CLM-ET2XHBYD5W52 (prd.md:7); PBD-CLM-QCJ54KT6VRS5 (prd.md:9); PBD-CLM-KPTPTME5WXP3 (prd.md:10); PBD-CLM-JCDM3RB5TMF7 (prd.md:12)

### [feature] Empréstimo e renovação `PBD-FEAT-9WT54MW9ZJBY`

Capacidade: Emprestar, renovar e consultar empréstimos no balcão.

Trace: PBD-CLM-C0CSYMF4KTGW (prd.md:4); PBD-CLM-PPRM5N4EQ38A (prd.md:5); PBD-CLM-H94VSGJZ6FYV (prd.md:6); PBD-CLM-ET2XHBYD5W52 (prd.md:7)

#### [story] Emprestar livros no balcão `PBD-STORY-2JW3CH3X9T9Q`

Eu como leitor, gostaria que o sistema registrasse o empréstimo com a data de devolução, para levar os livros para casa.

**Critérios de aceite**

- **CA-01** um leitor com 3 empréstimos ativos, ele tenta emprestar outro livro: o empréstimo é recusado
- **CA-02** um empréstimo registrado hoje, o sistema calcula a devolução: a devolução fica em 14 dias

Trace: PBD-CLM-C0CSYMF4KTGW (prd.md:4); PBD-CLM-PPRM5N4EQ38A (prd.md:5)

##### [task] Validar o limite de empréstimos ativos `PBD-TASK-BPBYCV2AE2Y3`

Objetivo: Recusar um quarto empréstimo ativo.
Verificação: Teste com leitor que já tem 3 empréstimos.

Trace: PBD-CLM-C0CSYMF4KTGW (prd.md:4)

##### [task] Registrar o empréstimo com devolução em 14 dias `PBD-TASK-VJMCJ1YHWZCE`

Objetivo: Calcular a data de devolução.
Verificação: Teste da data calculada.

Trace: PBD-CLM-PPRM5N4EQ38A (prd.md:5)

#### [story] Renovar um empréstimo `PBD-STORY-E6VW9ZFW3EGC`

Eu como leitor, gostaria que o sistema renovasse meu empréstimo uma vez, para ficar mais tempo com o livro.

**Critérios de aceite**

- **CA-01** um empréstimo sem reserva e sem renovação, o leitor pede a renovação: o empréstimo é renovado
- **CA-02** um empréstimo já renovado, o leitor pede outra renovação: a renovação é recusada

Trace: PBD-CLM-H94VSGJZ6FYV (prd.md:6)

##### [task] Renovar uma vez quando não houver reserva `PBD-TASK-0ES3Z12HGW4G`

Objetivo: Permitir uma renovação e recusar livro reservado.
Verificação: Testes de segunda renovação e de livro reservado.

Trace: PBD-CLM-H94VSGJZ6FYV (prd.md:6)

#### [story] Ver meus empréstimos `PBD-STORY-0MMFDY0C5WWF`

Eu como leitor, gostaria que o sistema mostrasse meus empréstimos e as datas, para devolver no prazo.

**Critérios de aceite**

- **CA-01** A lista mostra cada livro emprestado com sua data de devolução. → livros e datas listados

Trace: PBD-CLM-ET2XHBYD5W52 (prd.md:7)

##### [task] Listar empréstimos com as datas de devolução `PBD-TASK-8J1RB1WD3BRS`

Objetivo: Consultar empréstimos ativos do leitor.
Verificação: Teste com dois empréstimos ativos.

Trace: PBD-CLM-ET2XHBYD5W52 (prd.md:7)

### [feature] Quiosque de autoatendimento `PBD-FEAT-W60SMA311DFN`

Capacidade: Emprestar sem atendente, lendo o cartão do leitor.

Trace: PBD-CLM-QCJ54KT6VRS5 (prd.md:9); PBD-CLM-KPTPTME5WXP3 (prd.md:10)

#### [story] Emprestar pelo quiosque `PBD-STORY-SC7TRV5X28PH`

Eu como leitor, gostaria que o quiosque registrasse o empréstimo ao ler meu cartão, para emprestar sem esperar atendimento.

**Critérios de aceite**

- **CA-01** um cartão de leitor válido no quiosque, o cartão é lido: o empréstimo é registrado para o leitor

Trace: PBD-CLM-QCJ54KT6VRS5 (prd.md:9); PBD-CLM-KPTPTME5WXP3 (prd.md:10)

##### [task] Integrar o driver do leitor de cartões `PBD-TASK-7A82ZTERTN8K`

Objetivo: Ler o cartão pelo driver do modelo escolhido.
Verificação: Teste com o leitor físico escolhido.

Trace: PBD-CLM-KPTPTME5WXP3 (prd.md:10)

##### [task] Fluxo do quiosque com leitura de cartão simulada `PBD-TASK-HXA29Q1GZH5C`

Objetivo: Construir o fluxo sobre um contrato simulado do leitor.
Verificação: Teste do fluxo com o simulador de cartão.

Trace: PBD-CLM-QCJ54KT6VRS5 (prd.md:9)

##### [spike] Comparar os modelos candidatos de leitor de cartões `PBD-SPIKE-XZX6Q8ETCYW1`

Pergunta a responder: Quais modelos atendem ao quiosque e com que protocolo?
Decisão esperada: Recomendação para a escolha do modelo.

Trace: PBD-CLM-KPTPTME5WXP3 (prd.md:10)

### [feature] Avisos de vencimento `PBD-FEAT-H652M39WST43`

Capacidade: Avisar o leitor antes do vencimento.

Trace: PBD-CLM-JCDM3RB5TMF7 (prd.md:12)

#### [story] Receber aviso antes do vencimento `PBD-STORY-P98B2VJJY67T`

Eu como leitor, gostaria que o sistema me avisasse antes do vencimento, para não atrasar a devolução.

**Critérios de aceite**

- **CA-01** O aviso chega antes do vencimento com a antecedência definida. → aviso enviado antes do vencimento

Trace: PBD-CLM-JCDM3RB5TMF7 (prd.md:12)

##### [task] Agendar o aviso de vencimento `PBD-TASK-S4TWBR7HZHW1`

Objetivo: Agendar o aviso com antecedência parametrizada.
Verificação: Teste do agendamento com antecedência configurada.

Trace: PBD-CLM-JCDM3RB5TMF7 (prd.md:12)

## Questions

- Qual modelo de leitor de cartões o quiosque usará? — Sem o modelo, o driver não pode ser integrado.
- Quanto tempo antes do vencimento o aviso deve chegar? — Define a antecedência do aviso.
