# Zenodo deposit metadata — Auditable

**This file is a draft. It is not a deposit.** The manuscript is written and the
book builds; the deposit is the owner's action, because only the account that
holds the reservation can activate the DOI. The description below is the
argument of the book as it is written, not a marketing summary of it.

## Title

Auditable: What the Physics of Measurement Says About Models, and What It Does
Not

## Description

Should the rules that govern a machine-learning model be written by how the
model is distributed — released weights or a hosted service — or by whether the
model can be audited at all?

**This book argues that they should be written by whether the model can be
audited at all.** Almost every instrument in the field writes the rule on the
first axis, and writes it so that released models carry duties that hosted
models do not: the Union's general-purpose obligations are excepted for models
released under a free and open-source licence, and the exception is voided only
by a classification that turns on capability rather than on openness. That is
not an objection to the law's logic. It is a question the law's own logic
opens.

The answer is not a wish for openness. It is that the criteria for a model are
not about distribution but about measurement, and the structure of measurement
states them precisely. Five criteria follow. The model must be **blind to the
redundancies** in the description of its input (frame-independence). It must be
deployed in **the configuration that was audited** (configuration fidelity).
Its numbers must arrive **attached to the protocol** that produced them
(protocol attachment). Its representation must be examined **in the geometry in
which its features interfere** (interference). And it must be accompanied by a
**record of what it did**, in order, so that the record can be replayed
(incident record).

Those five criteria are the same for a released model and a hosted one. What
the distribution form changes is the **cost** of the audit, not its content. A
released model can be audited by anybody who downloads it, at the cost of one
download. A hosted model can be audited by an accredited auditor under an
arrangement that protects both sides, at a cost that has to be named and paid
for. Both are auditable; neither is auditable for free.

The gate reports three statuses, not two: **PASS**, **FAIL**, and
**UNVERIFIABLE**. The third carries the argument, because the closed
provider's position is neither a failure nor a pass — it is the absence of
evidence, and the existing law treats a provider's account of itself as
evidence. A criterion that cannot be exercised has not been satisfied.

One result is negative, and it is the most useful one in the book. Augmenting
a training set over the group of redundancies does **not** repair a model that
depends on them, when the offending feature is predictive as well as
gauge-variant: real signal about the label cannot be averaged away by seeing
the feature vary. The remedy belongs at the extractor, and the drift is then
exactly zero.

The book audits its own analogies in its last part. Every physics analogy in
it must generate a claim that the evidence could refuse, and the quantum
vocabulary is held to that standard: gauge-group enumeration and interference
geometry are load-bearing, and "AI is quantum" is not.

Seven parts, forty-four chapters, 349 pages, eight computed figures, and a
reference implementation in which every gate has a test that shows it catches
the defect it exists for. The function that decides each criterion is printed
in the text beside it, so that the machinery can be read rather than taken on
trust, and every paper the book relies on is explained in plain words at the
first time it is used. Apache License 2.0.

## Creators

- **Name:** Nelson Mc Kenzie, Gerald Enrique
- **Affiliation:** Tico Internet LLC

## Fields

| Field | Value |
|---|---|
| Upload type | Publication → Book |
| Publication date | to be set on deposit |
| Publisher | Tico Internet LLC |
| Language | English |
| Version | v1 |
| Rights | Open access |
| Licence | Apache License 2.0 |

## Keywords

The keywords are given once, in full, in the intake-form section below: ten
generic terms and ten specific to this book. The form takes them as one flat
list of twenty; the split is here for readability.

## The intake form, field by field

The form below is what the Zenodo book deposit asks for. The bold marks are in
the description text as it is pasted; the description field accepts Markdown.

### Title

Auditable: What the Physics of Measurement Says About Models, and What It Does
Not

### Description

Paste the Description above, with the bold marks in it.

The important phrase is **whether the model can be audited at all**. The
important sentence is:

> **This book argues that they should be written by whether the model can be
> audited at all.**

### Language

English

### Publisher

Tico Internet LLC

### Publication date

The date the record is published. The edition is the 2026 First Edition.

### Rights

Open access, under the Apache License 2.0.

### Creators

- **Name:** Nelson Mc Kenzie, Gerald Enrique
- **Affiliation:** Tico Internet LLC

### Keywords — ten generic

1. artificial intelligence
2. AI regulation
3. foundation models
4. general-purpose AI models
5. technology policy
6. law and legislation
7. model evaluation
8. auditing
9. reproducibility
10. metrology

### Keywords — ten specific to this book

1. auditability
2. verifiability
3. measurement
4. gauge invariance
5. Born rule
6. superposition
7. interference
8. frame-independence
9. configuration fidelity
10. incident record

### Subjects

The same terms as keywords, under the Computer and information systems and Law
and legislation categories.

### Related identifiers

`github.com/lordxmen2k/Auditable` — to be published with the book, as a
related identifier of type Software with the GitHub scheme.

## Files to upload

| File | What it is |
|---|---|
| `output/Auditable.pdf` | the book, covers included |
| `figures/cover_front.pdf` | the front cover, 6 × 9 in |
| `figures/cover_back.pdf` | the back cover, 6 × 9 in |

## Deposit

The DOI above, `10.5281/zenodo.25080741`, is the one reserved for this title
and the one printed in the book. At the time of writing it is **reserved and
not yet published**: a request to `https://doi.org/10.5281/zenodo.25080741`
returns 404, and the Zenodo records API returns no record for it.

Publishing it is the owner's action, because only the account that holds the
reservation can activate it. The route that keeps the DOI the book already
states is to open the reserved record, upload the three files, and publish with
the title, description, creators and keywords as written here. Enabling the
Zenodo GitHub integration instead mints a *different* DOI, which would require
the book, both covers and the repository tag to be rebuilt.
