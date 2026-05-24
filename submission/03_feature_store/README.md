# 03 — Feature store specification

Suggested artefacts:

- `feature_catalogue.md` — features grouped by use case; per feature: name, definition, owner, refresh cadence, grain, source, point-in-time considerations
- `schema.sql` (or `.dbml`) — physical schema for offline + online stores (or a justified single-store design)
- `retrieval.md` — how training jobs get point-in-time-correct features and how online inference gets latest features within SLA
- `divergence_case.md` — one feature where batch and real-time definitions may diverge, and how your design handles that
