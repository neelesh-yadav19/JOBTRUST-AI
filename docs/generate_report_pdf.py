from pathlib import Path
import markdown
from xhtml2pdf import pisa

BASE_DIR = Path(__file__).resolve().parent
REPORT = BASE_DIR / "Project-Report.md"
OUTPUT = BASE_DIR / "JOBTRUST-AI-Project-Report.pdf"

if not REPORT.exists():
    raise FileNotFoundError(f"Report not found: {REPORT}")

md_text = REPORT.read_text(encoding="utf-8")

html_body = markdown.markdown(
    md_text,
    extensions=["tables", "fenced_code", "nl2br"]
)

html = f"""
<html>
<head>
<meta charset="utf-8">
<style>
@page {{ size: A4; margin: 2cm; }}
body {{ font-family: Helvetica; font-size: 10pt; line-height: 1.5; }}
h1 {{ color: #17365D; font-size: 22pt; }}
h2 {{ color: #1F4E79; font-size: 16pt; }}
h3 {{ color: #365F91; font-size: 12pt; }}
p {{ text-align: justify; }}
img {{ max-width: 100%; height: auto; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ border: 1px solid #777; padding: 5px; }}
pre {{ background: #eeeeee; padding: 8px; }}
</style>
</head>
<body>
{html_body}
</body>
</html>
"""

with open(OUTPUT, "wb") as pdf_file:
    result = pisa.CreatePDF(
        html,
        dest=pdf_file,
        path=str(REPORT.parent)
    )

if result.err:
    print("PDF conversion mein error aaya.")
else:
    print(f"PDF successfully created: {OUTPUT}")