"""Generate the English and German résumés as one-page A4 PDFs.

    python3 scripts/generate_resumes.py

Writes output/pdf/Dev_Ganatra_Resume_{EN,DE}.pdf (published on the website) and, when the
git-ignored scripts/private_details.json exists, full-detail versions into output/private/.

Layout: a two-column page with the portrait in a tinted sidebar. The main column is laid out
first so PDF text extraction (and applicant-tracking systems) read profile and experience
before the sidebar.
"""
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, FrameBreak, KeepTogether, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output/pdf"
PRIVATE_OUT = ROOT / "output/private"
# Phone, address, date of birth etc. live only in this git-ignored file (format:
# scripts/private_details.example.json). The repository is public; never commit them.
PRIVATE_DETAILS = ROOT / "scripts/private_details.json"
PORTRAIT = ROOT / "assets/dev-ganatra-portrait.jpg"
FONTS = ROOT / "assets/fonts"

for name, file in {"Sans": "Regular", "Sans-Bold": "Bold", "Sans-Italic": "Italic", "Sans-BoldItalic": "BoldItalic"}.items():
    pdfmetrics.registerFont(TTFont(name, FONTS / f"LiberationSans-{file}.ttf"))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold", italic="Sans-Italic", boldItalic="Sans-BoldItalic")

INK = HexColor("#151A22")
BODY = HexColor("#2E3440")
MUTED = HexColor("#5F6775")
ACCENT = HexColor("#3447C6")
SIDEBAR = HexColor("#F1F4FA")
RULE = HexColor("#C9D0E6")


