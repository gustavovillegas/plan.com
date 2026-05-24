# 02 — Layered architecture for the data lake

Place your layer specification, diagrams, and worked-example trace here.

Suggested artefacts:

- `layers.md` — for each layer: purpose, shape, granularity, schema strategy, retention, read/write boundaries, downstream guarantees
- `architecture.png` (or `.drawio`) — visual of the layered architecture and data flow
- `worked_example.md` — pick a specific CDR record from the seed data by (`file_date`, `record_id`) and trace it from `data/incoming/` to its appearance in (or rejection from) the consumption layer. Choose a record that exercises something interesting (DQ failure, unmatched MSISDN, roaming, late arrival). Report the actual values the record takes at each layer.

Address at least one open prompt (late-arriving CDR file or retroactive tariff change).
