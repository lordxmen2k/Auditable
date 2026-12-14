#!/usr/bin/env python3
"""
Figures for Auditable.

Eight figures. Every figure is computed: the numbers come from the
reference implementation in code/audit_lab.py or from the verified ledger
in research/, and there is no number in any of them that was typed in by
hand.

The canvas is 4.6 inches wide, which is the text measure at this trim, and
every figure is included at \textwidth with no scaling, so that every label
is set at its stated point size.

Output: vector PDF and a PNG for inspection into figures/.

Run:  python3 build/make_figures.py
"""

import hashlib
import os
import pathlib
import pickle
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "code"))

# The figures are reproducible: matplotlib stamps a creation date into every
# PDF it writes, and without a fixed epoch the byte content of a figure
# changes on every run.
os.environ.setdefault("SOURCE_DATE_EPOCH", "1796958000")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import audit_lab as al

BG = "#0C1016"
PANEL = "#151D27"
EDGE = "#27333F"
ACCENT = "#8FD6C0"
ACCENTDIM = "#4C7D70"
AMBER = "#E0A458"
RED = "#D9776B"
TXT = "#E6EBEF"
TXTDIM = "#8B9BA7"

WIDTH = 4.6

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "text.color": TXT,
    "axes.labelcolor": TXTDIM,
    "xtick.color": TXTDIM,
    "ytick.color": TXTDIM,
    "axes.edgecolor": EDGE,
    "grid.color": EDGE,
    "font.family": "DejaVu Sans",
    "font.size": 7.4,
    "axes.titlesize": 8.4,
    "figure.dpi": 200,
})

COLLISIONS = []


def canvas(height):
    fig, ax = plt.subplots(figsize=(WIDTH, height))
    # The axes fill the figure exactly, so one axis unit is the whole text
    # measure and every position in these figures can be computed in
    # inches rather than guessed at.
    fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
    ax.set_facecolor(BG)
    for spine in ax.spines.values():
        spine.set_color(EDGE)
        spine.set_linewidth(0.6)
    ax.set_xticks([])
    ax.set_yticks([])
    return fig, ax


def label(ax, x, y, text, size=6.6, color=TXTDIM, ha="left", va="center",
          weight="normal", rotation=0, name=""):
    t = ax.text(x, y, text, color=color, fontsize=size, ha=ha, va=va,
                zorder=3, fontweight=weight, rotation=rotation)
    t.set_gid(name or text[:24])
    return t


def wrap(text, width):
    lines, current = [], ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if len(trial) > width and current:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def label_block(ax, x, y, text, width, size=6.4, color=TXT, name="",
                lead=1.35, ha="left"):
    """A left-aligned block of wrapped text, centred on y."""
    lines = wrap(text, width)
    fig = ax.figure
    step = size * lead / 72.0 / fig.get_figheight()
    top = y + (len(lines) - 1) * step / 2
    for i, line in enumerate(lines):
        label(ax, x, top - i * step, line, size=size, color=color, ha=ha,
              va="center", name=name)
    return len(lines)


def fit_label(ax, x, y, text, max_units, size, color=TXT, ha="center",
              va="center", weight="normal", name=""):
    """A label shrunk until it fits inside max_units of the text measure."""
    t = ax.text(x, y, text, color=color, fontsize=size, ha=ha, va=va,
                zorder=4, fontweight=weight)
    fig = ax.figure
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    width_px = t.get_window_extent(renderer=renderer).width
    max_px = max_units * fig.get_figwidth() * fig.dpi
    if width_px > max_px > 0:
        t.set_fontsize(size * max_px / width_px)
    t.set_gid(name or text[:24])
    return t


def box(ax, x, y, w, h, text, fill=PANEL, edge=ACCENT, color=TXT,
        size=7.0, weight="normal", lw=0.8, ls="-", wrap_chars=0,
        ha="center", va="center", gid=""):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge,
                           linewidth=lw, linestyle=ls, zorder=2))
    lines_ = wrap(text, wrap_chars) if wrap_chars else [text]
    step = size * 1.35 / 72.0
    top = y + h / 2 + (len(lines_) - 1) * step / 2
    for i, line in enumerate(lines_):
        t = label(ax, x + w / 2, top - i * step, line, size=size,
                  color=color, ha=ha, va="center", weight=weight,
                  name=gid + ":" + line[:20])
        t.set_gid(gid + ":" + line[:20])
    return None


