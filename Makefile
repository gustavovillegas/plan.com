.PHONY: help up up-alt-port seed seed-alt-port seed-fresh seed-alt-port-fresh setup setup-alt-port setup-fresh setup-alt-port-fresh drop marimo down

help:
	@echo "Available targets:"
	@echo "  make up             - Start MySQL on port 3306 and wait for healthcheck"
	@echo "  make up-alt-port    - Start MySQL on host port 3307 and wait for healthcheck"
	@echo "  make seed           - Copy .env (if missing), install deps, and seed DB/CDRs"
	@echo "  make seed-alt-port  - Copy .env (if missing), install deps, and seed with DB_PORT=3307"
	@echo "  make seed-fresh     - Recreate schema/data on port 3306 (idempotent rerun path)"
	@echo "  make seed-alt-port-fresh - Recreate schema/data on port 3307"
	@echo "  make setup          - Full default setup (up + seed)"
	@echo "  make setup-alt-port - Full setup with alternate host port (up-alt-port + seed-alt-port)"
	@echo "  make setup-fresh    - Full default setup with forced reseed"
	@echo "  make setup-alt-port-fresh - Full alt-port setup with forced reseed"
	@echo "  make drop           - Simulate continuous CDR drops"
	@echo "  make marimo         - Open EDA notebook in marimo editor"
	@echo "  make down           - Stop assessment containers"

up:
	docker compose up -d --wait

up-alt-port:
	docker compose -f docker-compose.yml -f docker-compose.override.example.yml up -d --wait

seed:
	@test -f .env || cp .env.example .env
	@echo "Setting DB_PORT=3306 in .env"
	@echo "Setting CDR_DEFAULT_START_DATE=2026-04-01 in .env"
	@uv run python -c "from pathlib import Path; p=Path('.env'); lines=p.read_text().splitlines(); lines=[l for l in lines if not l.startswith('DB_PORT=') and not l.startswith('CDR_DEFAULT_START_DATE=')]; lines.extend(['DB_PORT=3306','CDR_DEFAULT_START_DATE=2026-04-01']); p.write_text('\n'.join(lines)+'\n')"
	uv sync
	uv run init-database

seed-alt-port:
	@test -f .env || cp .env.example .env
	@echo "Setting DB_PORT=3307 in .env"
	@echo "Setting CDR_DEFAULT_START_DATE=2026-04-01 in .env"
	@uv run python -c "from pathlib import Path; p=Path('.env'); lines=p.read_text().splitlines(); lines=[l for l in lines if not l.startswith('DB_PORT=') and not l.startswith('CDR_DEFAULT_START_DATE=')]; lines.extend(['DB_PORT=3307','CDR_DEFAULT_START_DATE=2026-04-01']); p.write_text('\n'.join(lines)+'\n')"
	uv sync
	uv run init-database

seed-fresh:
	@test -f .env || cp .env.example .env
	@echo "Setting DB_PORT=3306 in .env"
	@echo "Setting CDR_DEFAULT_START_DATE=2026-04-01 in .env"
	@uv run python -c "from pathlib import Path; p=Path('.env'); lines=p.read_text().splitlines(); lines=[l for l in lines if not l.startswith('DB_PORT=') and not l.startswith('CDR_DEFAULT_START_DATE=')]; lines.extend(['DB_PORT=3306','CDR_DEFAULT_START_DATE=2026-04-01']); p.write_text('\n'.join(lines)+'\n')"
	uv sync
	uv run init-database --fresh

seed-alt-port-fresh:
	@test -f .env || cp .env.example .env
	@echo "Setting DB_PORT=3307 in .env"
	@echo "Setting CDR_DEFAULT_START_DATE=2026-04-01 in .env"
	@uv run python -c "from pathlib import Path; p=Path('.env'); lines=p.read_text().splitlines(); lines=[l for l in lines if not l.startswith('DB_PORT=') and not l.startswith('CDR_DEFAULT_START_DATE=')]; lines.extend(['DB_PORT=3307','CDR_DEFAULT_START_DATE=2026-04-01']); p.write_text('\n'.join(lines)+'\n')"
	uv sync
	uv run init-database --fresh

setup: up seed

setup-alt-port: up-alt-port seed-alt-port

setup-fresh: up seed-fresh

setup-alt-port-fresh: up-alt-port seed-alt-port-fresh

drop:
	uv run simulate-cdr-drop --interval 60 --records 5000

marimo:
	uv run marimo edit eda/scratchpad.py

down:
	docker compose down -v --remove-orphans
