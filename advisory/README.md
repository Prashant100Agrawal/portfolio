# Ledger | Financial audit & advisory demo

Review an equipment subsidy case from the source clause to a client follow-up. All eight applicants and both policy pages are fictional. No external API is needed for the walkthrough.

## Three-minute walkthrough

1. On Overview, check the register and export the review CSV. Amounts include indicative estimates for incomplete files.
2. In Policy analysis, open the rate and cap passage. In Ask a question, select “What is the subsidy rate?” and “Which documents are required?” Compare the quotes with Workshop.pdf pages 1 and 2. Ask “Bitcoin forecast” to show the insufficient evidence response.
3. Open Eligibility and choose Aranya Tools. INR 2 crore at 15% gives INR 30 lakh. Payment proof is missing. Open the draft and switch to WhatsApp. Neither channel sends anything.
4. Go back to Eligibility. Set spend to 30000000 and tick Payment proof. The uncapped result is INR 45 lakh, the estimate stops at INR 40 lakh and a human must review it. Change sector to Services to see the exclusion.
5. Under Documents, try cases.xlsx or cases.csv. Use the exact headers, positive or zero whole rupees, Manufacturing or Services, and Yes/No evidence flags. Only the first worksheet is read. A different text PDF changes Q&A only. **The calculator always uses the fictional VF-01 policy.**

## Local setup

Windows with uv installed: double-click Launch.cmd. Alternatively run these commands from the advisory folder with Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.address 127.0.0.1
python -m pytest -q
```

For Docker, build from this directory with `docker build -t ledger-demo .` and run `docker run --rm -p 127.0.0.1:8501:8501 ledger-demo`. Visit http://127.0.0.1:8501. Optional FastAPI interface: `python -m uvicorn api:app --host 127.0.0.1`, then open http://127.0.0.1:8000/docs. POST /review takes a sector, investment_inr and three proof booleans in registration, invoices, payment order. POST /ask accepts a question query parameter and optional PDF. POST /register accepts a register file.

## Design and limits

Streamlit and FastAPI call the same Python engine independently. SQLite validates a temporary register. A LangGraph workflow retrieves LangChain passages and builds a response. The UI uses an ephemeral Chroma index with local hashed term vectors, then checks token overlap. The API scans passages directly. This is lexical retrieval, not semantic embedding search. Rephrase using exact policy terms if needed. Each question is standalone. The latest scenario feeds a draft without changing dashboard totals. Session reset clears the UI. Restart the process to clear in-memory indexes.

Optional AI: set ANTHROPIC_API_KEY and ANTHROPIC_MODEL or OPENAI_API_KEY and OPENAI_MODEL in the local process environment before startup. Use an available model ID. Choose the provider and explicitly consent before sending a question and the retrieved excerpts. Costs may apply. Never put secrets in the repo. The page check verifies reference numbers only, not factual correctness. Review original wording. The calculator and drafts never depend on model output.

Local demonstration only. Use trusted synthetic inputs. No OCR, authentication, durable audit trail, messaging integration, real eligibility determination or automatic submissions. Do not expose the server publicly or use live client data. make_samples.py rebuilds the sample PDF and workbook.
