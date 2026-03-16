"""Script to generate sample company documents for the MCP knowledge base."""

import os
from pathlib import Path

DOCS_DIR = Path(__file__).parent / "docs"
DOCS_DIR.mkdir(exist_ok=True)


# ── 1. Company Overview (DOCX) ─────────────────────────────────────────────

def create_company_overview():
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()

    title = doc.add_heading("AcmeCorp - Company Overview", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph(
        "AcmeCorp is a leading provider of enterprise scheduling and optimization "
        "software founded in 2010, headquartered in Helsinki, Finland. The company "
        "employs over 1,200 people across 8 offices worldwide and serves more than "
        "3,500 enterprise customers in 45 countries."
    )

    doc.add_heading("Mission and Vision", 1)
    doc.add_paragraph(
        "Mission: Empower organizations to make smarter resource-allocation decisions "
        "through intelligent, data-driven scheduling software.\n"
        "Vision: A world where no resource - human or machine - sits idle because of "
        "poor planning."
    )

    doc.add_heading("Core Products", 1)
    products = [
        ("ScheduleAI Pro", "AI-powered employee scheduling for enterprises. Supports shift planning, leave management, and demand forecasting."),
        ("OptiRoute", "Vehicle-routing and field-service optimization engine. Reduces fleet mileage by up to 30%."),
        ("FlowBoard", "Real-time operations dashboard integrating data from ScheduleAI Pro and OptiRoute."),
    ]
    for name, desc in products:
        p = doc.add_paragraph(style="List Bullet")
        run = p.add_run(name + ": ")
        run.bold = True
        p.add_run(desc)

    doc.add_heading("Key Financials (FY 2024)", 1)
    table = doc.add_table(rows=1, cols=2)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    hdr[0].text = "Metric"
    hdr[1].text = "Value"
    rows = [
        ("Annual Recurring Revenue (ARR)", "EUR 84 million"),
        ("Revenue Growth (YoY)", "34%"),
        ("Gross Margin", "72%"),
        ("R&D Investment", "EUR 18 million"),
        ("Number of Employees", "1,247"),
    ]
    for metric, value in rows:
        row = table.add_row().cells
        row[0].text = metric
        row[1].text = value

    doc.add_heading("Offices", 1)
    offices = [
        "Helsinki, Finland (HQ)",
        "Berlin, Germany",
        "London, United Kingdom",
        "New York, USA",
        "Singapore",
        "Sao Paulo, Brazil",
        "Sydney, Australia",
        "Dubai, UAE",
    ]
    for o in offices:
        doc.add_paragraph(o, style="List Bullet")

    doc.add_heading("Leadership Team", 1)
    leaders = [
        ("Mia Korhonen", "Chief Executive Officer", "Co-founder. Former VP Engineering at Nokia."),
        ("David Park", "Chief Technology Officer", "PhD in Operations Research, MIT."),
        ("Sophie Laurent", "Chief Revenue Officer", "15 years in B2B SaaS sales."),
        ("Ravi Menon", "Chief Financial Officer", "Former CFO at Wolt."),
    ]
    for name, title_, bio in leaders:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(f"{name} - {title_}: ").bold = True
        p.add_run(bio)

    doc.save(DOCS_DIR / "company_overview.docx")
    print("Created company_overview.docx")


# ── 2. Product Catalogue (DOCX) ───────────────────────────────────────────

def create_product_catalogue():
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()
    doc.add_heading("AcmeCorp - Product Catalogue 2024", 0).alignment = WD_ALIGN_PARAGRAPH.CENTER

    sections = [
        {
            "product": "ScheduleAI Pro",
            "tagline": "Intelligent employee scheduling at scale",
            "description": (
                "ScheduleAI Pro uses machine-learning demand forecasting combined with "
                "constraint-based optimization to generate fair, compliant, and cost-efficient "
                "shift schedules. It integrates with all major HR, payroll, and workforce "
                "management systems via REST API or pre-built connectors."
            ),
            "features": [
                "AI-driven demand forecasting (LSTM + XGBoost ensemble)",
                "Constraint engine: labour law, skills, preferences, seniority rules",
                "Self-service shift-swap and leave portal for employees",
                "Real-time KPI dashboard (coverage, overtime, cost)",
                "Connectors: SAP HCM, Workday, ADP, BambooHR",
            ],
            "pricing": "From EUR 8 per user / month (annual contract)",
        },
        {
            "product": "OptiRoute",
            "tagline": "Reduce fleet costs with smart routing",
            "description": (
                "OptiRoute solves the Vehicle Routing Problem (VRP) and its variants "
                "(CVRP, VRPTW, PDVRP) using a hybrid metaheuristic solver. It is "
                "embedded in field-service, logistics, and last-mile delivery platforms."
            ),
            "features": [
                "Handles 10,000+ stops per optimization run in under 60 seconds",
                "Time-window, capacity, multi-depot, and multi-vehicle constraints",
                "Live re-optimization when new orders arrive",
                "CO2 emission reporting per route",
                "REST API and Python SDK",
            ],
            "pricing": "From EUR 2,500 / month (up to 50 vehicles)",
        },
        {
            "product": "FlowBoard",
            "tagline": "One pane of glass for your operations",
            "description": (
                "FlowBoard aggregates data from ScheduleAI Pro, OptiRoute, and any "
                "third-party source to give operations managers a live picture of "
                "field activity, schedule adherence, and KPI trends."
            ),
            "features": [
                "Drag-and-drop dashboard builder",
                "80+ pre-built widgets (maps, Gantt, heatmaps, sparklines)",
                "Alerting and anomaly detection",
                "White-label option for reseller partners",
                "Embedded BI with export to Excel / PDF",
            ],
            "pricing": "Included free with ScheduleAI Pro or OptiRoute; standalone from EUR 500 / month",
        },
    ]

    for s in sections:
        doc.add_heading(s["product"], 1)
        doc.add_paragraph(s["tagline"]).italic = True  # type: ignore[attr-defined]
        doc.add_paragraph(s["description"])
        doc.add_heading("Key Features", 2)
        for f in s["features"]:
            doc.add_paragraph(f, style="List Bullet")
        doc.add_heading("Pricing", 2)
        doc.add_paragraph(s["pricing"])

    doc.save(DOCS_DIR / "product_catalogue.docx")
    print("Created product_catalogue.docx")


# ── 3. Employee Handbook (PDF via reportlab) ──────────────────────────────

def create_employee_handbook():
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem, HRFlowable
    )

    doc_path = str(DOCS_DIR / "employee_handbook.pdf")
    doc = SimpleDocTemplate(doc_path, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], spaceAfter=6)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["BodyText"], spaceAfter=6)

    story = []

    def add_heading(text, level=1):
        story.append(Paragraph(text, h1 if level == 1 else h2))
        if level == 1:
            story.append(HRFlowable(width="100%", thickness=1,
                                    color=colors.HexColor("#0052A5")))
            story.append(Spacer(1, 0.2*cm))

    def add_body(text):
        story.append(Paragraph(text, body))
        story.append(Spacer(1, 0.15*cm))

    def add_bullets(items):
        bullets = [ListItem(Paragraph(i, body)) for i in items]
        story.append(ListFlowable(bullets, bulletType="bullet", leftIndent=20))
        story.append(Spacer(1, 0.2*cm))

    story.append(Paragraph("AcmeCorp Employee Handbook", styles["Title"]))
    story.append(Spacer(1, 0.4*cm))

    add_heading("Welcome to AcmeCorp")
    add_body(
        "Congratulations and welcome! We are delighted to have you join our team. "
        "This handbook outlines the policies, values, and benefits that shape life "
        "at AcmeCorp. Please read it carefully and keep it as a reference."
    )

    add_heading("Our Core Values")
    add_bullets([
        "Customer obsession - we win when our customers win.",
        "Radical transparency - share information openly and honestly.",
        "Ownership mentality - act like a founder, not just an employee.",
        "Continuous learning - invest in your growth every single day.",
        "Inclusive excellence - diverse teams build better products.",
    ])

    add_heading("Code of Conduct")
    add_body(
        "AcmeCorp is committed to maintaining a respectful, inclusive, and "
        "harassment-free workplace. All employees are expected to treat colleagues, "
        "customers, and partners with professionalism and courtesy. Violations of "
        "the Code of Conduct should be reported to HR or via the anonymous ethics "
        "hotline at ethics@acmecorp.example."
    )

    add_heading("Compensation and Benefits")
    add_heading("Salary and Bonuses", 2)
    add_body(
        "Salaries are benchmarked annually against market data. All employees are "
        "eligible for a performance bonus of 5-20% of base salary, paid in Q1 "
        "for the prior year."
    )

    add_heading("Equity", 2)
    add_body(
        "Full-time employees receive stock options under the AcmeCorp ESOP. "
        "Standard vesting: 4 years with a 1-year cliff."
    )

    add_heading("Health and Wellbeing", 2)
    add_bullets([
        "Comprehensive health insurance (medical, dental, vision) from Day 1.",
        "EUR 500 per year wellbeing budget (gym, sports, mental health apps).",
        "Employee Assistance Programme (EAP) - free confidential counselling.",
        "Ergonomic home-office setup allowance: up to EUR 1,000 at joining.",
    ])

    add_heading("Leave Policy", 2)
    add_bullets([
        "Annual leave: 25 days (plus public holidays).",
        "Sick leave: unlimited with manager approval up to 30 days per year.",
        "Parental leave: 26 weeks fully paid (primary carer), 8 weeks (secondary carer).",
        "Sabbatical: 4 weeks unpaid leave after 3 years of tenure.",
        "Volunteer days: 2 paid days per year for charity work.",
    ])

    add_heading("Remote and Flexible Work", 2)
    add_body(
        "AcmeCorp operates a hybrid-first model. Employees may work remotely up to "
        "4 days per week; one anchor day in the office per week is expected for "
        "most roles. Full-remote roles are also available subject to manager approval."
    )

    add_heading("IT and Security Policies")
    add_heading("Equipment", 2)
    add_body(
        "AcmeCorp provides each employee with a MacBook Pro (M-series) or equivalent "
        "Windows laptop, plus peripherals. Equipment remains company property and must "
        "be returned upon termination."
    )

    add_heading("Acceptable Use", 2)
    add_body(
        "Company systems must be used for legitimate business purposes. Personal use "
        "is permitted in moderation. Installing unauthorized software requires IT approval. "
        "All company data must be stored in approved cloud storage (Google Drive / SharePoint)."
    )

    add_heading("Information Security", 2)
    add_bullets([
        "Use strong, unique passwords and a company-approved password manager.",
        "Enable MFA on all company accounts.",
        "Never share credentials or sensitive data via email or chat.",
        "Report any suspected security incident to security@acmecorp.example immediately.",
        "Complete the mandatory annual security awareness training.",
    ])

    doc.build(story)
    print("Created employee_handbook.pdf")


