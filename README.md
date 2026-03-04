# Geo Address Book API

FastAPI app that stores addresses with coordinates (label, lat, lon) in SQLite. CRUD plus “list within X km of a point” using geopy. Docs at `/docs`.

## Run

**uv**

```bash
uv sync
uv run fastapi dev main.py
```

**pip**

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   macOS/Linux: source .venv/bin/activate
pip install -e .
fastapi dev main.py
```

App: http://localhost:8000 — Docs: http://localhost:8000/docs

## .env

- `DATABASE_URL` — default `sqlite:///./addresses.db`
- `LOG_LEVEL` — default `INFO`

## API

| Method | Path | Description |
|--------|------|-------------|
| POST | /addresses | Create (label, latitude, longitude) |
| GET | /addresses | List all, or nearby with ?latitude=&longitude=&distance_km= |
| GET | /addresses/{id} | Get one |
| PATCH | /addresses/{id} | Update (partial) |
| DELETE | /addresses/{id} | Delete |
