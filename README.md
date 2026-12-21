# Prashant Agrawal | AI and data engineering

Six small Python projects demonstrate one engineering decision each. They use synthetic records and run locally with the Python standard library. They are independent portfolio examples. They contain no client code, cloud credentials or production data.

## AI workflows

### Pharmacovigilance AI Agent
[Safety case intake](safety_intake.py) extracts labeled fields, preserves source spans, flags possible duplicates and requires a named review decision. A deterministic parser stands in for model extraction. The demo makes no clinical decisions.

### Financial Audit Copilot
[Evidence review](audit_copilot.py) filters records by engagement and effective date before ranking. The response quotes the matching policy and reference or reports insufficient evidence. This local baseline uses keyword matching without a hosted LLM.

## Data platforms

### Investment Management Data Lakehouse
[Versioned transactions](investment_lakehouse.py) uses SQLite to illustrate Bronze, Silver and Gold processing. A corrected INR transaction replaces the earlier version. Replaying the batch leaves INR 900 and USD 5 in separate totals. A conflicting version blocks the refresh.

### Healthcare Claims Data Migration and Reconciliation
[Reconciliation](claims_reconciliation.py) compares claim lines, payment amounts, currencies and duplicate keys. Two offsetting errors preserve the overall total of 8,000 minor units but fail the line-level check.

## Asset monitoring

### Oilfield Asset Monitoring and Analytics
[Telemetry replay](oilfield_monitoring.py) orders synthetic sensor events, suppresses duplicate alerts and detects gaps. Two consecutive elevated readings open one episode. The threshold is fictional and unsuitable for operational use.

### Smart Meter Management and Fault Monitoring
[Meter diagnostics](smart_meter_monitoring.py) separates stale heartbeats from counter resets. A decrease in the counter produces an unknown usage value instead of negative consumption.

## Run the examples

Clone this repository and run the following commands inside the folder with Python 3.10 or later. No packages, network access or API keys are required. Each script contains assertions and prints the result. Run without optimization so the assertions execute.

```bash
python safety_intake.py
python audit_copilot.py
python investment_lakehouse.py
python claims_reconciliation.py
python oilfield_monitoring.py
python smart_meter_monitoring.py
```

## Technical writing

- [Enterprise agentic AI architecture](Enterprise_Agentic_AI.pdf)
- [Building scalable data lakehouses on Azure Databricks](Azure_Databricks_Lakehouse.pdf)
- [Rechecking AI decisions when evidence changes](Research_Concept_Not_Filed.md)

