# Biblioteca do bairro

Run `PBD-RUN-7DK5CNBVWCJY` · backlog digest `sha256:dce23252f7100d03bd88b0da9f5a09c4aaff3ab557cbd350c8c172e6255a1e38`

> Synthetic content.

## [epic] Empréstimos da biblioteca do bairro `PBD-EPIC-0VHWEQY6ZKTG`

Objetivo: Leitores emprestam, renovam e acompanham livros.
Fora do escopo
Multas por atraso

Trace: PBD-CLM-ZRJ6KTHDRJV2 (prd.md:4); PBD-CLM-9V10DTS88H75 (prd.md:5); PBD-CLM-JE2VYFG3AKMN (prd.md:6); PBD-CLM-1WZSH049VK0E (prd.md:7); PBD-CLM-A1M4JA0SDH9Z (prd.md:9); PBD-CLM-MDMDGW9T77YW (prd.md:10); PBD-CLM-TC13AWGDPTQE (prd.md:12)

### [feature] Empréstimo e renovação `PBD-FEAT-W0R8AHXMN0H5`

Capacidade: Emprestar, renovar e consultar empréstimos no balcão.

Trace: PBD-CLM-ZRJ6KTHDRJV2 (prd.md:4); PBD-CLM-9V10DTS88H75 (prd.md:5); PBD-CLM-JE2VYFG3AKMN (prd.md:6); PBD-CLM-1WZSH049VK0E (prd.md:7)

#### [story] Emprestar livros no balcão `PBD-STORY-77EJS956XZZ5`

Eu como leitor, gostaria que o sistema registrasse o empréstimo com a data de devolução, para levar os livros para casa.

**Critérios de aceite**

- **CA-01** um leitor com 3 empréstimos ativos, ele tenta emprestar outro livro: o empréstimo é recusado
- **CA-02** um empréstimo registrado hoje, o sistema calcula a devolução: a devolução fica em 14 dias

Trace: PBD-CLM-ZRJ6KTHDRJV2 (prd.md:4); PBD-CLM-9V10DTS88H75 (prd.md:5)

##### [task] Validar o limite de empréstimos ativos `PBD-TASK-4BA1PBR0AJPW`

Objetivo: Recusar um quarto empréstimo ativo.
Verificação: Teste com leitor que já tem 3 empréstimos.

Trace: PBD-CLM-ZRJ6KTHDRJV2 (prd.md:4)

##### [task] Registrar o empréstimo com devolução em 14 dias `PBD-TASK-ETX4GRS23CZ2`

Objetivo: Calcular a data de devolução.
Verificação: Teste da data calculada.

Trace: PBD-CLM-9V10DTS88H75 (prd.md:5)

#### [story] Renovar um empréstimo `PBD-STORY-NE63V3TNDF92`

Eu como leitor, gostaria que o sistema renovasse meu empréstimo uma vez, para ficar mais tempo com o livro.

**Critérios de aceite**

- **CA-01** um empréstimo sem reserva e sem renovação, o leitor pede a renovação: o empréstimo é renovado
- **CA-02** um empréstimo já renovado, o leitor pede outra renovação: a renovação é recusada

Trace: PBD-CLM-JE2VYFG3AKMN (prd.md:6)

##### [task] Renovar uma vez quando não houver reserva `PBD-TASK-1EXDYH9E2QCR`

Objetivo: Permitir uma renovação e recusar livro reservado.
Verificação: Testes de segunda renovação e de livro reservado.

Trace: PBD-CLM-JE2VYFG3AKMN (prd.md:6)

#### [story] Ver meus empréstimos `PBD-STORY-0JQR1WZ71DDF`

Eu como leitor, gostaria que o sistema mostrasse meus empréstimos e as datas, para devolver no prazo.

**Critérios de aceite**

- **CA-01** A lista mostra cada livro emprestado com sua data de devolução. → livros e datas listados

Trace: PBD-CLM-1WZSH049VK0E (prd.md:7)

##### [task] Listar empréstimos com as datas de devolução `PBD-TASK-8DW28H9W4SKE`

Objetivo: Consultar empréstimos ativos do leitor.
Verificação: Teste com dois empréstimos ativos.

Trace: PBD-CLM-1WZSH049VK0E (prd.md:7)

### [feature] Quiosque de autoatendimento `PBD-FEAT-ZFQ0RBY7T7YV`

Capacidade: Emprestar sem atendente, lendo o cartão do leitor.

Trace: PBD-CLM-A1M4JA0SDH9Z (prd.md:9); PBD-CLM-MDMDGW9T77YW (prd.md:10)

#### [story] Emprestar pelo quiosque `PBD-STORY-E02QS0YHRJRX`

Eu como leitor, gostaria que o quiosque registrasse o empréstimo ao ler meu cartão, para emprestar sem esperar atendimento.

**Critérios de aceite**

- **CA-01** um cartão de leitor válido no quiosque, o cartão é lido: o empréstimo é registrado para o leitor

Trace: PBD-CLM-A1M4JA0SDH9Z (prd.md:9); PBD-CLM-MDMDGW9T77YW (prd.md:10)

##### [task] Integrar o driver do leitor de cartões `PBD-TASK-YD45MEEVAN0T`

Objetivo: Ler o cartão pelo driver do modelo escolhido.
Verificação: Teste com o leitor físico escolhido.

Trace: PBD-CLM-MDMDGW9T77YW (prd.md:10)

##### [task] Fluxo do quiosque com leitura de cartão simulada `PBD-TASK-X8JR278E28MN`

Objetivo: Construir o fluxo sobre um contrato simulado do leitor.
Verificação: Teste do fluxo com o simulador de cartão.

Trace: PBD-CLM-A1M4JA0SDH9Z (prd.md:9)

##### [spike] Comparar os modelos candidatos de leitor de cartões `PBD-SPIKE-2DSYHYJF8VBJ`

Pergunta a responder: Quais modelos atendem ao quiosque e com que protocolo?
Decisão esperada: Recomendação para a escolha do modelo.

Trace: PBD-CLM-MDMDGW9T77YW (prd.md:10)

### [feature] Avisos de vencimento `PBD-FEAT-NP52TAT44GV6`

Capacidade: Avisar o leitor antes do vencimento.

Trace: PBD-CLM-TC13AWGDPTQE (prd.md:12)

#### [story] Receber aviso antes do vencimento `PBD-STORY-H53AYWABTG5M`

Eu como leitor, gostaria que o sistema me avisasse antes do vencimento, para não atrasar a devolução.

**Critérios de aceite**

- **CA-01** O aviso chega antes do vencimento com a antecedência definida. → aviso enviado antes do vencimento

Trace: PBD-CLM-TC13AWGDPTQE (prd.md:12)

##### [task] Agendar o aviso de vencimento `PBD-TASK-BGRHZNAGV9HQ`

Objetivo: Agendar o aviso com antecedência parametrizada.
Verificação: Teste do agendamento com antecedência configurada.

Trace: PBD-CLM-TC13AWGDPTQE (prd.md:12)

## Questions

- Qual modelo de leitor de cartões o quiosque usará? — Sem o modelo, o driver não pode ser integrado.
- Quanto tempo antes do vencimento o aviso deve chegar? — Define a antecedência do aviso.