CONTENT = {
    "EN": {
        "filename": "Dev_Ganatra_Resume_EN.pdf",
        "title": "Product Owner",
        "tagline": "Embedded HW/SW products, from planning to production",
        "labels": {"profile": "Profile", "experience": "Experience", "education": "Education",
                   "contact": "Contact", "skills": "Skills"},
        "profile": (
            "Product Owner at Vaillant Group, owning delivery for a HW/SW team in a sustaining project, "
            "from planning through release sign-off to production. I keep stakeholders aligned, plan and "
            "steer the team’s work, support production teams with their issues, and drive fixes for field "
            "issues. Engineering background in embedded software, model-based development, and sensor research."
        ),
        "personal": [
            ("Location", "Cologne, Germany"),
            ("Email", "ganatra.dev@gmail.com"),
            ("LinkedIn", "linkedin.com/in/devganatra"),
            ("Website", "devganatra.github.io"),
        ],
        "skills": [
            ("Product ownership", ["Stakeholder communication", "Planning and execution", "Work distribution in the team",
                                   "Release sign-off", "Production and field-issue support", "Backlog management",
                                   "AI-assisted delivery"]),
            ("Embedded", ["CAN / AUTOSAR", "HW/SW integration", "Validation", "MATLAB / Simulink"]),
            ("Programming", ["C / C++", "Python", "C# / .NET", "Qt", "Git / SVN", "Jenkins / CI"]),
            ("Languages", ["English: professional", "German: professional", "Hindi: native", "Gujarati: native"]),
            ("Credentials", ["SAFe 6 Hardware Agilist", "iSAQB Software Architecture", "Vector AUTOSAR Classic Platform",
                             "Professional Scrum Master training", "Design Thinking Fundamentals",
                             "MathWorks Embedded Coder", "MathWorks Simulink Test"]),
        ],
        "experience": [
            ("Technical Product Owner – Sustaining Project", "Innovation HW/SW Specialist",
             "Vaillant Group, Remscheid", "01/2022 – present", [
                 "Own the backlog and delivery for a HW/SW team of up to 10, from planning to release in production",
                 "Keep stakeholders informed and aligned on goals, priorities, and open decisions",
                 "Plan and steer delivery; distribute work within the team and keep HW/SW dependencies under control",
                 "Sign off software for release to production",
                 "Support production teams with their issues and drive fixes for field issues through to rollout",
                 "Model-based development in MATLAB / Simulink, code generation, and continuous integration",
             ]),
            ("Founder · Product Owner (own product)", "",
             "Asitra · asitra.app", "07/2026 – present", [
                 "Took an everyday-assistant product from idea to a live web app (beta); native Apple app for iPhone, iPad, and Mac in development",
                 "Wrote the release and test rules the build enforces; shipped 9 beta releases in 3 weeks",
                 "Delivered 37 pull requests by directing AI coding agents; AI assistant with one shared contract for web and Apple",
             ]),
            ("Embedded Software Development Engineer", "",
             "Bertrandt Ingenieurbüro GmbH, Cologne", "01/2019 – 12/2021", [
                 "Client projects for heating systems: model-based development and engineering tools",
                 "Built and rolled out an end-of-line tool: C++ / Qt GUI, embedded software, and embedded-computer programming",
                 "AUTOSAR applications, diagnostics, unit testing, MIL testing, integration, and static code analysis",
             ]),
            ("Research Associate, Laboratory for Sensors", "",
             "University of Freiburg, IMTEK", "01/2018 – 12/2018", [
                 "Electrochemical sensing protocols, in-vivo application, and experimental design",
                 "Data visualisation and extraction with MATLAB and Python; results published in a peer-reviewed journal",
             ]),
            ("Research Assistant, Laboratory for Sensors", "",
             "University of Freiburg, IMTEK", "10/2015 – 01/2018", [
                 "Supported students in laboratory courses and built a teaching experiment for corrosion analysis",
             ]),
        ],
        "education": [
            ("Master of Science in Embedded Systems Engineering", "University of Freiburg, Germany", "2013 – 2018",
             "Master’s thesis at IMTEK: Electrochemical Sensing and In Situ Corrosion Analysis for Neuroimplants"),
            ("Bachelor of Engineering in Electronics", "RTM Nagpur University, India", "2008 – 2012", ""),
            ("German as a foreign language, level B2.1", "Goethe-Institut Max Mueller Bhavan, Pune", "2012 – 2013", ""),
        ],
    },
    "DE": {
        "filename": "Dev_Ganatra_Resume_DE.pdf",
        "title": "Product Owner",
        "tagline": "Embedded-HW/SW-Produkte, von der Planung bis in die Produktion",
        "labels": {"profile": "Profil", "experience": "Berufserfahrung", "education": "Ausbildung",
                   "contact": "Kontakt", "skills": "Kenntnisse"},
        "profile": (
            "Als Product Owner bei der Vaillant Group verantworte ich für ein HW/SW-Team in einem "
            "Sustaining-Projekt den Weg von der Planung über die Software-Freigabe bis in die Produktion. "
            "Ich bringe Stakeholder auf eine Linie, plane und steuere die Arbeit im Team, unterstütze die "
            "Fertigung bei Problemen und treibe Lösungen für Feldprobleme voran. Technischer Hintergrund in "
            "Embedded Software, modellbasierter Entwicklung und Sensorforschung."
        ),
        "personal": [
            ("Wohnort", "Köln"),
            ("E-Mail", "ganatra.dev@gmail.com"),
            ("LinkedIn", "linkedin.com/in/devganatra"),
            ("Website", "devganatra.github.io"),
        ],
        "skills": [
            ("Product Ownership", ["Stakeholder-Kommunikation", "Planung und Umsetzung", "Arbeitsverteilung im Team",
                                   "Software-Freigabe", "Support für Fertigung und Feld", "Backlog-Management",
                                   "KI-gestützte Umsetzung"]),
            ("Embedded", ["CAN / AUTOSAR", "HW/SW-Integration", "Validierung", "MATLAB / Simulink"]),
            ("Programmierung", ["C / C++", "Python", "C# / .NET", "Qt", "Git / SVN", "Jenkins / CI"]),
            ("Sprachen", ["Englisch: verhandlungssicher", "Deutsch: verhandlungssicher", "Hindi: Muttersprache",
                          "Gujarati: Muttersprache"]),
            ("Weiterbildungen", ["SAFe 6 Hardware Agilist", "iSAQB Software Architecture", "Vector AUTOSAR Classic Platform",
                                 "Professional Scrum Master (Schulung)", "Design Thinking Fundamentals",
                                 "MathWorks Embedded Coder", "MathWorks Simulink Test"]),
        ],
        "experience": [
            ("Technical Product Owner – Sustaining-Projekt", "Innovation HW/SW Specialist",
             "Vaillant Group, Remscheid", "01/2022 – heute", [
                 "Backlog und Umsetzung für ein HW/SW-Team mit bis zu 10 Personen verantworten – von der Planung bis zum Release in der Produktion",
                 "Stakeholder über Ziele, Prioritäten und offene Entscheidungen informieren und auf eine Linie bringen",
                 "Umsetzung planen und steuern; Arbeit im Team verteilen und HW/SW-Abhängigkeiten im Griff behalten",
                 "Software für die Produktion freigeben",
                 "Fertigung bei Problemen unterstützen und Lösungen für Feldprobleme bis zum Rollout vorantreiben",
                 "Modellbasierte Entwicklung mit MATLAB / Simulink, Codegenerierung und Continuous Integration",
             ]),
            ("Gründer · Product Owner (eigenes Produkt)", "",
             "Asitra · asitra.app", "07/2026 – heute", [
                 "Alltagsassistent-Produkt von der Idee zur Live-Web-App (Beta) gebracht; native Apple-App für iPhone, iPad und Mac in Entwicklung",
                 "Release- und Testregeln geschrieben, die der Build durchsetzt; 9 Beta-Releases in 3 Wochen ausgeliefert",
                 "37 Pull Requests durch gesteuerte KI-Coding-Agenten umgesetzt; KI-Assistent mit einem gemeinsamen Vertrag für Web und Apple",
             ]),
            ("Embedded-Softwareentwickler", "",
             "Bertrandt Ingenieurbüro GmbH, Köln", "01/2019 – 12/2021", [
                 "Kundenprojekte für Heizungsanlagen: modellbasierte Entwicklung und Engineering-Tools",
                 "End-of-Line-Tool entwickelt und eingeführt: GUI mit C++ / Qt, Embedded Software und Programmierung eingebetteter Rechner",
                 "AUTOSAR-Anwendungen, Diagnose, Unit-Tests, MIL-Tests, Integration und statische Codeanalyse",
             ]),
            ("Wissenschaftlicher Mitarbeiter, Professur für Sensoren", "",
             "Albert-Ludwigs-Universität Freiburg, IMTEK", "01/2018 – 12/2018", [
                 "Elektrochemische Sensorprotokolle, In-vivo-Anwendung und Versuchsplanung",
                 "Datenvisualisierung und -extraktion mit MATLAB und Python; Ergebnisse in einem Fachjournal mit Peer-Review veröffentlicht",
             ]),
            ("Wissenschaftliche Hilfskraft, Professur für Sensoren", "",
             "Albert-Ludwigs-Universität Freiburg, IMTEK", "10/2015 – 01/2018", [
                 "Betreuung von Studierenden in Laborpraktika und Aufbau eines Lehrversuchs zur Korrosion",
             ]),
        ],
        "education": [
            ("Master of Science in Embedded Systems Engineering", "Albert-Ludwigs-Universität Freiburg", "2013 – 2018",
             "Masterarbeit am IMTEK: Electrochemical Sensing and In Situ Corrosion Analysis for Neuroimplants"),
            ("Bachelor of Engineering in Electronics", "RTM Nagpur University, Indien", "2008 – 2012", ""),
            ("Deutsch als Fremdsprache, Niveau B2.1", "Goethe-Institut Max Mueller Bhavan, Pune", "2012 – 2013", ""),
        ],
    },
}

