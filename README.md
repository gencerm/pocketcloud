# pocketcloud
A tiny self-hosted file service (upload / list / download / delete), built for CENG 555 Cloud Computing.
Runs locally, on minikube, and on Google Kubernetes Engine (GKE).

## Run locally
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PC_PASSWORD=yourpass uvicorn app.main:app --port 8000
```

Then open http://localhost:8000 and log in with `admin` / `yourpass`.

## Configuration
| Variable | Default | Meaning |
|---|---|---|
| PC_DATA_DIR | ./data | where files are stored |
| PC_USER | admin | login user |
| PC_PASSWORD | change-me | login password |
| PC_VERSION | v1 | shown in page footer |

## API
Every endpoint except `/healthz` needs a username and password (HTTP Basic auth).
With `curl`, pass them with `-u user:password`.

| Method | Path | What it does |
|---|---|---|
| GET | `/` | Web page: upload, list, download and delete files |
| GET | `/api/files` | List all files (name and size) as JSON |
| POST | `/api/files` | Upload a file (form field name: `file`) |
| GET | `/api/files/{name}` | Download a file |
| DELETE | `/api/files/{name}` | Delete a file |
| GET | `/healthz` | Health check for Kubernetes, no login needed |

### Examples
```bash
# Upload
curl -u admin:yourpass -F "file=@notes.txt" http://localhost:8000/api/files

# List
curl -u admin:yourpass http://localhost:8000/api/files

# Download
curl -u admin:yourpass -O http://localhost:8000/api/files/notes.txt

# Delete
curl -u admin:yourpass -X DELETE http://localhost:8000/api/files/notes.txt

# Health check
curl http://localhost:8000/healthz
```

Uploading a file with the same name replaces the old one.

## Authorship
I wrote the backend myself: the FastAPI service in `app/main.py`
(authentication, file storage, the API and the health check).

For the frontend, I used Claude, an AI assistant by Anthropic. The web page in
`app/templates/index.html` (layout, styling and the browser-side JavaScript)
was built with its help, following my design brief.