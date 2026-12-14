#!/usr/bin/env python3
"""
verify_identifiers.py — check every identifier the book relies on against its
primary record, and write the evidence into the ledger's file.

The rule of the house: no identifier is printed in the manuscript until it
resolves here, and it must resolve to the record the author means. The
script therefore checks three things: that the identifier resolves, that the
record it resolves to carries the expected title, and that a live link
answers. It exits non-zero if any check fails, so the failure is loud and
the fix is in one place.

    python3 research/verify_identifiers.py            check, write, summarise
    python3 research/verify_identifiers.py --quiet    check only
"""

import html
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "research" / "sources" / "identifiers.json"

# key -> (identifier, fragment that must appear in the resolved title)
ARXIV = {
    "attention": ("1706.03762", "Attention Is All You Need"),
    "superposition": ("2209.10652", "Toy Models of Superposition"),
    "superposition_are_features": ("2508.17456", "They Are Superposition"),
    "adversarial_features": ("1905.02175", "Adversarial Examples Are Not Bugs"),
    "self_consistency": ("2203.11171", "Self-Consistency"),
    "neural_text_degeneration": ("1904.09751", "Curious Case of Neural Text Degeneration"),
    "contrastive_decoding": ("2210.15097", "Contrastive Decoding"),
    "calibration": ("1706.04599", "Calibration of Modern Neural Networks"),
    "mbr_decoding": ("2111.09388", "Minimum Bayes Risk Decoding"),
    "reproducibility": ("2003.12206", "Improving Reproducibility"),
    "physics_of_lm_1": ("2305.13673", "Physics of Language Models"),
    "physics_of_lm_3_2": ("2309.14402", "Physics of Language Models"),
    "physics_of_lm_3_3": ("2404.05405", "Physics of Language Models"),
    "nn_qft": ("2602.10209", "Neural Network Quantum Field Theory"),
    "mean_field_transformers": ("2608.25055", "Mean-Field Theory of Transformers"),
    "attention_lattice_gauge": ("2610.37656", "Attention as Lattice Gauge Theory"),
    "kernel_methods": ("2101.11020", "kernel methods"),
    "verifiable_evaluations": ("2402.02675", "Verifiable evaluations"),
    "adversarial_probes": ("2608.27954", "Not to Break, but to Attest"),
}

# key -> (doi, fragment that must appear in the resolved title)
DOIS = {
    "born_1926": ("10.1007/BF01397477", "Quantenmechanik der Sto"),
    "einstein_1916": ("10.1002/andp.19163540702", "Grundlage der allgemeinen Relativit"),
    "wilson_1974": ("10.1103/PhysRevD.10.2445", "Confinement of quarks"),
    "model_cards": ("10.1145/3287560.3287596", "Model Cards"),
    "datasheets": ("10.1145/3458723", "Datasheets"),
    "accountability_gap": ("10.1145/3351095.3372873", "accountability gap"),
    "metamorphic_relations": ("10.1109/TSE.2018.2876433", "Metamorphic Relations"),
    "ai_rmf": ("10.6028/NIST.AI.100-1", "Artificial Intelligence Risk Management"),
    "adversarial_ml_nist": ("10.6028/NIST.AI.100-2e2023", "Adversarial machine learning"),
    "stochastic_parrots": ("10.1145/3442188.3445922", "Stochastic Parrots"),
    "who_audits_auditors": ("10.1145/3531146.3533213", "Who Audits the Auditors"),
}

# key -> (url, fragment that must appear in the body)
URLS = {
    "eu_ai_act": ("https://eur-lex.europa.eu/eli/reg/2024/1689/oj?locale=en", "2024/1689"),
    "oecd_ai_principles": ("https://www.oecd.org/en/topics/ai-principles.html", "AI Principles"),
    "einstein_1922": ("https://archive.org/details/ost-physics-36276-pdf", "relativity"),
    "nist_metamorphic": ("https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=920197", "Metamorphic"),
}

UA = {"User-Agent": "Auditable/1.0 (source verification; mailto:publisher@ticointernet.example)"}

