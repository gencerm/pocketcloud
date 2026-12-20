# pocketcloud
A tiny self-hosted file service (upload / list / download / delete), built for CENG 555 Cloud Computing.
Runs locally, on minikube, and on Google Kubernetes Engine (GKE).

## Run locally
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PC_PASSWORD=yourpass uvicorn app.main:app --port 8000

## Configuration
| Variable | Default | Meaning |
|---|---|---|
| PC_DATA_DIR | ./data | where files are stored |
| PC_USER | admin | login user |
| PC_PASSWORD | change-me | login password |
| PC_VERSION | v1 | shown in page footer |

## API
...