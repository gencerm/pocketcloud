"""pocketcloud - a tiny Nextcloud-flavored file service (CENG 555 term project)."""
import os
import secrets
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.templating import Jinja2Templates

# --- Configuration comes from environment variables (12-factor style) ---
DATA_DIR = Path(os.getenv("PC_DATA_DIR", "./data"))
PC_USER = os.getenv("PC_USER", "admin")
PC_PASSWORD = os.getenv("PC_PASSWORD", "change-me")
APP_VERSION = os.getenv("PC_VERSION", "v1")

DATA_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="pocketcloud", version=APP_VERSION)
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
security = HTTPBasic()


def check_user(creds: HTTPBasicCredentials = Depends(security)) -> str:
    """HTTP Basic auth. compare_digest avoids timing attacks."""
    ok_user = secrets.compare_digest(creds.username, PC_USER)
    ok_pass = secrets.compare_digest(creds.password, PC_PASSWORD)
    if not (ok_user and ok_pass):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            headers={"WWW-Authenticate": "Basic"},
        )
    return creds.username


def safe_path(name: str) -> Path:
    """Keep only the file name, so '../../etc/passwd' cannot escape DATA_DIR."""
    clean = Path(name).name
    if not clean or clean.startswith("."):
        raise HTTPException(status_code=400, detail="invalid file name")
    return DATA_DIR / clean


def list_files() -> list[dict]:
    return [
        {"name": p.name, "size": p.stat().st_size}
        for p in sorted(DATA_DIR.iterdir())
        if p.is_file()
    ]


@app.get("/healthz")
def healthz():
    """No auth: Kubernetes liveness/readiness probes call this."""
    return {"status": "ok", "version": APP_VERSION}


@app.get("/", response_class=HTMLResponse)
def index(request: Request, user: str = Depends(check_user)):
    return templates.TemplateResponse(
        request, "index.html",
        {"files": list_files(), "user": user, "version": APP_VERSION,
         "pod": os.getenv("HOSTNAME", "local")},
    )


@app.get("/api/files")
def api_list(user: str = Depends(check_user)):
    return list_files()


@app.post("/api/files")
async def api_upload(file: UploadFile, request: Request, user: str = Depends(check_user)):
    target = safe_path(file.filename or "")
    with target.open("wb") as out:
        while chunk := await file.read(1024 * 1024):
            out.write(chunk)
    # Browser form -> go back to the page; curl/API -> JSON
    if "text/html" in request.headers.get("accept", ""):
        return RedirectResponse("/", status_code=303)
    return {"uploaded": target.name, "size": target.stat().st_size}


@app.get("/api/files/{name}")
def api_download(name: str, user: str = Depends(check_user)):
    target = safe_path(name)
    if not target.is_file():
        raise HTTPException(status_code=404, detail="not found")
    return FileResponse(target, filename=target.name)


@app.delete("/api/files/{name}")
def api_delete(name: str, user: str = Depends(check_user)):
    target = safe_path(name)
    if not target.is_file():
        raise HTTPException(status_code=404, detail="not found")
    target.unlink()
    return {"deleted": target.name}
