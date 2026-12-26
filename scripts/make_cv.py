"""Makes site/cv.pdf, the CV behind the button on the home page.

Usage: python scripts/make_cv.py PATH_TO/CV.pdf
The phone number and the email address are really taken out, with their links, not only covered. The source file is not changed.
Never copy the full CV into this repository: git keeps every old version.
"""
import re
import sys
from pathlib import Path

import pymupdf  # pip install pymupdf

PRIVATE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+|\+?\d[\d\s().-]{7,}\d")
OUT = Path(__file__).resolve().parent.parent / "site" / "cv.pdf"


def found(doc):
    """Emails and phone numbers in the text and in the links."""
    text = [m for p in doc for line in p.get_text().splitlines() for m in PRIVATE.findall(line) if "@" in m or len(re.sub(r"\D", "", m)) >= 8]
    return text + [link["uri"] for p in doc for link in p.get_links() if link.get("uri", "").startswith(("mailto:", "tel:"))]


def is_private(line):
    return any("@" in m or len(re.sub(r"\D", "", m)) >= 8 for m in PRIVATE.findall(line))


if __name__ == "__main__":
    doc = pymupdf.open(sys.argv[1])
    print("taken out:", len(found(doc)), "places")
    for page in doc:
        for link in page.get_links():
            if link.get("uri", "").startswith(("mailto:", "tel:")):
                page.delete_link(link)
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                if is_private("".join(s["text"] for s in line["spans"])):
                    x0, y0, x1, y1 = line["bbox"]
                    page.add_redact_annot((x0 - 26, y0 - 4, x1, y1 + 4), fill=False)  # with the small icon before it
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED)
    doc.set_metadata({"title": "Si-Yu Fang, CV", "author": "Si-Yu Fang"})
    doc.del_xml_metadata()
    doc.save(OUT, garbage=4, deflate=True, clean=True)
    left = found(pymupdf.open(OUT))
    if left:
        OUT.unlink()
        sys.exit(f"Still there, so nothing was saved: {len(left)} places")
    print("saved", OUT, OUT.stat().st_size, "bytes")