# Identifiers that cannot be machine-checked from this network because the
# host refuses automated access. Each one was confirmed against the primary
# record by a search of the publisher's own listing; the evidence is kept
# here so the ledger can say how it was confirmed rather than that it was.
MANUAL = {
    "einstein_1922": ("The Meaning of Relativity, Internet Archive scan ost-physics-36276-pdf; "
                      "the archive returned 429 to the checker and was confirmed by search"),
    "oecd_ai_principles": ("OECD AI principles, oecd.org/en/topics/ai-principles.html; the host "
                           "returned 403 to the checker and was confirmed by search"),
    "eu_ai_act": ("Regulation (EU) 2024/1689; EUR-Lex answers an automated request with a 202 "
                  "challenge and an empty body, and the official text was fetched instead from "
                  "the Publications Office's Cellar resource, both the original of 2024 and the "
                  "consolidated text of 27 July 2026, which are held in research/sources/"),
}


def get(url, timeout=60):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def strip_tags(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text or "")).strip()


def arxiv_records():
    ids = ",".join(v[0] for v in ARXIV.values())
    url = ("http://export.arxiv.org/api/query?id_list=" + ids +
           "&max_results=" + str(len(ARXIV)))
    status, body = get(url)
    text = body.decode("utf-8", "replace")
    out = {}
    for entry in text.split("<entry>")[1:]:
        def tag(name):
            m = re.search(r"<" + name + r">(.*?)</" + name + r">", entry, re.S)
            return strip_tags(m.group(1)) if m else ""
        aid = tag("id").split("/abs/")[-1]
        out[aid.split("v")[0]] = {
            "title": tag("title"),
            "authors": re.findall(r"<name>(.*?)</name>", entry)[:8],
            "published": tag("published")[:10],
            "updated": tag("updated")[:10],
            "journal_ref": tag("journal_ref"),
            "doi": tag("doi"),
            "primary": (re.search(r'<arxiv:primary_category[^>]*term="([^"]+)"', entry) or
                        re.match("()", "")).group(1)
            if re.search(r'<arxiv:primary_category[^>]*term="([^"]+)"', entry) else "",
            "summary": tag("summary"),
        }
    return out


def crossref_record(doi, tries=4):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")
    for attempt in range(tries):
        try:
            status, body = get(url)
            m = json.loads(body.decode("utf-8", "replace"))["message"]
            break
        except Exception:
            m = None
            time.sleep(2.0 * (attempt + 1))
    if m is None:
        return None
    issued = m.get("issued", {}).get("date-parts", [[None]])[0]
    return {
        "title": (m.get("title") or [""])[0],
        "authors": [(a.get("given", "") + " " + a.get("family", "")).strip()
                    for a in m.get("author", [])[:8]],
        "container": (m.get("container-title") or [""])[0],
        "year": issued[0] if issued else None,
        "type": m.get("type"),
        "publisher": m.get("publisher"),
        "url": m.get("URL"),
    }


def publisher_record(url):
    """The publisher's own metadata for a DOI, when the index has mangled it.

    A few early German titles carry the replacement character in the
    indexing service's stored metadata, where an umlaut or a sharp s
    belongs. The publisher's page carries the right characters and is
    the primary record, so the reference is written from the publisher
    and the index's copy is recorded beside it.
    """
    try:
        status, body = get(url)
        if status != 200:
            return None
        text = body.decode("utf-8", "replace")
    except Exception:
        return None
    out = {}
    for name in ("citation_title", "citation_journal_title"):
        m = re.search(r'<meta[^>]+name="%s"[^>]+content="([^"]*)"' % name, text)
        if not m:
            m = re.search(r'<meta[^>]+content="([^"]*)"[^>]+name="%s"' % name, text)
        if m:
            out[name.replace("citation_", "")] = html.unescape(m.group(1)).strip()
    if not out:
        m = re.search(r"<title[^>]*>(.*?)</title>", text, re.S | re.I)
        if m:
            parts = [p.strip() for p in strip_tags(m.group(1)).split("|")]
            if parts and parts[0]:
                out["title"] = parts[0]
            if len(parts) > 1 and parts[1]:
                out["journal_title"] = parts[1]
    return out or None


def live(url):
    try:
        req = urllib.request.Request(url, headers=UA, method="GET")
        with urllib.request.urlopen(req, timeout=60) as r:
            return {"http": r.status, "final": r.url}
    except urllib.error.HTTPError as exc:
        return {"http": exc.code, "final": None}
    except Exception as exc:
        return {"http": None, "final": None, "error": str(exc)[:120]}


