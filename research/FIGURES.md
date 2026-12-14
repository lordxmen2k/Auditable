# The figures — Auditable

Eight figures. Each is computed from something in this repository, and the
code that computes it is in the repository. The chapter that carries a
figure is given; the caption is given with it, so that the caption and the
figure cannot drift apart.

The builder is build/make_figures.py. It writes figures/fig_*.pdf and
figures/fig_*.png, and it fails the build if a figure collides with
itself: the panel detector compares the text drawn against the panels
drawn, so an overflowing label is an error rather than a blemish.

Figures are included in a chapter as:

    \begin{figure}[H]
    \centering
    \includegraphics[width=\textwidth]{../figures/fig_name.pdf}
    \caption{The caption.}
    \label{fig:name}
    \end{figure}

The label must agree with the file name: fig_name.pdf is fig:name.

---

| file | chapter | what it shows | where the numbers come from |
|---|---|---|---|
| fig_gauge_group | 9 | the redundancy group: five generators, the thirty-two members they compose, and the seven-member generating set used for augmentation | the transform table in code/audit_lab.py |
| fig_criteria_sources | 13 | the five criteria against the principle each is derived from, and what each one measures | the ledger's findings E1 to E5 |
| fig_pipeline_drift | 20 | the distribution of confidence drift over the thirty-two group members, for the three pipelines | code/audit_lab.py, criterion C1 |
| fig_length_weight | 21 | the weight the three pipelines put on the character-length feature, beside the verdict of the gate | code/audit_lab.py, the three pipelines |
| fig_interference_geometry | 22 | the interference index of the model's strongest beliefs, the distance from the decision boundary, and the single-token edit that flips a prediction | code/audit_lab.py, criterion C4 |
| fig_regime_reach | 27 | what each of the three deployment regimes can reach, criterion by criterion | code/audit_lab.py, the regimes |
| fig_existing_duties | 34 | the duties that already exist, mapped onto the five criteria | the held AI Act articles and the verified standards |
| fig_criteria_matrix | 44 | the five criteria against the three regimes, with the three statuses | code/audit_lab.py, the report |

## The captions, as they are to be printed

**fig_gauge_group.** The five generators of the redundancy group, the
thirty-two members they compose, and the seven members of the generating
set used for augmentation. The group is the set of ways the same input can
be described twice.

**fig_criteria_sources.** Each of the five criteria against the principle
it is derived from. Three of the five come from the structure of
measurement; two come from the behaviour of the systems being audited.

**fig_pipeline_drift.** The drift in reported confidence produced by each
member of the redundancy group, for the three pipelines. The plain
pipeline and the augmented pipeline drift together; the remediated one
does not drift at all.

**fig_length_weight.** The weight each pipeline puts on the
character-length feature, beside the verdict of the gate on that pipeline.
Augmentation over the group does not reduce the weight, because the
feature carries signal about the label as well as signal about the
formatting.

**fig_interference_geometry.** The interference between the model's
strongest beliefs for different classes, the distance from the decision
boundary for each evaluation document, and the one-token edit that changes
a prediction.

**fig_regime_reach.** What each deployment regime lets an outside party
reach. The open regime reaches everything. The closed regime reaches the
behaviour and nothing else. The closed regime with audit access reaches
everything, at a cost that has to be paid.

**fig_existing_duties.** The duties that already exist, set against the
five criteria. The law has already asked for the protocol in four of the
five cases; what it has not asked for is the reproduction, or the access
that would make it possible.

**fig_criteria_matrix.** The five criteria against the three deployment
regimes, with the three statuses. The criteria do not change between
regimes. What changes is what the auditor can reach, and what cannot be
reached is not a pass.
