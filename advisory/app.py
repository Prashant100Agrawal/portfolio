import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from engine import (
    ROOT,
    SAMPLE,
    read_cases,
    screen,
    money,
    draft,
    pages,
    index_docs,
    agent,
    LABELS,
    LIMIT,
)
import hashlib, os, re

st.set_page_config(
    page_title="Ledger | Advisory workspace", page_icon="◈", layout="wide"
)
st.markdown(
    """<style>
.stApp{background:#f6f8f9;color:#142f3c}
.block-container{max-width:1350px;padding-top:3.8rem}
[data-testid=stSidebar]{background:#102e39}
[data-testid=stSidebar] h2,[data-testid=stSidebar] p,[data-testid=stSidebar] label{color:#eef7f5!important}
[data-testid=stSidebar] hr{border-color:#39545c}
[data-testid=stSidebar] [role=radiogroup] label{padding:9px 6px}
h1,h2,h3{color:#123441;letter-spacing:-.035em}
[data-testid=stMetric], [data-testid=stVerticalBlockBorderWrapper]{background:white;border-radius:15px;border:1px solid #dce6e8;padding:16px}
[data-testid=stMetricValue]{font-weight:650;color:#0c675e}
.kicker{font-size:11px;letter-spacing:.16em;font-weight:750;color:#087769}
[data-testid=stSidebar] .kicker{color:#80dac3}
</style>""",
    unsafe_allow_html=True,
)
state = st.session_state
nav = [
    "Overview",
    "Documents",
    "Policy analysis",
    "Ask a question",
    "Eligibility",
    "Client drafts",
]


def go_to(n):
    state.section = nav[n]


def jump(text, n):
    st.button(text, on_click=go_to, args=(n,), type="primary")


with st.sidebar:
    st.markdown(
        '<div class="kicker">◈ &nbsp; LEDGER &nbsp; / &nbsp; ADVISORY</div>',
        unsafe_allow_html=True,
    )
    st.header("Review desk")
    st.radio("Workspace", nav, key="section", label_visibility="collapsed")
    st.divider()
    st.write("Workshop Fund · VF-01")
    st.caption("Fictional training scheme. Use synthetic or redacted documents only.")
    st.download_button("Sample policy PDF", SAMPLE, "Workshop.pdf", "application/pdf")
    if st.button("Reset workspace"):
        for key in list(state):
            del state[key]
        st.rerun()

s = nav.index(state.section)
state.setdefault("cases", read_cases((ROOT / "cases.csv").read_bytes(), "csv"))
state.setdefault("source", "cases.csv")
state.setdefault("pdf", SAMPLE)
state.setdefault("docname", "Workshop.pdf")
state.setdefault("history", [])
cases = state.cases


def tag(text):
    st.markdown('<div class="kicker">' + text + "</div>", unsafe_allow_html=True)


tag(
    "ADVISORY WORKSPACE &nbsp; / &nbsp; "
    + str(s + 1).zfill(2)
    + " &nbsp; • &nbsp; DEMO"
)
st.title(
    [
        "Case overview",
        "Document desk",
        "Policy analysis",
        "Ask the policy",
        "Eligibility review",
        "Client drafts",
    ][s]
)
statuses = ["Ready for review", "Missing evidence", "Outside scope"]
colors = ["#098575", "#d98a22", "#7691ac"]


def newdocs():
    if "idx" in state:
        client, store = state.pop("idx")
        client.delete_collection(store.name)
    state.history = []