# ── 4. Annual Report Summary (PDF via reportlab) ──────────────────────────

def create_annual_report():
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
    )

    doc_path = str(DOCS_DIR / "annual_report_2024.pdf")
    doc = SimpleDocTemplate(doc_path, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], spaceAfter=4)
    body_style = ParagraphStyle("Body", parent=styles["BodyText"], spaceAfter=6)

    story = []

    def add_heading(text):
        story.append(Paragraph(text, h1))
        story.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey))
        story.append(Spacer(1, 0.2*cm))

    def add_body(text):
        story.append(Paragraph(text, body_style))
        story.append(Spacer(1, 0.15*cm))

    def add_kv_table(rows):
        data = [[Paragraph(k, body_style), Paragraph(v, body_style)] for k, v in rows]
        t = Table(data, colWidths=[11*cm, 5*cm])
        t.setStyle(TableStyle([
            ("ROWBACKGROUNDS", (0, 0), (-1, -1), [colors.whitesmoke, colors.white]),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.lightgrey),
            ("FONTNAME", (1, 0), (1, -1), "Helvetica-Bold"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph("AcmeCorp Annual Report 2024", styles["Title"]))
    story.append(Paragraph("Fiscal Year ended 31 December 2024", styles["Italic"]))
    story.append(Spacer(1, 0.5*cm))

    add_heading("Letter from the CEO")
    add_body(
        "Dear shareholders and stakeholders, "
        "2024 was a landmark year for AcmeCorp. We crossed EUR 84 million in Annual "
        "Recurring Revenue, representing 34% year-over-year growth, and expanded "
        "our customer base to over 3,500 enterprise clients across 45 countries. "
        "Our Net Revenue Retention reached 118%, a testament to the value our "
        "customers derive from our platform. "
        "We made significant investments in AI-powered scheduling capabilities and "
        "launched FlowBoard 3.0, which has already been adopted by 60% of our "
        "enterprise base within six months of release. Looking ahead to 2025, we "
        "are targeting EUR 115 million ARR and plan to open offices in Tokyo and Toronto. "
        "Thank you for your continued trust and support. "
        "Mia Korhonen, CEO"
    )

    add_heading("Financial Highlights")
    add_kv_table([
        ("Annual Recurring Revenue (ARR)", "EUR 84.2 million"),
        ("Total Revenue", "EUR 79.6 million"),
        ("Revenue Growth (YoY)", "34%"),
        ("Gross Profit", "EUR 57.3 million"),
        ("Gross Margin", "72%"),
        ("EBITDA", "EUR 12.1 million"),
        ("EBITDA Margin", "15%"),
        ("Net Revenue Retention (NRR)", "118%"),
        ("Cash and Equivalents (end of year)", "EUR 41.5 million"),
        ("Total Headcount", "1,247"),
    ])

    add_heading("Operational Metrics")
    add_kv_table([
        ("Enterprise Customers (above EUR 10k ARR)", "3,547"),
        ("Customers Added in 2024", "820"),
        ("Churn Rate (gross)", "4.2%"),
        ("Average Contract Value (ACV)", "EUR 23,700"),
        ("Sales Cycle (median)", "62 days"),
        ("Customer Satisfaction (NPS)", "61"),
    ])

    add_heading("Segment Performance")
    add_body(
        "ScheduleAI Pro (62% of ARR): Revenue grew 29% driven by upsell of AI "
        "add-ons and strong enterprise demand in healthcare and retail verticals."
    )
    add_body(
        "OptiRoute (28% of ARR): Revenue grew 44% - fastest growing product - "
        "fuelled by last-mile delivery boom and new logistics partnerships."
    )
    add_body(
        "FlowBoard and Professional Services (10% of ARR): FlowBoard became a "
        "meaningful standalone revenue line following the v3.0 launch."
    )

    add_heading("Outlook 2025")
    add_kv_table([
        ("Target ARR", "EUR 115 million"),
        ("Target Revenue Growth", "~37%"),
        ("Planned New Office Locations", "Tokyo, Toronto"),
        ("Planned Headcount Additions", "~300"),
        ("R&D Investment (planned)", "EUR 25 million"),
    ])

    doc.build(story)
    print("Created annual_report_2024.pdf")


if __name__ == "__main__":
    create_company_overview()
    create_product_catalogue()
    create_employee_handbook()
    create_annual_report()
    print(f"\nAll sample documents created in: {DOCS_DIR}")
