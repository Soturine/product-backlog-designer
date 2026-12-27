# Horta comunitária

Run `PBD-RUN-2VHFZ9AKDP9A` · backlog digest `sha256:3f1ffb6126b8c55ae2e371cec8fad64e2737f4d3d88dcb403f97d54c5d4446fb`

> Synthetic content.

## [epic] Reserva de canteiros `PBD-EPIC-1B7RDR6B0MYK`

Objetivo: Organizar o uso dos canteiros por temporada.
Fora do escopo
Pagamentos

Trace: PBD-CLM-YWCHDCN9MH17 (prd.md:4); PBD-CLM-5Q4BCE3N0WAH (prd.md:5); PBD-CLM-2FV38QM11ZTN (prd.md:6)

### [feature] Reservar canteiro por temporada `PBD-FEAT-8BJBWS0Q080V`

Capacidade: Membros reservam canteiros livres.

Trace: PBD-CLM-YWCHDCN9MH17 (prd.md:4); PBD-CLM-5Q4BCE3N0WAH (prd.md:5); PBD-CLM-2FV38QM11ZTN (prd.md:6); PBD-CLM-KYVR4CZQQJ69 (adr-001.md:2)

#### [story] Reservar um canteiro livre `PBD-STORY-9QS0MWNSXHVM`

Eu como membro, gostaria que o sistema reservasse um canteiro livre, para cultivar durante a temporada.

**Critérios de aceite**

- **CA-01** um canteiro livre na temporada, o membro solicita a reserva: a reserva é registrada
- **CA-02** um canteiro já reservado na temporada, outro membro solicita a reserva: nenhuma nova reserva é criada
- **CA-03** Uma reserva válida é confirmada automaticamente. → reserva confirmada sem aprovação manual

Trace: PBD-CLM-YWCHDCN9MH17 (prd.md:4); PBD-CLM-5Q4BCE3N0WAH (prd.md:5); PBD-CLM-KYVR4CZQQJ69 (adr-001.md:2)

##### [task] Implementar verificação de disponibilidade `PBD-TASK-B72KVNB5X9T2`

Objetivo: Validar se o canteiro está livre.
Verificação: Teste com canteiro ocupado.

Trace: PBD-CLM-5Q4BCE3N0WAH (prd.md:5)

#### [story] Consultar minhas reservas `PBD-STORY-BQ5YDEDMQRY2`

Eu como membro, gostaria que ver minhas reservas, para acompanhar a temporada.

**Critérios de aceite**

- **CA-01** A reserva registrada aparece em Minhas reservas. → reserva listada

Trace: PBD-CLM-2FV38QM11ZTN (prd.md:6)

## Questions

- Por quanto tempo uma temporada dura? — Limites da reserva.
