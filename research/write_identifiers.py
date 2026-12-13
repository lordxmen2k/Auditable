#!/usr/bin/env python3
"""
write_identifiers.py — emit the verified identifier list from the evidence
file, so that the list in the manuscript can never drift from the records
that were actually checked.

    python3 research/write_identifiers.py
"""

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "research" / "sources" / "identifiers.json"
OUT = ROOT / "research" / "IDENTIFIERS.md"

HEADER = """# Verified identifiers

Every identifier below was checked by research/verify_identifiers.py against
its primary record: it resolves, and the record it resolves to carries the
title the book means. The evidence is in research/sources/identifiers.json.

An identifier may appear in the manuscript only if it appears below. The
manuscript gate enforces this mechanically.

Regenerate this file with research/write_identifiers.py; do not edit it by
hand, because the list is meant to be the output of the check rather than a
second place to keep track of things.

"""

FOOTER = """
## The DOI of this book

10.5281/zenodo.25080741

This one is the owner's reservation. It is reserved and not yet published:
the record does not resolve, and it cannot be resolved from here because
only the account that holds the reservation can activate it. It is listed
because it is printed in the book, not because it has been checked.
"""


def main():
    data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    rows = []
    strings = []

    for key in sorted(data["arxiv"]):
        r = data["arxiv"][key]
        rec = r.get("record") or {}
        authors = ", ".join(rec.get("authors", [])[:3])
        rows.append(("arXiv:" + r["arxiv_id"], "arXiv preprint",
                     rec.get("published", ""), authors, rec.get("title", "")))
        strings.append("arXiv:" + r["arxiv_id"])

    for key in sorted(data["doi"]):
        r = data["doi"][key]
        cr = r.get("crossref") or {}
        authors = ", ".join(cr.get("authors", [])[:3])
        year = str(cr.get("year") or "")
        rows.append((r["doi"], cr.get("container", "") or "journal article",
                     year, authors, cr.get("title", "")))
        strings.append(r["doi"])

    for key in sorted(data["url"]):
        r = data["url"][key]
        rows.append((r["url"], "official page", "", "",
                     r.get("confirmed_manually", "")[:70]))
        strings.append(r["url"])

    lines = [HEADER, "| identifier | kind | year | first authors | record |",
             "|---|---|---|---|---|"]
    for ident, kind, year, authors, title in rows:
        lines.append("| %s | %s | %s | %s | %s |" %
                     (ident, kind, year, authors.replace("|", "/"), title.replace("|", "/")))
    lines.append("")
    lines.append("## The identifiers, one per line")
    lines.append("")
    for s in sorted(set(strings)):
        lines.append(s)
    lines.append(FOOTER)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("wrote", OUT.relative_to(ROOT), "with", len(set(strings)), "identifiers")


if __name__ == "__main__":
    main()