LINKS = {
    "ganatra.dev@gmail.com": "mailto:ganatra.dev@gmail.com",
    "linkedin.com/in/devganatra": "https://www.linkedin.com/in/devganatra",
    "devganatra.github.io": "https://devganatra.github.io/",
}

# --- Layout ---------------------------------------------------------------------------------
PAGE_W, PAGE_H = A4
SIDE_W = 172
SIDE_PAD = 20
MAIN_X = SIDE_W + 26
MAIN_W = PAGE_W - MAIN_X - 30
PHOTO_W = SIDE_W - 2 * SIDE_PAD
PHOTO_H = PHOTO_W * 875 / 700  # portrait is 700 x 875
PHOTO_TOP = PAGE_H - 30


def styles():
    s = {}
    s["name"] = ParagraphStyle("name", fontName="Sans-Bold", fontSize=25, leading=28, textColor=INK)
    s["title"] = ParagraphStyle("title", fontName="Sans-Bold", fontSize=12.5, leading=16, textColor=ACCENT, spaceBefore=3)
    s["tagline"] = ParagraphStyle("tagline", fontName="Sans", fontSize=9.2, leading=12, textColor=MUTED)
    s["h"] = ParagraphStyle("h", fontName="Sans-Bold", fontSize=8.6, leading=11, textColor=ACCENT, spaceBefore=13, spaceAfter=5)
    s["body"] = ParagraphStyle("body", fontName="Sans", fontSize=8.6, leading=12.2, textColor=BODY)
    s["role"] = ParagraphStyle("role", fontName="Sans-Bold", fontSize=9.4, leading=12, textColor=INK)
    s["dates"] = ParagraphStyle("dates", fontName="Sans", fontSize=8.2, leading=12, textColor=MUTED, alignment=TA_RIGHT)
    s["org"] = ParagraphStyle("org", fontName="Sans", fontSize=8.4, leading=11, textColor=ACCENT, spaceAfter=2.5)
    s["bullet"] = ParagraphStyle("bullet", parent=s["body"], fontSize=8.2, leading=10.9, leftIndent=10,
                                 bulletIndent=1, bulletFontName="Sans-Bold", bulletColor=ACCENT, spaceAfter=1.2)
    s["detail"] = ParagraphStyle("detail", parent=s["body"], fontSize=7.9, leading=10.4, textColor=MUTED)
    s["side_h"] = ParagraphStyle("side_h", fontName="Sans-Bold", fontSize=8.2, leading=10, textColor=ACCENT, spaceBefore=11, spaceAfter=4)
    s["side_label"] = ParagraphStyle("side_label", fontName="Sans-Bold", fontSize=7.6, leading=9.6, textColor=INK, spaceBefore=3)
    s["side"] = ParagraphStyle("side", fontName="Sans", fontSize=7.6, leading=9.8, textColor=BODY)
    s["side_item"] = ParagraphStyle("side_item", parent=s["side"], leftIndent=7, bulletIndent=0,
                                    bulletFontName="Sans-Bold", bulletColor=ACCENT, bulletFontSize=7)
    return s


