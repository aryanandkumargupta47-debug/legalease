from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel, Field
import core

app = FastAPI(title="LegalEase API")

class Applicant(BaseModel):
    kind: Literal["food", "retail", "service", "online"]
    age: int = Field(ge=1, le=100)
    turnover_lakh: float = Field(ge=0)
    workers: int = Field(ge=0)
    has_premises_proof: bool
    osh: bool = False

class Query(BaseModel):
    question: str = Field(min_length=1, max_length=600)
    lang: Literal["en", "kn"] = "en"

@app.post("/assess")
def assess(a: Applicant):
    status, permits = core.assess(**a.model_dump())
    return {"status": status, "permits": permits}

@app.post("/search")
def search(q: Query):  # offline only, so a public API cannot spend your AI quota
    return {"answer": core.offline_answer(q.question, q.lang)}
