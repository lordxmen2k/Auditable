# The writing brief — Auditable

This is the binding brief for the chapters. It is short on purpose: a
writer who needs more than this is asking the wrong questions.

---

## What you are writing

One chapter of a seven-part, forty-four-chapter book. Each chapter makes
one claim and supports it. Your chapter's claim is given to you, with the
evidence that supports it and the part it sits in.

The book is about the auditability of machine-learning models. Its question
is whether the rules that govern a model should be written by how the model
is distributed, or by whether the model can be audited at all. It answers:
by whether it can be audited at all. The five criteria — frame-independence,
configuration fidelity, protocol attachment, interference, and the incident
record — come from the structure of measurement, and they apply identically
to a released model and a hosted one.

## The shape of a chapter

1. **The phenomenon.** What is observed, in concrete terms, before any
   theory is mentioned. Numbers where numbers exist.
2. **The evidence.** The record, cited, with the quotation if the
   quotation carries the point.
3. **The derivation.** How the claim follows from the evidence and the
   principle. This is the body of the chapter.
4. **The limit.** What the claim does not establish, said in the same
   voice as the claim.

Between 1,700 and 2,100 words. The gate checks the count.

## Rules you cannot break

- No identifier that is not in research/IDENTIFIERS.md. If you need one
  that is not there, say so in your report and let it be verified; do not
  write it from memory.
- No quotation that is not verbatim from a document in research/sources/,
  or from the ledger, the log, the exposition or the identifiers file.
  The gate checks every quoted string and fails the build if it cannot
  find it.
- No forbidden words: *obviously*, *clearly*, *it is easy to see*, *of
  course*, *simply*, *just note that*, and the markers TO BE WRITTEN and
  NOT YET WRITTEN.
- No production notes, no build pipeline, no file names, no repository
  layout, no tool names.
- No reference to the other books in the series. This book stands alone.
- Never claim that a released model is safe or that a hosted model is
  dangerous. The subject is what can be checked, and what it costs.
- Never use a physics analogy unless you can turn it into a statement
  about the world that the evidence could refuse. If you cannot, leave it
  out and say so in your report.

## The file

    source/chapters/chNN.tex

It opens with:

    \chapter{Title of the chapter}
    \label{ch:NN}

and closes with either

    \begin{keytakeaways}
    \item ...
    \item ...
    \end{keytakeaways}

or

    \begin{commonmyths}
    \item ...
    \item ...
    \end{commonmyths}

Three or four takeaways, or three or four myths, each a sentence. The
chapter ends there.

The first chapter of a part carries the part heading before the chapter
heading:

    \part{Part title}

Only the first chapter of each part has it. The part heads are at chapters
1, 7, 13, 19, 26, 33 and 39, with the titles The Question, The Physics of
Measurement, The Five Criteria, The Audit in Practice, The Access Regime,
The Rules, and The Discipline.

## What is available to you

- research/source_ledger.md — the findings, the evidence, the quotable
  text, and the open items.
- research/exposition.md — the argument the chapters belong to.
- research/outline.md — your chapter's claim, and its neighbours'.
- research/HOUSE_STYLE.md — the prose rules.
- research/IDENTIFIERS.md — the identifiers you may use.
- research/sources/ — the documents you may quote.
- code/audit_lab.py — the reference implementation. When a chapter makes a
  claim about what the gates do, it must be a claim you have read in the
  code or seen in its output.

## Before you hand it back

Run the gate on your chapters:

    python3 build/check_manuscript.py --partial

It checks the file names, the labels, the environments, the quotations,
the identifiers, the mathematics and the forbidden words. A failure names
the chapter and the line. Fix it and run it again.
