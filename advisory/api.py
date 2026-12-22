from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, Field
from typing import Literal
from engine import screen, agent, SAMPLE, pages, read_cases, draft

app = FastAPI(title="Ledger | Advisory demo")


class Case(BaseModel):
    sector: Literal["Manufacturing", "Services"]
    investment_inr: int = Field(ge=0, le=10**12, strict=True)
    proof: tuple[bool, bool, bool]
    client: str = Field(default="Demo", max_length=70, pattern=r"^[\w][\w &().-]*$")
    channel: Literal["Email", "WhatsApp"] = "Email"


@app.post("/review")
def review(case: Case):
    result = screen(case.sector, case.investment_inr, case.proof)
    return dict(
        scheme="Fictional VF-01",
        **result,
        draft=draft(case.client, result, case.channel),
    )


@app.post("/register")
def register(file: UploadFile):
    try:
        return read_cases(
            file.file.read(2000001), file.filename.rsplit(".", 1)[-1].lower()
        )
    except Exception:
        raise HTTPException(422, "Use the CSV or XLSX template.")


@app.post("/ask")
def ask(question: str = "", file: UploadFile | None = None):
    if not 1 <= len(question) <= 600:
        raise HTTPException(422, "Provide a short question.")
    try:
        docs = pages(file.file.read(5000001) if file else SAMPLE)
    except Exception:
        raise HTTPException(422, "Provide a readable PDF.")
    result = agent.invoke(dict(question=question, docs=docs, provider="Offline"))
    return {k: result[k] for k in ("answer", "refs")}
