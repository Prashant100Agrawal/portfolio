from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import csv
from openpyxl import Workbook
from pathlib import Path

root = Path(__file__).resolve().parent
c = Canvas(str(root / "Workshop.pdf"), pagesize=(595, 842), invariant=1)
c.setTitle("Workshop Fund | Fictional policy")
for page, (title, lines) in enumerate(
    [
        (
            "Eligibility and benefit",
            [
                "1. Eligibility. Only manufacturing businesses qualify. Eligible new equipment investment must be at least INR 10,000,000 (1 crore). Services are outside scope.",
                "2. Subsidy rate. The indicative benefit is 15% of eligible equipment investment, rounded to the nearest rupee. The maximum subsidy is INR 4,000,000 (40 lakh) per applicant. There is no guaranteed award.",
            ],
        ),
        (
            "Documents and review",
            [
                "3. Required documents. Supply the business registration certificate, equipment invoices and payment proof. Missing documents block submission but do not change the indicative estimate.",
                "4. Review. An adviser must verify the declared sector, eligible spending and evidence before submission. A second reviewer must sign off on each case. No message or application may be sent automatically.",
            ],
        ),
    ],
    1,
):
    c.setFillColorRGB(0.04, 0.18, 0.23)
    c.rect(0, 690, 595, 152, fill=1, stroke=0)
    c.setFillColorRGB(0.64, 0.94, 0.84)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(48, 784, "WORKSHOP FUND   /   FICTIONAL POLICY    •    VF-01")
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 27)
    c.drawString(48, 729, title)
    c.setFillColorRGB(0.05, 0.2, 0.25)
    c.setFont("Helvetica", 14)
    for i, line in enumerate(lines):
        for j, row in enumerate(simpleSplit(line, "Helvetica", 14, 486)):
            c.drawString(48, 625 - i * 190 - j * 24, row)
    c.setFont("Helvetica", 11)
    c.drawString(
        48,
        54,
        f"Training example only. No real scheme or entitlement.                          Page {page} / 2",
    )
    c.showPage()
c.save()
book = Workbook()
with (root / "cases.csv").open() as f:
    for row in csv.reader(f):
        book.active.append(row)
book.save(root / "cases.xlsx")
