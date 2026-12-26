"""Makes site/cv.pdf, the CV behind the button on the home page.

Usage: python scripts/make_cv.py PATH_TO/CV.pdf
The phone number is really taken out, with its link, not only covered. The email address stays, so employers can write. The source file is not changed.
Never copy the full CV into this repository: git keeps every old version.
"""
import re
import sys
from pathlib import Path

import pymupdf  # pip install pymupdf

PHONE = re.compile(r"\+?\d[\d\s().-]{7,}\d")
OUT = Path(__file__).resolve().parent.parent / "site" / "cv.pdf"


def phones(text):
    return [m for m in PHONE.findall(text) if len(re.sub(r"\D", "", m)) >= 8]


def found(doc):
    """Phone numbers in the text and in the links."""
    return [m for p in doc for line in p.get_text().splitlines() for m in phones(line)] + [x["uri"] for p in doc for x in p.get_links() if x.get("uri", "").startswith("tel:")]


if __name__ == "__main__":
    doc = pymupdf.open(sys.argv[1])
    print("taken out:", len(found(doc)), "places")
    for page in doc:
        for link in page.get_links():
            if link.get("uri", "").startswith("tel:"):
                page.delete_link(link)
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                if phones("".join(s["text"] for s in line["spans"])):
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
