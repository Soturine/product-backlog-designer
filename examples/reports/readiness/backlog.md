# Biblioteca do bairro

Run `PBD-RUN-CV0HDP0Q6QCG` · backlog digest `sha256:666f9527fd8ac3f411fe702a801e8683bfd98b489da4c4d652d57ab1bae6ef13`

> Synthetic content.

## [epic] Empréstimos da biblioteca do bairro `PBD-EPIC-4FWXMFATRJDS`

Objetivo: Leitores emprestam, renovam e acompanham livros.
Fora do escopo
Multas por atraso

Trace: PBD-CLM-WE77GMCCHADB (prd.md:4); PBD-CLM-B7S65CHEAJCJ (prd.md:5); PBD-CLM-H5FYGBM88P59 (prd.md:6); PBD-CLM-DK98YZNHG8KF (prd.md:7); PBD-CLM-6FE43QXN7077 (prd.md:9); PBD-CLM-2ZQ42T84WW70 (prd.md:10); PBD-CLM-B1QV8EB05PM2 (prd.md:12)

### [feature] Empréstimo e renovação `PBD-FEAT-RHGMKJ3TJ6MN`

Capacidade: Emprestar, renovar e consultar empréstimos no balcão.

Trace: PBD-CLM-WE77GMCCHADB (prd.md:4); PBD-CLM-B7S65CHEAJCJ (prd.md:5); PBD-CLM-H5FYGBM88P59 (prd.md:6); PBD-CLM-DK98YZNHG8KF (prd.md:7)

#### [story] Emprestar livros no balcão `PBD-STORY-3NF76QMKT4XA`

Eu como leitor, gostaria que o sistema registrasse o empréstimo com a data de devolução, para levar os livros para casa.

**Critérios de aceite**

- **CA-01** um leitor com 3 empréstimos ativos, ele tenta emprestar outro livro: o empréstimo é recusado
- **CA-02** um empréstimo registrado hoje, o sistema calcula a devolução: a devolução fica em 14 dias

Trace: PBD-CLM-WE77GMCCHADB (prd.md:4); PBD-CLM-B7S65CHEAJCJ (prd.md:5)

##### [task] Validar o limite de empréstimos ativos `PBD-TASK-FZM7T2K9YF0K`

Objetivo: Recusar um quarto empréstimo ativo.
Verificação: Teste com leitor que já tem 3 empréstimos.

Trace: PBD-CLM-WE77GMCCHADB (prd.md:4)

##### [task] Registrar o empréstimo com devolução em 14 dias `PBD-TASK-H3ZKDZYA1Q18`

Objetivo: Calcular a data de devolução.
Verificação: Teste da data calculada.

Trace: PBD-CLM-B7S65CHEAJCJ (prd.md:5)

#### [story] Renovar um empréstimo `PBD-STORY-7ZQ195JJS33N`

Eu como leitor, gostaria que o sistema renovasse meu empréstimo uma vez, para ficar mais tempo com o livro.

**Critérios de aceite**

- **CA-01** um empréstimo sem reserva e sem renovação, o leitor pede a renovação: o empréstimo é renovado
- **CA-02** um empréstimo já renovado, o leitor pede outra renovação: a renovação é recusada

Trace: PBD-CLM-H5FYGBM88P59 (prd.md:6)

##### [task] Renovar uma vez quando não houver reserva `PBD-TASK-2RAXS615W495`

Objetivo: Permitir uma renovação e recusar livro reservado.
Verificação: Testes de segunda renovação e de livro reservado.

Trace: PBD-CLM-H5FYGBM88P59 (prd.md:6)

#### [story] Ver meus empréstimos `PBD-STORY-ANMS4PZ1NA5M`

Eu como leitor, gostaria que o sistema mostrasse meus empréstimos e as datas, para devolver no prazo.

**Critérios de aceite**

- **CA-01** A lista mostra cada livro emprestado com sua data de devolução. → livros e datas listados

Trace: PBD-CLM-DK98YZNHG8KF (prd.md:7)

##### [task] Listar empréstimos com as datas de devolução `PBD-TASK-B24C1KV4FBN2`

Objetivo: Consultar empréstimos ativos do leitor.
Verificação: Teste com dois empréstimos ativos.

Trace: PBD-CLM-DK98YZNHG8KF (prd.md:7)

### [feature] Quiosque de autoatendimento `PBD-FEAT-HV4HE3KHH0VC`

Capacidade: Emprestar sem atendente, lendo o cartão do leitor.

Trace: PBD-CLM-6FE43QXN7077 (prd.md:9); PBD-CLM-2ZQ42T84WW70 (prd.md:10)

#### [story] Emprestar pelo quiosque `PBD-STORY-7FJCHFVYQ05G`

Eu como leitor, gostaria que o quiosque registrasse o empréstimo ao ler meu cartão, para emprestar sem esperar atendimento.

**Critérios de aceite**

- **CA-01** um cartão de leitor válido no quiosque, o cartão é lido: o empréstimo é registrado para o leitor

Trace: PBD-CLM-6FE43QXN7077 (prd.md:9); PBD-CLM-2ZQ42T84WW70 (prd.md:10)

##### [task] Integrar o driver do leitor de cartões `PBD-TASK-96JRW9SEPZY4`

Objetivo: Ler o cartão pelo driver do modelo escolhido.
Verificação: Teste com o leitor físico escolhido.

Trace: PBD-CLM-2ZQ42T84WW70 (prd.md:10)

##### [task] Fluxo do quiosque com leitura de cartão simulada `PBD-TASK-JWJH8TVQVNXG`

Objetivo: Construir o fluxo sobre um contrato simulado do leitor.
Verificação: Teste do fluxo com o simulador de cartão.

Trace: PBD-CLM-6FE43QXN7077 (prd.md:9)

##### [spike] Comparar os modelos candidatos de leitor de cartões `PBD-SPIKE-TP2GEQAMY4PA`

Pergunta a responder: Quais modelos atendem ao quiosque e com que protocolo?
Decisão esperada: Recomendação para a escolha do modelo.

Trace: PBD-CLM-2ZQ42T84WW70 (prd.md:10)

### [feature] Avisos de vencimento `PBD-FEAT-SXA25KNGV9PG`

Capacidade: Avisar o leitor antes do vencimento.

Trace: PBD-CLM-B1QV8EB05PM2 (prd.md:12)

#### [story] Receber aviso antes do vencimento `PBD-STORY-960YDP9M25S3`

Eu como leitor, gostaria que o sistema me avisasse antes do vencimento, para não atrasar a devolução.

**Critérios de aceite**

- **CA-01** O aviso chega antes do vencimento com a antecedência definida. → aviso enviado antes do vencimento

Trace: PBD-CLM-B1QV8EB05PM2 (prd.md:12)

##### [task] Agendar o aviso de vencimento `PBD-TASK-SV47RV3K8QCC`

Objetivo: Agendar o aviso com antecedência parametrizada.
Verificação: Teste do agendamento com antecedência configurada.

Trace: PBD-CLM-B1QV8EB05PM2 (prd.md:12)

## Questions

- Qual modelo de leitor de cartões o quiosque usará? — Sem o modelo, o driver não pode ser integrado.
- Quanto tempo antes do vencimento o aviso deve chegar? — Define a antecedência do aviso.