def heading(text, st):
    """Section heading in accent capitals over a thin rule."""
    rule = Table([[""]], colWidths=[MAIN_W], rowHeights=[2],
                 style=TableStyle([("LINEABOVE", (0, 0), (-1, -1), 0.6, RULE)]))
    return [Paragraph(text.upper(), st["h"]), rule, Spacer(1, 3)]


def role_line(left, right, st):
    """Bold title on the left, dates right-aligned on the same line."""
    return Table([[Paragraph(left, st["role"]), Paragraph(right, st["dates"])]],
                 colWidths=[MAIN_W - 92, 92],
                 style=TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                   ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))


def linked(text):
    url = LINKS.get(text)
    return f'<a href="{url}" color="#2E3440">{text}</a>' if url else text.replace("\n", "<br/>")


def story(data, personal):
    st = styles()
    lab = data["labels"]
    main = [Paragraph("Dev Ganatra", st["name"]), Paragraph(data["title"], st["title"]),
            Paragraph(data["tagline"], st["tagline"])]

    main += heading(lab["profile"], st)
    main.append(Paragraph(data["profile"], st["body"]))

    main += heading(lab["experience"], st)
    for i, (role, subrole, org, dates, bullets) in enumerate(data["experience"]):
        block = [role_line(role, dates, st),
                 Paragraph(org + (f'  <font color="#5F6775">· {subrole}</font>' if subrole else ""), st["org"])]
        block += [Paragraph(b, st["bullet"], bulletText="•") for b in bullets]
        if i < len(data["experience"]) - 1:
            block.append(Spacer(1, 6))
        main.append(KeepTogether(block))

    main += heading(lab["education"], st)
    for i, (degree, school, years, detail) in enumerate(data["education"]):
        block = [role_line(degree, years, st), Paragraph(school, st["org"])]
        if detail:
            block.append(Paragraph(detail, st["detail"]))
        if i < len(data["education"]) - 1:
            block.append(Spacer(1, 5))
        main.append(KeepTogether(block))

    # Sidebar: starts below the portrait, which draw_page paints.
    side = [Spacer(1, PHOTO_H + 4), Paragraph(lab["contact"].upper(), st["side_h"])]
    for label, value in personal:
        side += [Paragraph(label, st["side_label"]), Paragraph(linked(value), st["side"])]
    side.append(Paragraph(lab["skills"].upper(), st["side_h"]))
    for group, items in data["skills"]:
        side.append(Paragraph(group, st["side_label"]))
        side += [Paragraph(item, st["side_item"], bulletText="•") for item in items]
    return main + [FrameBreak()] + side


