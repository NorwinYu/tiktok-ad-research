"""Print the report to PDF, with page numbers on the contents page.

Run:    cd report && python3 make_pdf.py
Needs:  Google Chrome (headless printing) and poppler (pdfinfo).
Steps:  1. build.py writes build/report_print.html
        2. Chrome prints it to PDF
        3. pdfinfo reads the page on which each chapter and appendix section starts
        4. the page numbers go to build/toc_pages.json; build.py and Chrome run again
        5. the second PDF is checked: same page numbers, so the contents page is correct
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SRC = os.path.join(HERE, "build", "report_print.html")
TOC = os.path.join(HERE, "build", "toc_pages.json")
PDF = os.path.join(ROOT, "deliverables", "TikTok广告主网站埋点研究_报告.pdf")


def build():
    subprocess.run([sys.executable, os.path.join(HERE, "build.py")], check=True, cwd=HERE)


def print_pdf():
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--generate-pdf-document-outline",
                    "--virtual-time-budget=5000", f"--print-to-pdf={PDF}", "file://" + SRC],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def start_pages():
    """Map anchor id (s1..sN for chapters, apA..apG for appendix sections) to the page it starts on."""
    out = subprocess.run(["pdfinfo", "-dests", PDF], check=True, capture_output=True, text=True).stdout
    pages = {}
    for line in out.splitlines():
        m = re.match(r'\s*(\d+)\s.*"((?:s\d+|ap[A-G]))"\s*$', line)
        if m:
            pages[m.group(2)] = int(m.group(1))
    return pages


def n_pages():
    out = subprocess.run(["pdfinfo", PDF], check=True, capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))


if __name__ == "__main__":
    if os.path.exists(TOC):
        os.remove(TOC)
    build()
    print_pdf()
    first = start_pages()
    assert first, "no chapter anchors found in the PDF"
    json.dump(first, open(TOC, "w"), indent=1)
    build()
    print_pdf()
    second = start_pages()
    assert second == first, "page numbers moved after the contents page was filled in"
    print(f"wrote {os.path.relpath(PDF, ROOT)}: {n_pages()} pages, {os.path.getsize(PDF)} bytes")
    print("chapter start pages:", ", ".join(f"{k}={v}" for k, v in sorted(second.items(), key=lambda kv: kv[1])))
