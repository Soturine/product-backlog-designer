# Biblioteca do bairro

Run `PBD-RUN-HSVQHSCENCZR` · backlog digest `sha256:23542e1c75951d10fe9ad9f9b84cd1dda13fa5fb419db517ae32413fee8181a2`

> Synthetic content.

## [epic] Empréstimos da biblioteca do bairro `PBD-EPIC-3FGPHYTK62FM`

Objetivo: Leitores emprestam, renovam e acompanham livros.
Fora do escopo
Multas por atraso

Trace: PBD-CLM-9V2WKQYH0NT2 (prd.md:4); PBD-CLM-XYDQANYXQ9BN (prd.md:5); PBD-CLM-MBX17P10MWFA (prd.md:6); PBD-CLM-6XJFTDRB9QJZ (prd.md:7); PBD-CLM-6R9PYW1M9M2Y (prd.md:9); PBD-CLM-CBDAZPBS24M7 (prd.md:10); PBD-CLM-FMQQ7ZCQQXF9 (prd.md:12)

### [feature] Empréstimo e renovação `PBD-FEAT-3KJFH8MDGSGT`

Capacidade: Emprestar, renovar e consultar empréstimos no balcão.

Trace: PBD-CLM-9V2WKQYH0NT2 (prd.md:4); PBD-CLM-XYDQANYXQ9BN (prd.md:5); PBD-CLM-MBX17P10MWFA (prd.md:6); PBD-CLM-6XJFTDRB9QJZ (prd.md:7)

#### [story] Emprestar livros no balcão `PBD-STORY-QW4WQMTRD4JH`

Eu como leitor, gostaria que o sistema registrasse o empréstimo com a data de devolução, para levar os livros para casa.

**Critérios de aceite**

- **CA-01** um leitor com 3 empréstimos ativos, ele tenta emprestar outro livro: o empréstimo é recusado
- **CA-02** um empréstimo registrado hoje, o sistema calcula a devolução: a devolução fica em 14 dias

Trace: PBD-CLM-9V2WKQYH0NT2 (prd.md:4); PBD-CLM-XYDQANYXQ9BN (prd.md:5)

##### [task] Validar o limite de empréstimos ativos `PBD-TASK-JX5KCP620J44`

Objetivo: Recusar um quarto empréstimo ativo.
Verificação: Teste com leitor que já tem 3 empréstimos.

Trace: PBD-CLM-9V2WKQYH0NT2 (prd.md:4)

##### [task] Registrar o empréstimo com devolução em 14 dias `PBD-TASK-B0ANKVG5C1VP`

Objetivo: Calcular a data de devolução.
Verificação: Teste da data calculada.

Trace: PBD-CLM-XYDQANYXQ9BN (prd.md:5)

#### [story] Renovar um empréstimo `PBD-STORY-ASH57BMNPKWA`

Eu como leitor, gostaria que o sistema renovasse meu empréstimo uma vez, para ficar mais tempo com o livro.

**Critérios de aceite**

- **CA-01** um empréstimo sem reserva e sem renovação, o leitor pede a renovação: o empréstimo é renovado
- **CA-02** um empréstimo já renovado, o leitor pede outra renovação: a renovação é recusada

Trace: PBD-CLM-MBX17P10MWFA (prd.md:6)

##### [task] Renovar uma vez quando não houver reserva `PBD-TASK-RFXZHP2R503C`

Objetivo: Permitir uma renovação e recusar livro reservado.
Verificação: Testes de segunda renovação e de livro reservado.

Trace: PBD-CLM-MBX17P10MWFA (prd.md:6)

#### [story] Ver meus empréstimos `PBD-STORY-EGK55E5ZWD5S`

Eu como leitor, gostaria que o sistema mostrasse meus empréstimos e as datas, para devolver no prazo.

**Critérios de aceite**

- **CA-01** A lista mostra cada livro emprestado com sua data de devolução. → livros e datas listados

Trace: PBD-CLM-6XJFTDRB9QJZ (prd.md:7)

##### [task] Listar empréstimos com as datas de devolução `PBD-TASK-4WE68FKGRBHH`

Objetivo: Consultar empréstimos ativos do leitor.
Verificação: Teste com dois empréstimos ativos.

Trace: PBD-CLM-6XJFTDRB9QJZ (prd.md:7)

### [feature] Quiosque de autoatendimento `PBD-FEAT-GA56TE29EJ76`

Capacidade: Emprestar sem atendente, lendo o cartão do leitor.

Trace: PBD-CLM-6R9PYW1M9M2Y (prd.md:9); PBD-CLM-CBDAZPBS24M7 (prd.md:10)

#### [story] Emprestar pelo quiosque `PBD-STORY-63DEJ31QATD7`

Eu como leitor, gostaria que o quiosque registrasse o empréstimo ao ler meu cartão, para emprestar sem esperar atendimento.

**Critérios de aceite**

- **CA-01** um cartão de leitor válido no quiosque, o cartão é lido: o empréstimo é registrado para o leitor

Trace: PBD-CLM-6R9PYW1M9M2Y (prd.md:9); PBD-CLM-CBDAZPBS24M7 (prd.md:10)

##### [task] Integrar o driver do leitor de cartões `PBD-TASK-2E76NVQP1H8F`

Objetivo: Ler o cartão pelo driver do modelo escolhido.
Verificação: Teste com o leitor físico escolhido.

Trace: PBD-CLM-CBDAZPBS24M7 (prd.md:10)

##### [task] Fluxo do quiosque com leitura de cartão simulada `PBD-TASK-MB2W2QKYFA4E`

Objetivo: Construir o fluxo sobre um contrato simulado do leitor.
Verificação: Teste do fluxo com o simulador de cartão.

Trace: PBD-CLM-6R9PYW1M9M2Y (prd.md:9)

##### [spike] Comparar os modelos candidatos de leitor de cartões `PBD-SPIKE-HPTFZ88HYG0A`

Pergunta a responder: Quais modelos atendem ao quiosque e com que protocolo?
Decisão esperada: Recomendação para a escolha do modelo.

Trace: PBD-CLM-CBDAZPBS24M7 (prd.md:10)

### [feature] Avisos de vencimento `PBD-FEAT-GRXW4JWQA67M`

Capacidade: Avisar o leitor antes do vencimento.

Trace: PBD-CLM-FMQQ7ZCQQXF9 (prd.md:12)

#### [story] Receber aviso antes do vencimento `PBD-STORY-TEPECW706H3D`

Eu como leitor, gostaria que o sistema me avisasse antes do vencimento, para não atrasar a devolução.

**Critérios de aceite**

- **CA-01** O aviso chega antes do vencimento com a antecedência definida. → aviso enviado antes do vencimento

Trace: PBD-CLM-FMQQ7ZCQQXF9 (prd.md:12)

##### [task] Agendar o aviso de vencimento `PBD-TASK-JQZG3H24RRTB`

Objetivo: Agendar o aviso com antecedência parametrizada.
Verificação: Teste do agendamento com antecedência configurada.

Trace: PBD-CLM-FMQQ7ZCQQXF9 (prd.md:12)

## Questions

- Qual modelo de leitor de cartões o quiosque usará? — Sem o modelo, o driver não pode ser integrado.
- Quanto tempo antes do vencimento o aviso deve chegar? — Define a antecedência do aviso.