def draw_page(c, _doc):
    c.saveState()
    c.setFillColor(SIDEBAR)
    c.rect(0, 0, SIDE_W, PAGE_H, fill=1, stroke=0)
    x, y = SIDE_PAD, PHOTO_TOP - PHOTO_H
    path = c.beginPath()
    path.roundRect(x, y, PHOTO_W, PHOTO_H, 6)
    c.clipPath(path, stroke=0, fill=0)
    c.drawImage(ImageReader(str(PORTRAIT)), x, y, PHOTO_W, PHOTO_H)
    c.restoreState()


def build(language, personal=None, out_dir=OUT, suffix=""):
    data = CONTENT[language]
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / data["filename"].replace(".pdf", f"{suffix}.pdf")
    doc = BaseDocTemplate(str(path), pagesize=A4, leftMargin=0, rightMargin=0, topMargin=0, bottomMargin=0,
                          title=f"Dev Ganatra – CV ({language})", author="Dev Praful Ganatra",
                          subject=f"{data['title']} – {data['tagline']}", invariant=1, pageCompression=1)
    main_frame = Frame(MAIN_X, 26, MAIN_W, PAGE_H - 26 - 30, id="main",
                       leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    side_frame = Frame(SIDE_PAD, 22, PHOTO_W, PHOTO_TOP - 22, id="side",
                       leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="cv", frames=[main_frame, side_frame], onPage=draw_page)])
    doc.build(story(data, personal or data["personal"]))
    if doc.page != 1:
        raise SystemExit(f"{path.name} runs to {doc.page} pages; shorten the content")
    return path


if __name__ == "__main__":
    for language in ("EN", "DE"):
        print(build(language).relative_to(ROOT))
    if PRIVATE_DETAILS.exists():
        private = json.loads(PRIVATE_DETAILS.read_text(encoding="utf-8"))
        for language in ("EN", "DE"):
            # Full version: private details first, then the public LinkedIn and website entries.
            public_links = CONTENT[language]["personal"][2:]
            personal = [tuple(item) for item in private[language]] + public_links
            print(build(language, personal, PRIVATE_OUT, "_full").relative_to(ROOT))
