import pytest
from engine import *
from fastapi.testclient import TestClient
from api import app

client = TestClient(app)


@pytest.mark.parametrize(
    "sector,amount,total",
    [
        ("Services", 20000000, 0),
        ("Manufacturing", 9999999, 0),
        ("Manufacturing", 10000000, 1500000),
        ("Manufacturing", 20000000, 3000000),
        ("Manufacturing", 45000000, 4000000),
    ],
)
def test_rules(sector, amount, total):
    assert screen(sector, amount, [True] * 3)["estimate"] == total


def test_missing():
    r = screen("Manufacturing", 20000000, [True, True, False])
    assert r["status"] == "Missing evidence"
    for ch in ["Email", "WhatsApp"]:
        assert "payment proof" in draft("ABC", r, ch)


def test_register():
    data = (ROOT / "cases.csv").read_bytes()
    rows = read_cases(data, "csv")
    assert (
        rows == read_cases((ROOT / "cases.xlsx").read_bytes(), "xlsx")
        and len(rows) == 8
    )
    with pytest.raises(ValueError):
        read_cases(data + b"\n" + data.splitlines()[1], "csv")
    with pytest.raises(ValueError):
        read_cases(data.replace(b"20000000", b"-1"), "csv")
    assert (
        client.post("/register", files={"file": ("cases.csv", data)}).status_code == 200
    )


def test_sources():
    docs = pages(SAMPLE)
    c, idx = index_docs(docs)
    try:
        for q, p in [
            ("What is the subsidy rate?", 1),
            ("Which documents are required?", 2),
            ("Who must review?", 2),
            ("What is the maximum subsidy?", 1),
        ]:
            assert (
                agent.invoke(dict(docs=docs, question=q, index=idx))["refs"][0]["page"]
                == p
            )
        assert not agent.invoke(
            dict(docs=docs, question="Bitcoin exchange forecast", index=idx)
        )["refs"]
    finally:
        c.delete_collection(idx.name)


def test_api():
    assert (
        client.post("/ask", params={"question": "required documents"}).json()["refs"][
            0
        ]["page"]
        == 2
    )
    assert (
        client.post(
            "/review",
            json=dict(
                sector="Manufacturing",
                investment_inr=20000000,
                proof=[True, True, False],
            ),
        ).json()["estimate"]
        == 3000000
    )
    assert client.post("/review", json={}).status_code == 422


def test_ui():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=90).run()
    assert not at.exception and at.metric[0].value == "8"
    for section in [
        "Documents",
        "Policy analysis",
        "Ask a question",
        "Eligibility",
        "Client drafts",
    ]:
        at.sidebar.radio[0].set_value(section).run()
        assert not at.exception
        if section == "Ask a question":
            next(
                b for b in at.button if "documents are required" in b.label
            ).click().run()
            assert "payment proof" in at.session_state["history"][0][3][0]["text"]
        if section == "Eligibility":
            assert at.metric[0].value == "₹30,00,000"
        if section == "Client drafts":
            assert "payment proof" in at.text_area[0].value
