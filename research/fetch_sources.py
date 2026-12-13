#!/usr/bin/env python3
"""
fetch_sources.py — hold the source documents the book quotes from.

The rule of the house: a quotation in the manuscript must be verbatim from
a document held in the repository, so that anyone can check it. This script
fetches those documents and writes them into research/sources/ with the
identifier in the file name.

    python3 research/fetch_sources.py
"""

import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCES = ROOT / "research" / "sources"
UA = {"User-Agent": "Auditable/1.0 (source verification; mailto:publisher@ticointernet.example)"}

# name -> (url, suffix)
DOCUMENTS = {
    "arxiv_2209.10652_superposition": ("https://arxiv.org/abs/2209.10652", "txt"),
    "arxiv_1905.02175_adversarial_features": ("https://arxiv.org/abs/1905.02175", "txt"),
    "arxiv_2508.17456_superposition_are_features": ("https://arxiv.org/abs/2508.17456", "txt"),
    "arxiv_2404.05405_physics_of_lm_3_3": ("https://arxiv.org/abs/2404.05405", "txt"),
    "arxiv_2602.10209_nn_qft": ("https://arxiv.org/abs/2602.10209", "txt"),
    "arxiv_2608.25055_mean_field_transformers": ("https://arxiv.org/abs/2608.25055", "txt"),
    "arxiv_2610.37656_attention_lattice_gauge": ("https://arxiv.org/abs/2610.37656", "txt"),
    "arxiv_2101.11020_kernel_methods": ("https://arxiv.org/abs/2101.11020", "txt"),
    "arxiv_2402.02675_verifiable_evaluations": ("https://arxiv.org/abs/2402.02675", "txt"),
    "arxiv_2003.12206_reproducibility": ("https://arxiv.org/abs/2003.12206", "txt"),
    "arxiv_2111.09388_mbr_decoding": ("https://arxiv.org/abs/2111.09388", "txt"),
    "arxiv_2203.11171_self_consistency": ("https://arxiv.org/abs/2203.11171", "txt"),
    "arxiv_1904.09751_neural_text_degeneration": ("https://arxiv.org/abs/1904.09751", "txt"),
    "arxiv_1706.04599_calibration": ("https://arxiv.org/abs/1706.04599", "txt"),
    "arxiv_1706.03762_attention": ("https://arxiv.org/abs/1706.03762", "txt"),
    "arxiv_2608.27954_adversarial_probes": ("https://arxiv.org/abs/2608.27954", "txt"),
    "eu_ai_act_consolidated": (
        "http://publications.europa.eu/resource/celex/02024R1689-20260727",
        "html",
    ),
    "eu_ai_act_original": (
        "http://publications.europa.eu/resource/celex/32024R1689",
        "html",
    ),
}

ABS_RE = re.compile(r'<blockquote class="abstract[^"]*">(.*?)</blockquote>', re.S)
TITLE_RE = re.compile(r'<h1 class="title[^"]*">(.*?)</h1>', re.S)
AUTH_RE = re.compile(r'<div class="authors">(.*?)</div>', re.S)
TAG_RE = re.compile(r"<[^>]+>")


def fetch(url, timeout=90):
    # The Publications Office serves the official text through content
    # negotiation: the Cellar resource answers XHTML when that is what the
    # client asks for.
    headers = dict(UA)
    headers["Accept"] = "application/xhtml+xml"
    headers["Accept-Language"] = "eng"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def clean(html):
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    text = TAG_RE.sub(" ", text)
    text = (text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
                .replace("&quot;", '"').replace("&#39;", "'").replace("&nbsp;", " "))
    return re.sub(r"[ \t]+", " ", text)


def abstract_of(html):
    m = ABS_RE.search(html)
    if not m:
        return ""
    text = clean(m.group(1))
    text = re.sub(r"^Abstract:\s*", "", text)
    return re.sub(r"\s+", " ", text).strip()


def title_of(html):
    m = TITLE_RE.search(html)
    return re.sub(r"\s+", " ", clean(m.group(1))).strip() if m else ""


def authors_of(html):
    m = AUTH_RE.search(html)
    if not m:
        return ""
    return re.sub(r"\s+", " ", clean(m.group(1))).strip()


def main():
    SOURCES.mkdir(parents=True, exist_ok=True)
    held, failed = [], []
    for name in sorted(DOCUMENTS):
        url, suffix = DOCUMENTS[name]
        path = SOURCES / (name + "." + suffix)
        try:
            status, body = fetch(url)
            raw = body.decode("utf-8", "replace")
        except Exception as exc:
            failed.append((name, str(exc)[:90]))
            print("%-52s FAIL %s" % (name, str(exc)[:60]))
            time.sleep(2)
            continue
        if suffix == "txt":
            text = ("TITLE: " + title_of(raw) + "\n\nAUTHORS: " + authors_of(raw) +
                    "\n\nURL: " + url + "\n\nABSTRACT: " + abstract_of(raw) + "\n")
        else:
            text = raw
        path.write_text(text, encoding="utf-8")
        held.append((name, len(text)))
        print("%-52s ok   %6d bytes" % (name, len(text)))
        time.sleep(1.5)
    print()
    print("%d held, %d failed" % (len(held), len(failed)))
    for name, why in failed:
        print("  failed:", name, why)
    return 0


if __name__ == "__main__":
    sys.exit(main())
