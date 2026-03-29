# CEREBRO API

CEREBRO is the intelligence layer of a business brain system. It handles reasoning, founder alignment, and strategic decisions. It is not a generic AI writer.

This repo contains the backend API only.

## Setup

### Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment

```bash
cp .env.example .env
# Edit .env with your local database credentials
```

### Run the API

```bash
uvicorn app.main:app --reload
```

## Health check

```
GET http://localhost:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "service": "cerebro-api"
}
```
