# Horta comunitária

Run `PBD-RUN-BEKZAPJJ07HD` · backlog digest `sha256:edfadf24ba1790b10883cd982655fb05605bee1367506c9907af35da2b9b09b3`

> Synthetic content.

## [epic] Reserva de canteiros `PBD-EPIC-7GSWTZVHNNFT`

Objetivo: Organizar o uso dos canteiros por temporada.
Fora do escopo
Pagamentos

Trace: PBD-CLM-6TPTQV6NJ8D6 (prd.md:4); PBD-CLM-Z286PSXSCFFG (prd.md:5); PBD-CLM-J2DFF9G6P3RQ (prd.md:6)

### [feature] Reservar canteiro por temporada `PBD-FEAT-ANR1ZGRAR72T`

Capacidade: Membros reservam canteiros livres.

Trace: PBD-CLM-6TPTQV6NJ8D6 (prd.md:4); PBD-CLM-Z286PSXSCFFG (prd.md:5); PBD-CLM-J2DFF9G6P3RQ (prd.md:6); PBD-CLM-B5CA69FHCV75 (adr-001.md:2)

#### [story] Reservar um canteiro livre `PBD-STORY-9RAZ399E60H1`

Eu como membro, gostaria que o sistema reservasse um canteiro livre, para cultivar durante a temporada.

**Critérios de aceite**

- **CA-01** um canteiro livre na temporada, o membro solicita a reserva: a reserva é registrada
- **CA-02** um canteiro já reservado na temporada, outro membro solicita a reserva: nenhuma nova reserva é criada
- **CA-03** Uma reserva válida é confirmada automaticamente. → reserva confirmada sem aprovação manual

Trace: PBD-CLM-6TPTQV6NJ8D6 (prd.md:4); PBD-CLM-Z286PSXSCFFG (prd.md:5); PBD-CLM-B5CA69FHCV75 (adr-001.md:2)

##### [task] Implementar verificação de disponibilidade `PBD-TASK-GV4BXE5XKFZP`

Objetivo: Validar se o canteiro está livre.
Verificação: Teste com canteiro ocupado.

Trace: PBD-CLM-Z286PSXSCFFG (prd.md:5)

#### [story] Consultar minhas reservas `PBD-STORY-VQ1FBE7TY5GS`

Eu como membro, gostaria que ver minhas reservas, para acompanhar a temporada.

**Critérios de aceite**

- **CA-01** A reserva registrada aparece em Minhas reservas. → reserva listada

Trace: PBD-CLM-J2DFF9G6P3RQ (prd.md:6)

## Questions

- Por quanto tempo uma temporada dura? — Limites da reserva.
