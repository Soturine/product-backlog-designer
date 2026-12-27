# Horta comunitária

Run `PBD-RUN-MY92343EEQTH` · backlog digest `sha256:2bc864b52c82816f22c5f0a8b750b49dfd397c58cc2283d31634e2d094e54070`

> Synthetic content.

## [epic] Reserva de canteiros `PBD-EPIC-0K40YRJHH71M`

Objetivo: Organizar o uso dos canteiros por temporada.
Fora do escopo
Pagamentos

Trace: PBD-CLM-WH7BC0TZEV65 (prd.md:4); PBD-CLM-NQJVJ0WZZ5SM (prd.md:5); PBD-CLM-552DFR4D4H5Q (prd.md:6)

### [feature] Reservar canteiro por temporada `PBD-FEAT-YB9XAXYG15QH`

Capacidade: Membros reservam canteiros livres.

Trace: PBD-CLM-WH7BC0TZEV65 (prd.md:4); PBD-CLM-NQJVJ0WZZ5SM (prd.md:5); PBD-CLM-552DFR4D4H5Q (prd.md:6); PBD-CLM-5VEHT99ENF86 (adr-001.md:2)

#### [story] Reservar um canteiro livre `PBD-STORY-0WWNQZ0YCFN4`

Eu como membro, gostaria que o sistema reservasse um canteiro livre, para cultivar durante a temporada.

**Critérios de aceite**

- **CA-01** um canteiro livre na temporada, o membro solicita a reserva: a reserva é registrada
- **CA-02** um canteiro já reservado na temporada, outro membro solicita a reserva: nenhuma nova reserva é criada
- **CA-03** Uma reserva válida é confirmada automaticamente. → reserva confirmada sem aprovação manual

Trace: PBD-CLM-WH7BC0TZEV65 (prd.md:4); PBD-CLM-NQJVJ0WZZ5SM (prd.md:5); PBD-CLM-5VEHT99ENF86 (adr-001.md:2)

##### [task] Implementar verificação de disponibilidade `PBD-TASK-77CKVX30K3KY`

Objetivo: Validar se o canteiro está livre.
Verificação: Teste com canteiro ocupado.

Trace: PBD-CLM-NQJVJ0WZZ5SM (prd.md:5)

#### [story] Consultar minhas reservas `PBD-STORY-Z1DVRQ20VAXF`

Eu como membro, gostaria que ver minhas reservas, para acompanhar a temporada.

**Critérios de aceite**

- **CA-01** A reserva registrada aparece em Minhas reservas. → reserva listada

Trace: PBD-CLM-552DFR4D4H5Q (prd.md:6)

## Questions

- Por quanto tempo uma temporada dura? — Limites da reserva.
