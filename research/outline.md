# Outline — Auditable

Seven parts, forty-four chapters. Each chapter carries one claim, and the
claim is either derived in the chapter or supported by a record in the
source ledger. The part boundaries are the ones the manuscript gate
enforces: parts begin at chapters 1, 7, 13, 19, 26, 33 and 39.

The question of the book: **should the rules that govern a
machine-learning model be written by how the model is distributed, or by
whether the model can be audited at all?**

The answer the book reaches: by whether it can be audited at all. The
criteria follow from the structure of measurement itself, they apply
identically to a released model and a hosted one, and the difference the
distribution form makes is the cost of the audit rather than its content.
What the closed regime cannot do is not a pass; it is an absence of
evidence, and the book is careful to say so.

---

## Part I — The Question (chapters 1–6)

1. **The question, stated exactly.** The two axes that are available for
   writing a rule about a model, and why the book takes the second.
2. **The open and closed frame, and what it gets wrong.** The frame is
   about distribution, not about verifiability; it answers a question
   nobody asked.
3. **Three statuses.** PASS, FAIL, and UNVERIFIABLE, and why the third
   one carries the argument.
4. **What an audit is for.** The purposes an audit can serve, and the one
   that matters here.
5. **The claim.** The thesis in one page, with its conditions.
6. **The plan of the book.** The parts, the code, and how to read it.

## Part II — The Physics of Measurement (chapters 7–12)

7. **State and preparation.** What quantum mechanics says an experiment is:
   a preparation and a measurement.
8. **The Born rule.** A probability is a statement about an arrangement,
   and the arrangement is part of the claim. (E1)
9. **Gauge freedom.** Redundancy in the description, invariance of the
   observable, and the loop that carries what cannot be removed. (E3)
10. **Superposition and interference.** What a network actually does with
    features, and why the quantum vocabulary is the wrong one here. (E4)
11. **Contextuality.** No property without an arrangement; the deployed
    object is the arrangement. (E2)
12. **The ensemble and the correlator.** The quantum framing that fits, and
    the object it leaves us holding. (E6)

## Part III — The Five Criteria (chapters 13–18)

13. **From principle to criterion.** The rule of derivation: a criterion is
    a principle that has been made into a test with a number in it.
14. **C1, frame-independence.** Enumerate the redundancies; require
    blindness to them.
15. **C2, configuration fidelity.** The audited object is a configuration,
    and the hash is the test.
16. **C3, protocol attachment.** No number without its arrangement; the
    reproduction is the test.
17. **C4, interference.** The geometry as an audit target: the index, the
    margin, the smallest edit that flips a prediction.
18. **C5, the incident record.** The sequence of decisions, and the replay.

## Part IV — The Audit in Practice (chapters 19–25)

19. **The gauge group of a pipeline.** Where the redundancies come from in
    a real system.
20. **Enumerating the group.** Generators against the whole group, and why
    the distinction matters for a model that is not equivariant.
21. **What augmentation can and cannot repair.** The negative result: a
    feature that is predictive and gauge-variant cannot be averaged away.
22. **Measuring the interference.** From the weights to the finding: index,
    margin, and the one-token edit.
23. **The protocol and the reproduction.** Writing down the arrangement, and
    making another party's recomputation possible.
24. **The incident record and its replay.** Completeness, fidelity, and
    what a self-reported record is worth.
25. **The reference implementation.** The code, what it demonstrates, and
    the one-line result it produces.

## Part V — The Access Regime (chapters 26–32)

26. **Who may reach what.** The access question, stated as a question
    about arrangements rather than about disclosure.
27. **Three regimes.** Open, closed, and closed with access, audited
    against the same five criteria.
28. **Audit access without disclosure.** The cryptographic and the
    enclave-shaped arrangements. (E9)
29. **The cost of access.** Extraction and the protections against it, and
    the honest accounting of what an auditor can take.
30. **Auditing an ensemble rather than a checkpoint.** What the field
    theory suggests, and what it costs to ship. (E6)
31. **Who audits the auditors.** The field scan, and the gap it found. (E11)
32. **What an access regime must say.** The provisions that make the duty
    real rather than decorative.

## Part VI — The Rules (chapters 33–38)

33. **What a duty of verifiability looks like in law.** The shape of the
    instrument, before the content.
34. **The Union's law as it stands.** The documentation duties, the
    training summary, and the exception that turns on capability rather
    than on openness. (E10, E12)
35. **The standards that already exist.** The frameworks, and what each of
    them asks of a measurement.
36. **Writing a duty that can be enforced.** Testability, proportionality,
    and the burden of proof.
37. **What the duty must not say.** The traps: the presumption, the
    disclosure demand, the audit that verifies nothing.
38. **The political economy of an audit duty.** Who resists, who benefits,
    and what the incentives do to the evidence.

## Part VII — The Discipline (chapters 39–44)

39. **Load-bearing and decorative analogies.** The test, and the two
    examples on either side of it. (E7)
40. **The quantum-washing precedent.** What happens when the vocabulary
    outruns the structure.
41. **The epistemology of analogy.** How an analogy can carry a
    conclusion without an identity, and the conditions on it.
42. **What the audit cannot show.** Under-determination, the limits of the
    frame, and the honest end of the claim.
43. **How to be wrong about all of this.** The failure modes, and what
    evidence would refute the book's position.
44. **The position, stated.** The thesis again, in its final form, with the
    conditions under which it would change.