if s == 0:
    st.caption(
        "Workshop Fund · Sample rules only  /  Register: "
        + state.source
        + "  /  Estimates include cases awaiting evidence."
    )
    counts = [sum(r["status"] == v for r in cases) for v in statuses]
    for col, (label, value) in zip(
        st.columns(4),
        [
            ("Client cases", len(cases)),
            ("Equipment spend", money(sum(r["amount"] for r in cases))),
            ("Indicative benefit", money(sum(r["estimate"] for r in cases))),
            ("Missing evidence", counts[1]),
        ],
    ):
        col.metric(label, value)
    a, b = st.columns([1, 1.45])
    with a, st.container(border=True):
        st.subheader("Review status")
        fig = go.Figure(
            go.Pie(
                labels=statuses,
                values=counts,
                hole=0.74,
                sort=False,
                marker_colors=colors,
                textinfo="none",
                hovertemplate="%{label} · %{value}<extra></extra>",
            )
        )
        fig.update_layout(
            height=245,
            margin=dict(l=0, r=0, t=8, b=0),
            legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center"),
            annotations=[
                dict(
                    text=f"<b>{len(cases)}</b><br>cases", showarrow=False, font_size=18
                )
            ],
        )
        st.plotly_chart(fig, config={"displayModeBar": False}, theme=None)
    with b, st.container(border=True):
        st.subheader("Largest estimates")
        r = sorted([c for c in cases if c["estimate"]], key=lambda c: c["estimate"])[
            -6:
        ]
        fig = go.Figure(
            go.Bar(
                y=[x["client"] for x in r],
                x=[x["estimate"] / 100000 for x in r],
                orientation="h",
                marker_color=[colors[statuses.index(x["status"])] for x in r],
                text=[money(x["estimate"]) for x in r],
                textposition="outside",
                cliponaxis=False,
            )
        )
        fig.update_layout(
            height=245,
            margin=dict(l=0, r=80, t=6, b=0),
            plot_bgcolor="white",
            xaxis_title="₹ lakh",
            yaxis_type="category",
        )
        st.plotly_chart(fig, config={"displayModeBar": False}, theme=None)
    a, b = st.columns([3, 1])
    a.subheader("Case register")
    with b:
        jump("Review a case →", 4)
    df = pd.DataFrame(
        [
            {
                "Client": c["client"],
                "Sector": c["sector"],
                "Investment": money(c["amount"]),
                "Estimate": money(c["estimate"]),
                "Status": c["status"],
                "Outstanding": ", ".join(c["missing"]) or "—",
            }
            for c in cases
        ]
    )
    st.dataframe(df, hide_index=True, width="stretch")
    st.download_button(
        "Export review CSV", df.to_csv(index=False).encode("utf-8-sig"), "review.csv"
    )
elif s == 1:
    st.caption(
        "Files stay in this session. Importing a new register replaces the current cases. Use trusted files only."
    )
    left, right = st.columns(2)
    with left, st.container(border=True):
        st.subheader("Client register")
        st.text(state.source + " · " + str(len(cases)) + " cases")
        for ext in ["csv", "xlsx"]:
            st.download_button(
                "Get " + ext.upper() + " template",
                (ROOT / ("cases." + ext)).read_bytes(),
                "cases." + ext,
            )
        st.caption("First sheet only · Whole INR · Yes/No · Up to 500 clients")
        reg = st.file_uploader("Choose a register", type=["csv", "xlsx"])
        if st.button("Import register", disabled=not reg):
            try:
                rows = read_cases(reg.getvalue(), reg.name.split(".")[-1].lower())
                state.cases = rows
                state.source = reg.name
                state.pop("scenario", None)
                state.pop("customer", None)
                go_to(0)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
            except Exception:
                st.error("Could not read this register. Check the template.")
    with right, st.container(border=True):
        st.subheader("Policy PDF")
        st.text(state.docname)
        st.caption(
            "Searchable text · Up to 40 pages / 5 MB. Only policy analysis and Q&A use this file. Calculator rules remain VF-01."
        )
        pdf = st.file_uploader("Choose a PDF", type=["pdf"])
        if st.button("Read policy", disabled=not pdf):
            try:
                pages(pdf.getvalue())
                newdocs()
                state.pdf = pdf.getvalue()
                state.docname = pdf.name
                go_to(2)
                st.rerun()
            except Exception:
                st.error(
                    "Cannot extract text. Check limits, password protection and OCR."
                )
        if st.button("Restore sample PDF"):
            newdocs()
            state.pdf = SAMPLE
            state.docname = "Workshop.pdf"
            st.rerun()
