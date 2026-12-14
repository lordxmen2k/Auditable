# Auditable

**What the physics of measurement says about models, and what it does not.**

A book, and the code that accompanies it.

## The question

Should the rules that govern a machine-learning model be written by how the
model is distributed — released weights or a hosted service — or by whether
the model can be audited at all?

The book answers: by whether it can be audited at all. The criteria follow
from the structure of measurement itself, and they apply identically to a
released model and a hosted one. What the distribution form changes is the
cost of the audit, not its content.

## The five criteria

| | criterion | what it demands |
|---|---|---|
| C1 | frame-independence | behaviour must not depend on a redundancy in the description of the input |
| C2 | configuration fidelity | the audited object is the deployed configuration, not the checkpoint |
| C3 | protocol attachment | a number without its protocol is not a fact about anything |
| C4 | interference | features packed into shared directions interfere, and the geometry is auditable |
| C5 | incident record | the sequence of decisions is recorded, and the record replays |

Each is a gate with a computed number and one of three statuses: PASS,
FAIL, or UNVERIFIABLE. The third carries the argument: a criterion that
cannot be exercised has not been satisfied.

## The code

    python3 code/audit_lab.py            run the whole process and print the report
    python3 code/audit_lab.py selftest   run every gate against an injected defect
    python3 code/audit_lab.py report     print the machine-readable report only
    python3 -m unittest discover -s code/tests

One file, standard library only, no installation. Deterministic: two runs
produce byte-identical reports, and the 23 selftest checks and the 8 unit
tests pass.

The code walks the whole process — raw corpus, split, gauge group,
training, artefact, protocol, the five criteria, deployment, the incident
record, and three deployment regimes — and prints what it did at every
stage. It ends with the table that is the book's argument in executable
form:

    criterion                     OPEN              CLOSED            CLOSED + ACCESS
    C1 frame-independence         PASS              PASS              PASS
    C2 configuration fidelity     PASS              UNVERIFIABLE      PASS
    C3 protocol attachment        PASS              UNVERIFIABLE      PASS
    C4 interference audit         PASS              UNVERIFIABLE      PASS
    C5 incident record            PASS              UNVERIFIABLE      PASS

The criteria do not change. What changes is what the auditor can reach.

## The research

The ledger is the only source of truth, and it is in research/.

    research/source_ledger.md        the findings, the evidence, the open items
    research/IDENTIFIERS.md          the identifiers that may be printed
    research/exposition.md           the argument the chapters belong to
    research/outline.md              forty-four chapters in seven parts
    research/HOUSE_STYLE.md          the prose rules
    research/WRITING_BRIEF.md        the brief for the writing phase
    research/research_log.md         what was done, with the numbers
    research/sources/                the documents that may be quoted
    research/FIGURES.md              the eight figures and their captions
    research/cover_draw.json         what was asked of the cover plates

Two scripts make the ledger mechanical rather than remembered:

    python3 research/verify_identifiers.py    resolve every identifier, check its title
    python3 research/fetch_sources.py         hold the documents the book quotes
    python3 research/write_identifiers.py     regenerate the list the manuscript is checked against
    python3 research/write_references.py      regenerate the reference list

## Status

The book is finished and it builds. Forty-four chapters in seven parts, a
mean of 1,848 words a chapter, eight computed figures, two covers drawn
for this title, and a body of 87,945 words over 318 numbered pages. The
manuscript gate and the PDF gate both pass.

The research is done: thirty-four of thirty-five identifiers resolve to the
record the book means, twenty documents are held, and the ledger carries
twelve findings.

**The book is not published.** The DOI above is reserved and does not yet
resolve, and there is no release: publishing the record is the owner's
action, because only the account that holds the reservation can activate
it. The deposit metadata is drafted and waiting in this repository.

## Licence

Apache License 2.0. The DOI of the record, 10.5281/zenodo.25080741, is
reserved and not yet published: only the account that holds the
reservation can activate it.
