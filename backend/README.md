# Turbit Task Backend

## Quick start

1. Start MongoDB

```bash
docker compose up -d
```

Default root user is `root` with password `example`. Mongo listens on 27017.

2. Create a Python venv and install deps

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

3. Load sample data from jsonplaceholder

```bash
python etl_jsonplaceholder.py
```

4. Load turbine CSVs

```bash
# local paths or URLs are supported
python load_turbines.py --files path/to/turbine1.csv path/to/turbine2.csv
# or with explicit turbine id
python load_turbines.py --files https://example/file1.csv --turbine T1
```

5. Run API for dev

```bash
bash run.sh
# or python -m uvicorn app:app --reload
```

## Endpoints

- GET `/health`
- GET `/stats/posts-per-user`
- GET `/stats/comments-per-post`
- GET `/turbines?tid=T1&date_from=2024-01-01T00:00:00Z&date_to=2024-12-31T23:59:59Z&limit=2000`
