# Plan.com Database Architect Assessment

The candidate-facing brief is in:

- `ASSESSMENT_BRIEF.md`

## Quick setup

### macOS / Linux

```bash
# full default setup (MySQL on host port 3306)
make setup

# if you need a clean reseed without manually tearing down
make setup-fresh

# if port 3306 is already in use
make setup-alt-port
```

### Windows (PowerShell)

```powershell
docker compose up -d --wait
uv sync
if (!(Test-Path .env)) { Copy-Item .env.example .env }
$lines = Get-Content .env | Where-Object { $_ -notmatch '^DB_PORT=' -and $_ -notmatch '^CDR_DEFAULT_START_DATE=' }
$lines += 'DB_PORT=3306'
$lines += 'CDR_DEFAULT_START_DATE=2026-04-01'
Set-Content -Path .env -Value $lines
uv run init-database
```

If `3306` is occupied:

```powershell
docker compose -f docker-compose.yml -f docker-compose.override.example.yml up -d --wait
$lines = Get-Content .env | Where-Object { $_ -notmatch '^DB_PORT=' -and $_ -notmatch '^CDR_DEFAULT_START_DATE=' }
$lines += 'DB_PORT=3307'
$lines += 'CDR_DEFAULT_START_DATE=2026-04-01'
Set-Content -Path .env -Value $lines
uv run init-database
```

## Notes

- MySQL is provided as source OLTP and optional execution engine.
- Seed defaults are tuned for realism without being too heavy:
  - start date: `2026-04-01`
  - initial CDR generation: 14 days x 8,000 records/day
- Use `uv run simulate-cdr-drop` for additional incremental CDR files.