elif s in (2, 3):
    docs = pages(state.pdf)
    st.text(state.docname + "  /  " + str(len(docs)) + " evidence passages")
    if s == 2:
        st.caption(
            "Review the original wording. Extracted passages may omit tables or scanned images."
        )
        view = st.selectbox(
            "Filter passages",
            ["All", "Eligibility", "Rates & limits", "Documents", "Review"],
        )
        pattern = [
            ".",
            "eligib|qualif|sector",
            "%|rate|maximum|limit",
            "registration|invoice|document|proof",
            "review|sign off",
        ][["All", "Eligibility", "Rates & limits", "Documents", "Review"].index(view)]
        filtered = [d for d in docs if re.search(pattern, d.page_content, re.I)]
        if not filtered:
            st.info("No matching passages.")
        for d in filtered:
            with st.container(border=True):
                tag("SOURCE &nbsp; / &nbsp; PAGE " + str(d.metadata["page"]))
                st.text(d.page_content)
        jump("Ask a question →", 3)
    else:
        providers = ["Offline"] + [
            label
            for label, prefix in [("Claude", "ANTHROPIC"), ("OpenAI", "OPENAI")]
            if os.getenv(prefix + "_API_KEY") and os.getenv(prefix + "_MODEL")
        ]
        mode = st.selectbox("Answer mode", providers)
        if mode == "Offline":
            st.caption(
                "Local keyword and vector search. Returns exact extracts. No external model or API key required."
            )
        consent = mode == "Offline" or st.checkbox(
            "Send my question and matching passages to "
            + mode
            + " for a generated answer. API charges may apply."
        )
        q = None
        for col, example in zip(
            st.columns(3),
            [
                "What is the subsidy rate?",
                "Which documents are required?",
                "Who must review?",
            ],
        ):
            if col.button(example, disabled=not consent):
                q = example
        q = (
            st.chat_input(
                "Ask about the selected PDF", max_chars=600, disabled=not consent
            )
            or q
        )
        if q and consent:
            with st.spinner("Finding evidence…"):
                if "idx" not in state:
                    try:
                        state.idx = index_docs(docs)
                    except Exception:
                        st.warning(
                            "Vector index unavailable. Using direct text search."
                        )
                try:
                    res = agent.invoke(
                        dict(
                            question=q,
                            docs=docs,
                            index=state.idx[1] if "idx" in state else None,
                            provider=mode,
                        )
                    )
                    state.history = (
                        state.history + [(q, mode, res["answer"], res["refs"])]
                    )[-8:]
                except Exception:
                    st.error(
                        "Answer unavailable. Check your provider settings or switch to Offline."
                    )
        for question, provider, answer, refs in reversed(state.history):
            with st.chat_message("user"):
                st.text(question)
            with st.chat_message("assistant"):
                st.caption(provider + " · Verify before use")
                st.text(answer)
                for ref in refs:
                    st.caption("Page " + str(ref["page"]))
                    st.text(ref["text"])
        if state.history and st.button("Clear conversation"):
            state.history = []
            st.rerun()
else:
    st.caption(
        "Fictional VF-01 rules only · Workshop.pdf pp. 1–2 · Adviser review required."
    )
    name = st.selectbox("Client", [c["client"] for c in cases], key="customer")
    c = next(x for x in cases if x["client"] == name)
    if s == 4:
        a, b = st.columns(2)
        with a, st.container(border=True):
            st.subheader("Case details")
            sector = st.selectbox(
                "Sector",
                ["Manufacturing", "Services"],
                index=int(c["sector"] == "Services"),
                key=name + "sec",
            )
            amount = st.number_input(
                "Eligible equipment spend (₹)",
                0,
                10**12,
                c["amount"],
                100000,
                key=name + "amt",
            )
            proof = [
                st.checkbox(label.capitalize(), value=v, key=name + label)
                for label, v in zip(LABELS, c["proof"])
            ]
            r = screen(sector, amount, proof)
            state.scenario = (name, r)
        with b, st.container(border=True):
            st.subheader(r["status"])
            st.metric("Indicative benefit", money(r["estimate"]))
            st.write("Manufacturing only · Minimum ₹1 crore")
            st.write(
                money(amount)
                + " × 15% = "
                + money(r["gross"])
                + " · Cap "
                + money(LIMIT)
            )
            for reason in r["reasons"]:
                st.warning(reason)
            if r["missing"]:
                st.info("Still needed: " + ", ".join(r["missing"]))
            st.caption(
                "Scenario changes apply to the next draft only. The imported register stays unchanged."
            )
            jump("Prepare client draft →", 5)
    else:
        scenario = state.get("scenario")
        use = scenario and scenario[0] == name
        r = scenario[1] if use else c
        st.info(
            ("Latest scenario" if use else "Register")
            + " · "
            + r["status"]
            + " · Review before sharing. No messages are sent."
        )
        channel = st.radio("Channel", ["Email", "WhatsApp"], horizontal=True)
        body = draft(name, r, channel)
        if channel == "Email":
            st.text_input(
                "Subject", "Equipment investment review – " + name, key="subject" + name
            )
        edited = st.text_area(
            "Message", body, height=200, key=hashlib.sha256(body.encode()).hexdigest()
        )
        title = state.get("subject" + name, "") if channel == "Email" else ""
        st.download_button(
            "Download draft",
            ("Subject: " + title + "\n\n" if title else "") + edited,
            "draft.txt",
        )
        jump("Review eligibility", 4)