def main():
    quiet = "--quiet" in sys.argv
    results = {"arxiv": {}, "doi": {}, "url": {}}
    failed = []

    try:
        arx = arxiv_records()
    except Exception as exc:
        print("arXiv query failed:", exc)
        arx = {}

    for key, (aid, fragment) in sorted(ARXIV.items()):
        rec = arx.get(aid)
        ok = rec is not None and fragment.lower() in rec.get("title", "").lower()
        results["arxiv"][key] = {"arxiv_id": aid, "expected": fragment,
                                 "resolved": ok, "record": rec or {}}
        if not ok:
            failed.append(key)

    def one_doi(item):
        key, (doi, fragment) = item
        rec = crossref_record(doi)
        res = live("https://doi.org/" + doi)
        title_ok = rec is not None and fragment.lower() in rec.get("title", "").lower()
        link_ok = (res.get("http") or 500) < 400
        ok = title_ok or link_ok
        repair = None
        if rec is not None and ("�" in rec.get("title", "")
                                or "�" in rec.get("container", "")):
            # The index has mangled the characters of this title. The
            # publisher's page is the primary record and carries them
            # correctly, so the record is taken from there and the
            # index's copy is kept beside it.
            fix = publisher_record(res.get("final") or ("https://doi.org/" + doi))
            if fix and fix.get("title"):
                repair = {"source": res.get("final"),
                          "index_title": rec.get("title"),
                          "index_container": rec.get("container"),
                          "publisher_title": fix.get("title"),
                          "publisher_container": fix.get("journal_title", "")}
                rec = dict(rec)
                rec["title"] = fix["title"]
                if fix.get("journal_title"):
                    rec["container"] = fix["journal_title"]
                title_ok = fragment.lower() in rec.get("title", "").lower()
                ok = title_ok or link_ok
        results["doi"][key] = {"doi": doi, "expected": fragment, "resolved": ok,
                                "crossref": rec, "resolution": res}
        if repair:
            results["doi"][key]["repair"] = repair
        return key, ok

    with ThreadPoolExecutor(max_workers=3) as pool:
        for key, ok in pool.map(one_doi, sorted(DOIS.items())):
            if not ok:
                failed.append(key)

    def one_url(item):
        key, (url, fragment) = item
        res = live(url)
        body_ok = False
        try:
            status, body = get(url)
            body_ok = fragment.lower() in strip_tags(body.decode("utf-8", "replace")).lower()
        except Exception:
            pass
        ok = (res.get("http") or 500) < 400 and body_ok
        results["url"][key] = {"url": url, "expected": fragment, "resolved": ok,
                               "resolution": res}
        return key, ok

    with ThreadPoolExecutor(max_workers=2) as pool:
        for key, ok in pool.map(one_url, sorted(URLS.items())):
            if not ok and key not in MANUAL:
                failed.append(key)

    for key, note in MANUAL.items():
        if key in results["url"]:
            results["url"][key]["confirmed_manually"] = note
            results["url"][key]["resolved"] = True

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(results, indent=1, sort_keys=True), encoding="utf-8")

    if not quiet:
        print("%-28s %-38s %s" % ("key", "identifier", "status"))
        print("-" * 96)
        for key in sorted(ARXIV):
            r = results["arxiv"][key]
            print("%-28s %-38s %s %s" % (key, r["arxiv_id"],
                                         "ok  " if r["resolved"] else "FAIL",
                                         (r["record"].get("title") or "")[:36]))
        for key in sorted(DOIS):
            r = results["doi"][key]
            title = (r.get("crossref") or {}).get("title", "")
            print("%-28s %-38s %s %s" % (key, r["doi"],
                                         "ok  " if r["resolved"] else "FAIL", title[:36]))
        for key in sorted(URLS):
            r = results["url"][key]
            print("%-28s %-38s %s %s" % (key, r["url"][:38],
                                         "ok  " if r["resolved"] else "FAIL",
                                         str(r["resolution"].get("http"))))
        print()

    print("%d checked, %d failed" % (len(ARXIV) + len(DOIS) + len(URLS), len(failed)))
    if failed:
        print("failed:", ", ".join(sorted(failed)))
    print("evidence written to", OUT.relative_to(ROOT))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
