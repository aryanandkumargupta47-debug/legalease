import os, time, collections
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
import core

app = FastAPI(title="LegalEase", docs_url=None, redoc_url=None)
hits = collections.defaultdict(list)
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src https://fonts.gstatic.com; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'")

@app.middleware("http")
async def secure(req, call_next):
    r = await call_next(req)
    r.headers.update({"Content-Security-Policy": CSP, "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"})
    return r

def limit(req: Request, n=20):
    ip = (req.headers.get("x-forwarded-for") or req.client.host).split(",")[0].strip()
    now = time.time()
    h = [x for x in hits[ip] if now - x < 60]
    if len(h) >= n:
        raise HTTPException(429, "Too many requests. Please wait a minute.")
    hits[ip] = h + [now]

class Msg(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=1500)

class Chat(BaseModel):
    history: list[Msg] = Field(min_length=1, max_length=12)
    lang: Literal["en", "kn"] = "en"

class Applicant(BaseModel):
    kind: Literal["food", "retail", "service", "online"]
    age: int = Field(ge=1, le=100)
    turnover_lakh: float = Field(ge=0, le=1e6)
    workers: int = Field(ge=0, le=100000)
    has_premises_proof: bool
    osh: bool = False
    lang: Literal["en", "kn"] = "en"

@app.get("/")
def home():
    return FileResponse(Path(__file__).parent / "index.html")

@app.get("/api/health")
def health():
    return {"ai_key_set": bool(os.getenv("GEMINI_API_KEY", "").strip()), "last_error": core.LAST_ERR}

@app.get("/api/meta")
def meta():
    return {"lawyers": [{"name": n, "phone": p, "url": u} for n, p, u in core.LAWYERS]}

@app.post("/api/chat")
def chat(c: Chat, req: Request):
    limit(req)
    if c.history[-1].role != "user":
        raise HTTPException(400, "Last message must be from the user")
    return {"answer": core.answer([m.model_dump() for m in c.history], c.lang)}

@app.post("/api/assess")
def assess(a: Applicant, req: Request):
    limit(req, 30)
    status, res = core.assess(a.kind, a.age, a.turnover_lakh, a.workers, a.has_premises_proof, a.osh)
    L = a.lang
    items = [{"state": s, "name": core.PERMITS[k]["name"][L], "steps": core.PERMITS[k]["steps"][L],
              "docs": core.PERMITS[k]["docs"][L], "url": core.PERMITS[k]["url"]} for k, s in res.items()]
    items.sort(key=lambda i: {"needed": 0, "check": 1, "no": 2}[i["state"]])
    return {"status": status, "items": items}
