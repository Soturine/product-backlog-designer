# Horta comunitária

Run `PBD-RUN-QCYF1MQFP2EP` · backlog digest `sha256:1de89e8c021db41644acfc050516673e62b5ac125acefa2788e37474d259dc98`

> Synthetic content.

## [epic] Reserva de canteiros `PBD-EPIC-F0GRW2KCSR35`

Objetivo: Organizar o uso dos canteiros por temporada.
Fora do escopo
Pagamentos

Trace: PBD-CLM-G7DKMPSK34SZ (prd.md:4); PBD-CLM-8NZGE83B5BYS (prd.md:5); PBD-CLM-ZAQWQQ3CYKSQ (prd.md:6)

### [feature] Reservar canteiro por temporada `PBD-FEAT-SYZWJ81SKHCP`

Capacidade: Membros reservam canteiros livres.

Trace: PBD-CLM-G7DKMPSK34SZ (prd.md:4); PBD-CLM-8NZGE83B5BYS (prd.md:5); PBD-CLM-ZAQWQQ3CYKSQ (prd.md:6); PBD-CLM-R59Q1PWH918C (adr-001.md:2)

#### [story] Reservar um canteiro livre `PBD-STORY-WMCR39YY6ZXE`

Eu como membro, gostaria que o sistema reservasse um canteiro livre, para cultivar durante a temporada.

**Critérios de aceite**

- **CA-01** um canteiro livre na temporada, o membro solicita a reserva: a reserva é registrada
- **CA-02** um canteiro já reservado na temporada, outro membro solicita a reserva: nenhuma nova reserva é criada
- **CA-03** Uma reserva válida é confirmada automaticamente. → reserva confirmada sem aprovação manual

Trace: PBD-CLM-G7DKMPSK34SZ (prd.md:4); PBD-CLM-8NZGE83B5BYS (prd.md:5); PBD-CLM-R59Q1PWH918C (adr-001.md:2)

##### [task] Implementar verificação de disponibilidade `PBD-TASK-TG0VGGNF8X8F`

Objetivo: Validar se o canteiro está livre.
Verificação: Teste com canteiro ocupado.

Trace: PBD-CLM-8NZGE83B5BYS (prd.md:5)

#### [story] Consultar minhas reservas `PBD-STORY-HGVEVEB4HGZ4`

Eu como membro, gostaria que ver minhas reservas, para acompanhar a temporada.

**Critérios de aceite**

- **CA-01** A reserva registrada aparece em Minhas reservas. → reserva listada

Trace: PBD-CLM-ZAQWQQ3CYKSQ (prd.md:6)

## Questions

- Por quanto tempo uma temporada dura? — Limites da reserva.
