"""Export the notebook to PDF without Pandoc or LaTeX.

Steps: nbconvert renders the notebook to HTML, then headless Chromium
(Playwright) prints that HTML to PDF. Run from the project folder:

    .venv\Scripts\python.exe export_pdf.py [notebook.ipynb]

Requires:  pip install "nbconvert[webpdf]"  and  python -m playwright install chromium
"""
import asyncio
import subprocess
import sys
from pathlib import Path

# Playwright needs the proactor event loop on Windows. nbconvert/nbclient switch the
# process to the selector loop when imported, so nbconvert runs in a subprocess instead.
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from playwright.sync_api import sync_playwright

notebook = Path(sys.argv[1] if len(sys.argv) > 1 else "DM_ProgrammingAssignment1.ipynb").resolve()
html = notebook.with_suffix(".html")
pdf = notebook.with_suffix(".pdf")

subprocess.run([sys.executable, "-m", "nbconvert", "--to", "html", str(notebook)], check=True)

try:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(html.as_uri(), wait_until="networkidle")
        page.emulate_media(media="print")
        page.pdf(
            path=str(pdf),
            format="A4",
            print_background=True,
            margin={"top": "15mm", "bottom": "15mm", "left": "12mm", "right": "12mm"},
        )
        browser.close()
except PermissionError:
    sys.exit(f"Cannot write {pdf.name}: close it in your PDF viewer or browser and run again.")
finally:
    html.unlink(missing_ok=True)  # the HTML is only an intermediate file

print(f"PDF written: {pdf}")