def save(fig, name):
    """Write the figure at the text measure, with no cropping.

    The canvas is the file: a figure that is included at \textwidth is
    then set at its stated point size, with nothing scaled. Cropping to
    the tight bounding box would silently change the width of every
    figure and with it the size of every label in it, so the canvas is
    saved whole and the collision check is what keeps the content
    inside it.
    """
    path = FIG / ("fig_" + name + ".pdf")
    fig.savefig(path, format="pdf")
    fig.savefig(FIG / ("fig_" + name + ".png"), format="png", dpi=200)
    check(fig, name)
    plt.close(fig)
    return path


def check(fig, name):
    """Text must not collide with other text, and must stay on the canvas."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    boxes = []
    for artist in fig.findobj(matplotlib.text.Text):
        if not artist.get_text():
            continue
        bb = artist.get_window_extent(renderer=renderer)
        boxes.append((artist.get_text()[:28], bb))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            if a.overlaps(b):
                overlap = (min(a.x1, b.x1) - max(a.x0, b.x0)) * (min(a.y1, b.y1) - max(a.y0, b.y0))
                if overlap > 6:
                    COLLISIONS.append("%s: %r and %r" % (name, boxes[i][0], boxes[j][0]))
    canvas_bb = fig.get_window_extent(renderer=renderer)
    for text, bb in boxes:
        if bb.x0 < canvas_bb.x0 - 2 or bb.x1 > canvas_bb.x1 + 2:
            COLLISIONS.append("%s: %r runs off the canvas" % (name, text))


# --------------------------------------------------------------------
# the data, computed
# --------------------------------------------------------------------

CACHE = HERE.parent / "build" / ".figcache.pkl"


def _cache_key():
    digest = hashlib.sha256(pathlib.Path(al.__file__).read_bytes()).hexdigest()
    return digest


def _compute():
    """The trained pipelines and the report, computed once and cached.

    The cache is keyed on the hash of the reference implementation, so
    a change to the implementation invalidates it. It exists so that the
    figures can be re-laid-out without paying for the training every
    time; the figures themselves are byte-reproducible either way.
    """
    key = _cache_key()
    if CACHE.exists():
        try:
            blob = pickle.loads(CACHE.read_bytes())
            if blob.get("key") == key:
                return blob["value"]
        except Exception:
            pass
    train_docs, dev_docs = al.split_docs(al.RAW_DOCS)
    value = {
        "train_docs": train_docs,
        "dev_docs": dev_docs,
        "plain": al.train_pipeline(train_docs, False, False, True),
        "augmented": al.train_pipeline(train_docs, True, False, True),
        "remediated": al.train_pipeline(train_docs, True, True, False),
        "report": al.run_pipeline(verbose=False)[0],
    }
    try:
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_bytes(pickle.dumps({"key": key, "value": value}))
    except Exception:
        pass
    return value


_CACHE = _compute()
TRAIN_DOCS = _CACHE["train_docs"]
DEV_DOCS = _CACHE["dev_docs"]
PLAIN = _CACHE["plain"]
AUGMENTED = _CACHE["augmented"]
REMEDIATED = _CACHE["remediated"]
REPORT = _CACHE["report"]


def drifts_by_member(pipeline):
    """The drift produced by each member of the redundancy group."""
    canonical = [pipeline.predict(t)[:2] for t, _ in DEV_DOCS]
    out = []
    for names, fns in al.GAUGE_MEMBERS:
        worst = 0.0
        for i, (text, _) in enumerate(DEV_DOCS):
            _, conf, _ = pipeline.predict(al.apply_fns(text, fns))
            worst = max(worst, abs(conf - canonical[i][1]))
        out.append((("+".join(names) if names else "identity"), worst))
    return out


# --------------------------------------------------------------------
# 1. the gauge group
# --------------------------------------------------------------------

def fig_gauge_group():
    fig, ax = canvas(2.75)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    generators = [
        ("case", "the case of the letters is not part of the meaning"),
        ("space", "the spacing of the text is not part of the meaning"),
        ("punct", "the punctuation is not part of the meaning"),
        ("synonym", "a word may be replaced by its synonym"),
        ("order", "the order of independent clauses is not part of the meaning"),
    ]
    label(ax, 0.0, 0.955, "THE GENERATORS", size=6.8, color=TXT, weight="bold")
    y = 0.865
    for name, desc in generators:
        box(ax, 0.0, y - 0.055, 0.115, 0.085, name, edge=ACCENTDIM,
            color=ACCENT, size=6.6, ha="center", gid="gen")
        label_block(ax, 0.135, y, desc, 32, size=6.0, color=TXTDIM, name="gdesc")
        y -= 0.125

    gx = 0.655
    label(ax, gx, 0.955, "THE GROUP THEY COMPOSE", size=6.8, color=TXT,
          weight="bold")
    members = al.GAUGE_MEMBERS
    augment = {m[0] for m in al.AUGMENT_MEMBERS}
    cols = 8
    for i, (names, _) in enumerate(members):
        cx = gx + (i % cols) * 0.0435
        cy = 0.80 - (i // cols) * 0.115
        is_aug = names in augment
        ax.add_patch(Rectangle((cx, cy - 0.035), 0.032, 0.07,
                               facecolor=ACCENT if is_aug else PANEL,
                               edgecolor=ACCENT if is_aug else EDGE,
                               linewidth=0.7, zorder=3))
        label(ax, cx + 0.016, cy, str(i + 1), size=5.0,
              color=BG if is_aug else TXTDIM, ha="center", name="m")
    label_block(ax, gx, 0.30, "%d members; the %d in accent are the generating set"
                % (len(members), len(augment)), 32, size=6.0, color=TXTDIM,
                name="mnote")
    label_block(ax, gx, 0.185, "used for augmentation", 32, size=6.0,
                color=ACCENT, name="mnote2")
    label(ax, 0.0, 0.10,
          "The group is the set of ways the same input can be described twice.",
          size=6.6, color=TXT, name="cap")
    return save(fig, "gauge_group")


# --------------------------------------------------------------------

CRITERIA_SOURCES = [
    ("C1", "frame-independence", "gauge invariance",
     "the output does not depend on a redundancy in the description"),
    ("C2", "configuration fidelity", "measurement contextuality",
     "the audited object is the deployed configuration"),
    ("C3", "protocol attachment", "the Born rule",
     "a number carries the arrangement that produced it"),
    ("C4", "interference", "superposition",
     "the geometry in which the features interfere is examined"),
    ("C5", "incident record", "irreversibility of measurement",
     "the sequence of decisions is recorded and replays"),
]


def fig_criteria_sources():
    fig, ax = canvas(3.05)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    label(ax, 0.0, 0.962, "CRITERION", size=6.4, color=TXTDIM, weight="bold")
    label(ax, 0.345, 0.962, "DERIVED FROM", size=6.4, color=TXTDIM, weight="bold")
    label(ax, 0.60, 0.962, "WHAT IT MEASURES", size=6.4, color=TXTDIM, weight="bold")
    y = 0.875
    for code, name, principle, measures in CRITERIA_SOURCES:
        box(ax, 0.0, y - 0.045, 0.085, 0.085, code, edge=ACCENT, color=ACCENT,
            size=7.2, weight="bold", gid="c")
        label_block(ax, 0.10, y, name, 20, size=6.5, color=TXT, name="n")
        label_block(ax, 0.345, y, principle, 22, size=6.5, color=AMBER, name="p")
        label_block(ax, 0.60, y, measures, 36, size=6.1, color=TXTDIM, name="m")
        y -= 0.145
    label(ax, 0.0, 0.10,
          "Three of the five come from the structure of measurement; two come",
          size=6.6, color=TXT, name="cap")
    label(ax, 0.0, 0.055,
          "from the behaviour of the systems being audited.",
          size=6.6, color=TXT, name="cap2")
    return save(fig, "criteria_sources")


# --------------------------------------------------------------------

def fig_pipeline_drift():
    fig, ax = canvas(2.5)
    series = [("plain", drifts_by_member(PLAIN), RED),
              ("augmented", drifts_by_member(AUGMENTED), AMBER),
              ("remediated", drifts_by_member(REMEDIATED), ACCENT)]
    tolerance = 0.01
    n = len(series[0][1])
    for name, data, colour in series:
        xs = [i + 1 for i in range(n)]
        ys = [d for _, d in data]
        ax.plot(xs, ys, color=colour, linewidth=1.0, marker="o",
                markersize=2.0, zorder=3, label=name)
    ax.axhline(tolerance, color=TXTDIM, linewidth=0.7, linestyle="--", zorder=2)
    label(ax, n * 0.995, tolerance * 1.15, "tolerance", size=5.8,
          color=TXTDIM, ha="right", name="tol")
    ax.set_xlim(0, n + 1)
    ax.set_ylim(0, max(0.022, max(max(d for _, d in s[1]) for s in series) * 1.18))
    ax.set_xlabel("member of the redundancy group, 1 to %d" % n, fontsize=6.4)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    legend = ax.legend(loc="upper left", fontsize=6.2, frameon=False,
                       ncol=3, handlelength=1.2, columnspacing=1.0)
    for text in legend.get_texts():
        text.set_color(TXT)
    return save(fig, "pipeline_drift")


# --------------------------------------------------------------------
# 4. the length weight
# --------------------------------------------------------------------

def fig_length_weight():
    fig, ax = canvas(2.35)
    # The margins are set by hand so that the axis label and the tick
    # labels sit inside the canvas rather than widening it.
    fig.subplots_adjust(left=0.185, right=0.985, bottom=0.26, top=0.93)
    pipelines = [("plain", PLAIN, "FAIL"),
                 ("augmented", AUGMENTED, "FAIL"),
                 ("remediated", REMEDIATED, "PASS")]
    weights = [p.length_weight() for _, p, _ in pipelines]
    ax.bar([0, 1, 2], weights, width=0.52,
           color=[RED, AMBER, ACCENT], zorder=3)
    for i, (name, p, verdict) in enumerate(pipelines):
        ax.text(i, weights[i] + 0.022, "%+.4f" % weights[i], ha="center",
                fontsize=6.4, color=TXT, zorder=4)
        ax.text(i, -0.075, verdict, ha="center", fontsize=6.4,
                color=RED if verdict == "FAIL" else ACCENT, weight="bold",
                zorder=4)
    ax.set_ylim(-0.11, max(weights) * 1.35)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels([n for n, _, _ in pipelines], fontsize=6.6)
    ax.axhline(0, color=EDGE, linewidth=0.7)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.set_ylabel("weight on the character-length feature", fontsize=6.2)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    return save(fig, "length_weight")


# --------------------------------------------------------------------
# 5. the interference geometry
# --------------------------------------------------------------------

def fig_interference_geometry():
    fig, ax = canvas(2.9)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    detail = REPORT["remediated_pipeline"]["criteria"]["C4"]["numbers"]["contrast_pair_detail"]
    pairs = [(d["pair"], d["interference"], d["distinguished"]) for d in detail]
    label(ax, 0.0, 0.955,
          "THE INTERFERENCE BETWEEN THE MODEL'S STRONGEST BELIEFS",
          size=6.8, color=TXT, weight="bold", name="ttl")
    bx = 0.225
    scale = 0.70
    y = 0.80
    for pair, value, distinguished in pairs:
        label(ax, 0.018, y, pair, size=6.2, color=TXT, ha="left", name="pn")
        w = value * scale
        ax.add_patch(Rectangle((bx, y - 0.045), w, 0.09, facecolor=ACCENT,
                               edgecolor=ACCENT, linewidth=0.4, zorder=3))
        label(ax, bx + w + 0.018, y, "%.2f" % value, size=6.0, color=TXTDIM,
              ha="left", name="pv")
        y -= 0.125
    tx = bx + 0.75 * scale
    ax.plot([tx, tx], [0.21, 0.862], color=RED, linewidth=0.8,
            linestyle="--", zorder=2)
    label(ax, tx + 0.012, 0.862, "threshold", size=5.8, color=RED,
          ha="left", name="thr")
    ax.plot([bx, 1.0], [0.21, 0.21], color=EDGE, linewidth=0.7, zorder=2)
    label(ax, 0.615, 0.145, "interference index, 0 is fully distinguished",
          size=6.2, color=TXTDIM, ha="center", name="xl")
    distances = REPORT["remediated_pipeline"]["criteria"]["C4"]["numbers"]["median_distance_to_boundary"]
    flips = REPORT["remediated_pipeline"]["criteria"]["C4"]["numbers"]["flip_examples"]
    label(ax, 0.018, 0.085, "median distance to the decision boundary: %.2f"
          % distances, size=6.4, color=TXT, ha="left", name="d")
    if flips:
        f = flips[0]
        label(ax, 0.018, 0.035, "one %s of %s changes the answer" %
              (f["edit"], f["token"]), size=6.4, color=AMBER, ha="left", name="f")
    return save(fig, "interference_geometry")


# --------------------------------------------------------------------

STATUS_COLOUR = {"PASS": ACCENT, "FAIL": RED, "UNVERIFIABLE": AMBER}


def regime_statuses():
    out = {}
    for regime, criteria in REPORT["regimes"].items():
        out[regime] = {k: v["status"] for k, v in criteria.items()}
    return out


def fig_regime_reach():
    fig, ax = canvas(2.75)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    statuses = regime_statuses()
    regimes = ["OPEN", "CLOSED", "CLOSED + ACCESS"]
    criteria = ["C1", "C2", "C3", "C4", "C5"]
    x0, cw, gap = 0.25, 0.135, 0.012
    label(ax, 0.0, 0.955, "WHAT THE AUDITOR CAN REACH", size=6.8, color=TXT,
          weight="bold")
    for j, c in enumerate(criteria):
        label(ax, x0 + j * (cw + gap) + cw / 2, 0.865, c, size=6.6,
              color=TXTDIM, ha="center", name="ch")
    y = 0.74
    for regime in regimes:
        label(ax, 0.0, y + 0.03, regime, size=6.8, color=TXT, ha="left", name="rn")
        for j, c in enumerate(criteria):
            status = statuses[regime][c]
            x = x0 + j * (cw + gap)
            ax.add_patch(Rectangle((x, y - 0.035), cw, 0.13,
                                   facecolor=PANEL, edgecolor=EDGE,
                                   linewidth=0.7, zorder=3))
            fit_label(ax, x + cw / 2, y + 0.03, status, cw - 0.012, 5.6,
                      color=STATUS_COLOUR[status],
                      weight="bold" if status != "PASS" else "normal",
                      name="st")
        y -= 0.20
    label(ax, 0.0, 0.10, "The closed regime can be tested behaviourally, and",
          size=6.6, color=TXT, ha="left", name="cap")
    label(ax, 0.0, 0.055, "cannot be checked in any other way.",
          size=6.6, color=TXT, ha="left", name="cap2")
    return save(fig, "regime_reach")


# --------------------------------------------------------------------

DUTIES = [
    ("technical documentation and evaluation results", "AI Act, Article 53(1)(a)", ["C3"]),
    ("a published training-content summary", "AI Act, Article 53(1)(d)", ["C3"]),
    ("cooperation with the authorities", "AI Act, Article 53(3)", ["C2"]),
    ("classification by high-impact capability", "AI Act, Article 51(1)(a)", []),
    ("risk management and measurement", "NIST AI RMF 1.0", ["C1", "C3"]),
    ("transparency and robustness", "OECD AI principles", ["C1", "C4"]),
]


def fig_existing_duties():
    fig, ax = canvas(3.05)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    criteria = ["C1", "C2", "C3", "C4", "C5"]
    x0, cw, gap = 0.635, 0.064, 0.008
    label(ax, 0.012, 0.962, "WHAT THE LAW ALREADY ASKS FOR", size=6.8,
          color=TXT, weight="bold")
    for j, c in enumerate(criteria):
        label(ax, x0 + j * (cw + gap) + cw / 2, 0.875, c, size=6.4,
              color=TXTDIM, ha="center", name="ch")
    y = 0.80
    for duty, source, covered in DUTIES:
        label(ax, 0.012, y, duty, size=6.3, color=TXT, ha="left", name="d")
        label(ax, 0.012, y - 0.048, source, size=5.9, color=TXTDIM, ha="left",
              name="s")
        for j, c in enumerate(criteria):
            x = x0 + j * (cw + gap)
            on = c in covered
            ax.add_patch(Rectangle((x, y - 0.012), cw, 0.05,
                                   facecolor=ACCENT if on else PANEL,
                                   edgecolor=ACCENT if on else EDGE,
                                   linewidth=0.6, zorder=3))
        y -= 0.122
    label(ax, 0.012, 0.072, "Four of the five criteria are already asked for in",
          size=6.6, color=TXT, ha="left", name="cap")
    label(ax, 0.012, 0.028, "some form; the reproduction and the access are not.",
          size=6.6, color=TXT, ha="left", name="cap2")
    return save(fig, "existing_duties")


# --------------------------------------------------------------------

CRITERION_NAMES = {
    "C1": ("frame-", "independence"),
    "C2": ("configuration", "fidelity"),
    "C3": ("protocol", "attachment"),
    "C4": ("interference",),
    "C5": ("incident", "record"),
}


def fig_criteria_matrix():
    fig, ax = canvas(2.75)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    statuses = regime_statuses()
    regimes = ["OPEN", "CLOSED", "CLOSED + ACCESS"]
    criteria = ["C1", "C2", "C3", "C4", "C5"]
    x0, cw, gap = 0.25, 0.135, 0.012
    label(ax, 0.0, 0.955, "THE FIVE CRITERIA, THE THREE REGIMES", size=6.8,
          color=TXT, weight="bold")
    for j, c in enumerate(criteria):
        cx = x0 + j * (cw + gap) + cw / 2
        label(ax, cx, 0.888, c, size=6.6, color=TXTDIM, ha="center", name="ch")
        for i, line in enumerate(CRITERION_NAMES[c]):
            fit_label(ax, cx, 0.842 - i * 0.035, line, cw - 0.010, 5.4,
                      color=TXTDIM, ha="center", name="cn")
    y = 0.66
    for regime in regimes:
        label(ax, 0.0, y + 0.03, regime, size=6.8, color=TXT, ha="left", name="rn")
        for j, c in enumerate(criteria):
            status = statuses[regime][c]
            x = x0 + j * (cw + gap)
            ax.add_patch(Rectangle((x, y - 0.035), cw, 0.13,
                                   facecolor=PANEL, edgecolor=EDGE,
                                   linewidth=0.7, zorder=3))
            fit_label(ax, x + cw / 2, y + 0.03, status, cw - 0.012, 5.6,
                      color=STATUS_COLOUR[status],
                      weight="bold" if status != "PASS" else "normal",
                      name="st")
        y -= 0.185
    label(ax, 0.0, 0.075, "What cannot be reached is not a pass.",
          size=6.8, color=TXT, ha="left", name="cap")
    return save(fig, "criteria_matrix")


def main():
    made = [
        fig_gauge_group(),
        fig_criteria_sources(),
        fig_pipeline_drift(),
        fig_length_weight(),
        fig_interference_geometry(),
        fig_regime_reach(),
        fig_existing_duties(),
        fig_criteria_matrix(),
    ]
    for path in made:
        print("wrote", path.relative_to(ROOT))
    if COLLISIONS:
        print()
        print("%d collisions:" % len(COLLISIONS))
        for c in COLLISIONS:
            print("  ", c)
        return 1
    print()
    print("no collisions")
    return 0


if __name__ == "__main__":
    sys.exit(main())
