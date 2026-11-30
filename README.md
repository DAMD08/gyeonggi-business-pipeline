# Gyeonggi Business Pipeline

Pipeline for monthly snapshots of the Korean small-business registry (data.go.kr, Gyeonggi province). It ingests a raw CSV, stages it in SQLite, runs data-quality checks and exports the result to a Power BI dashboard.

The data is not included. Download it from data.go.kr.

## Architecture

```mermaid
flowchart LR
    A[CSV snapshot] --> B[ingest: atomic copy to data/raw]
    B --> C[checks: duplicates, schema]
    C --> D[stage: SQLite data/stores.db]
    D --> E[checks: volume, nulls, freshness]
    D --> F[export: data/export/stores.csv]
    F --> G[Power BI dashboard]
```

## What it does

- **Ingest:** copies the snapshot atomically to `data/raw/gyeonggi_YYYYMM.csv`. The file name must end with `_YYYYMM.csv`.
- **Stage:** loads 12 columns by position into the `stores` table, splits `city` and `district`, with primary key `(store_id, snapshot)`. Reloading the same snapshot is idempotent (672,680 rows, 31 cities).
- **Checks:** duplicate rows, schema, volume, null rate and freshness. Any failure stops the pipeline with a clear error.
- **Export:** streams the table to a UTF-8 CSV (with BOM) for Power BI.

## How to run

Local (Python 3.14, virtual environment active):

```bash
pip install -r requirements.txt
python -m src.pipeline path/to/gyeonggi_202606.csv --allow-stale
python -m src.export
pytest
```

`--allow-stale` skips the freshness failure for old snapshots.

Docker Compose (put the CSV under `data/`; `data/` is mounted as a volume, so the image stays small):

```bash
docker compose build
docker compose run --rm pipeline data/raw/gyeonggi_202606.csv --allow-stale
```

Example output:

```
File /app/data/raw/gyeonggi_202606.csv already exists. Using existing file.
staged 672680 rows to /app/data/stores.db
Warning: Latest snapshot 202606 is older than 2 months.. Continuing because --allow-stale is set.
Pipeline ok for snapshot 202606.
```

Files created by the container belong to your user (`HOST_UID` and `HOST_GID`, default 1000).

## Dashboard

First version, built in Power BI from the exported CSV. It answers four questions: stores per city, category hierarchy, share of each category per city, and top districts with a map.

![Dashboard](docs/dashboard.png)

## Tests and CI

`pytest` runs 6 unit tests on the checks. GitHub Actions runs them on every push and pull request.

## Known limitations

- The volume threshold (500,000 rows) is provisional.
- The duplicate check detects fully identical rows, not repeated `store_id` with different content.
- CI runs unit tests only, not the full pipeline.
- The dashboard is a first version.

## License

MIT