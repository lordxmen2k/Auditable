#!/usr/bin/env python3
"""
Figures for "The Verifiability Gap".

Twenty-two figures. Every figure is computed. There are no screenshots, no
hand-drawn artefacts, and no number in any of them that is not read from the
verified ledger in research/, computed from the rule set in
code/access_ledger.py, or computed from values stated on the figure itself.

The canvas is 4.6 inches wide, which is the text measure at this trim, and
every figure is included at \textwidth with no scaling, so that every label is
set at its stated point size.

Output: vector PDF into ../figures/.

Run:  python3 build/make_figures.py
"""

import os
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
FIG = ROOT / "figures"
FIG.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT / "code"))

# The figures are reproducible: matplotlib stamps a creation date into every
# PDF it writes, and without a fixed epoch the byte content of a figure
# changes on every run, so a rebuild leaves the repository dirty for no
# reason. The epoch is the book's own facts date.
os.environ.setdefault("SOURCE_DATE_EPOCH", "1796958000")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, Rectangle

import access_ledger as al

BG = "#0C1016"
PANEL = "#151D27"
EDGE = "#27333F"
ACCENT = "#8FD6C0"
ACCENTDIM = "#4C7D70"
AMBER = "#E0A458"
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


def canvas(height):
    fig, ax = plt.subplots(figsize=(WIDTH, height))
    ax.set_facecolor(BG)
    for spine in ax.spines.values():
        spine.set_color(EDGE)
        spine.set_linewidth(0.6)
    return fig, ax


LAST_FIG = {}


def save(fig, name):
    path = FIG / ("fig_" + name + ".pdf")
    fig.savefig(path, format="pdf", bbox_inches="tight", pad_inches=0.02)
    LAST_FIG[name] = fig
    return path


def arrow(ax, x1, y1, x2, y2, color=ACCENT, lw=0.9, style="-|>", ms=5, z=4):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style,
                                 mutation_scale=ms, color=color, linewidth=lw,
                                 zorder=z))


def label(ax, x, y, text, size=6.6, color=TXTDIM, ha="left", va="center",
          weight="normal", rotation=0):
    ax.text(x, y, text, color=color, fontsize=size, ha=ha, va=va,
            zorder=3, fontweight=weight, rotation=rotation)


def box(ax, x, y, w, h, text, fill=PANEL, edge=ACCENT, color=TXT,
        size=7.0, weight="normal", lw=0.8, ls="-", wrap=0,
        ha="center", va="center"):
    """
    A panel with a caption. When wrap is given it is the number of
    characters per line, and the text is broken to that measure; the
    caption is then centred in the panel, which is why the caller is
    expected to size the panel to the text it puts in it.
    """
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge,
                           linewidth=lw, linestyle=ls, zorder=3))
    if wrap:
        lines = []
        current = ""
        for word in text.split(" "):
            trial = word if not current else current + " " + word
            if len(trial) > wrap and current:
                lines.append(current)
                current = word
            else:
                current = trial
        if current:
            lines.append(current)
        text = "\n".join(lines)
    ax.text(x + w / 2, y + h / 2, text, ha=ha, va=va, color=color,
            fontsize=size, fontweight=weight, zorder=4, linespacing=1.35)


def blank():
    fig, ax = canvas(1.0)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    return fig, ax


def jurisdiction_order():
    return [j.key for j in al.JURISDICTIONS]


def profile_layers(jur, profile="frontier", distribution="weights"):
    return al.access(jur, profile, distribution).layers


# ---------------------------------------------------------------------
#  Part I
# ---------------------------------------------------------------------

def fig_openness_ladder():
    """Three tests, and the elements each one requires."""
    rows = [
        ("licence_freedom", "a four-freedom licence", "licence"),
        ("parameters", "the parameters, weights", "III"),
        ("architecture_information", "architecture information", "III"),
        ("usage_information", "usage information", "-"),
        ("code", "the complete source code", "II"),
        ("data_information", "data information", "I"),
        ("preferred_form", "the preferred form", "-"),
    ]
    osi = al.OSI_REQUIRED
    eu = al.EU_53_2_REQUIRED
    fig, ax = canvas(3.4)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.96, "The three tests, and what each one requires",
          size=8.2, color=TXT, weight="bold")
    for x, text in ((0.62, "OSI"), (0.76, "Art. 53(2)"), (0.92, "MOF")):
        label(ax, x, 0.90, text, size=6.6, color=ACCENT, ha="center",
              weight="bold")
    label(ax, 0.02, 0.90, "the element", size=6.6, color=ACCENT)
    y = 0.83
    for key, desc, mof in rows:
        label(ax, 0.02, y, desc, size=6.4, color=TXT)
        for x, test in ((0.62, osi), (0.76, eu)):
            mark = "yes" if key in test else "no"
            colour = ACCENT if mark == "yes" else TXTDIM
            label(ax, x, y, mark, size=6.3, color=colour, ha="center")
        label(ax, 0.92, y, mof, size=6.1, color=TXTDIM, ha="center")
        y -= 0.075
    label(ax, 0.02, y - 0.01,
          "The carve-out of the law asks for a licence and for the weights to be "
          "public;", size=6.3, color=AMBER)
    label(ax, 0.02, y - 0.055,
          "it does not ask for the code or the data, which the definition does.",
          size=6.3, color=AMBER)
    label(ax, 0.02, y - 0.115,
          "A release of weights under a permissive licence therefore satisfies the "
          "law's test,", size=6.3, color=TXTDIM)
    label(ax, 0.02, y - 0.160,
          "and is not open-source AI by the definition.", size=6.3, color=TXTDIM)
    return save(fig, "openness_ladder")


def fig_duty_levels():
    """The four levels of regulatory force, and who sits where."""
    levels = [
        (5, "a binding statute reaching model release itself"),
        (4, "a binding statute with enforcement powers and thresholds"),
        (3, "a binding statute with obligations"),
        (2, "binding duties inside existing law"),
        (1, "a non-binding strategy or framework"),
        (0, "no AI-specific instrument"),
    ]
    fig, ax = canvas(3.4)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.96, "Four kinds of instrument, six degrees of force",
          size=8.2, color=TXT, weight="bold")
    y = 0.91
    for value, text in levels:
        colour = ACCENT if value >= 3 else ACCENTDIM
        box(ax, 0.02, y - 0.085, 0.17, 0.075, "degree " + str(value),
            fill=PANEL, edge=colour, color=colour, size=6.6)
        label(ax, 0.22, y - 0.047, text, size=6.5, color=TXT)
        holders = [j.key for j in al.JURISDICTIONS if j.degree == value]
        if holders:
            label(ax, 0.22, y - 0.082, ", ".join(holders), size=6.1,
                  color=TXTDIM)
        y -= 0.135
    label(ax, 0.02, 0.09,
          "Only the first two kinds can gate a release. A code of conduct binds",
          size=6.3, color=AMBER)
    label(ax, 0.02, 0.04,
          "by consent, and a strategy binds nobody at all.", size=6.3, color=AMBER)
    return save(fig, "duty_levels")


def fig_access_layers():
    """The six layers, the scale, and the mean control over each."""
    means = []
    for i, layer in enumerate(al.LAYERS):
        vals = []
        for jur in al.JURISDICTION_BY_KEY:
            vals.append(profile_layers(jur)[i])
        means.append(float(np.mean(vals)))
    fig, ax = canvas(2.6)
    names = [l.replace("_", " ") for l in al.LAYERS]
    x = np.arange(len(al.LAYERS))
    ax.bar(x, means, color=ACCENTDIM, edgecolor=ACCENT, linewidth=0.8, width=0.62)
    for xi, value in zip(x, means):
        label(ax, xi, value + 0.30, "{0:.2f}".format(value), size=6.4,
              color=TXT, ha="center")
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=6.3)
    ax.set_ylim(0, 5.4)
    ax.set_ylabel("mean control, 0 to 5", fontsize=6.6)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    label(ax, -0.42, 4.9, "5 prohibited", size=6.0, color=TXTDIM)
    label(ax, -0.42, 4.35, "4 licensed", size=6.0, color=TXTDIM)
    label(ax, -0.42, 3.8, "3 gated or on request", size=6.0, color=TXTDIM)
    label(ax, -0.42, 3.25, "2 a published duty", size=6.0, color=TXTDIM)
    label(ax, -0.42, 2.7, "1 voluntary", size=6.0, color=TXTDIM)
    label(ax, -0.42, 2.15, "0 untouched", size=6.0, color=TXTDIM)
    ax.set_title("Where the law puts its hand, averaged over the survey",
                 color=TXT, pad=8)
    return save(fig, "access_layers")


# ---------------------------------------------------------------------
#  Part II
# ---------------------------------------------------------------------

def fig_revocability():
    """A capability over time, and whether the regulator can take it back."""
    t = np.linspace(0, 10, 400)
    hosted = np.where(t < 5.0, 1.0, 0.0)
    released = np.ones_like(t)
    fig, ax = canvas(2.4)
    ax.plot(t, hosted, color=ACCENT, linewidth=1.6, label="hosted service")
    ax.plot(t, released, color=AMBER, linewidth=1.6, label="released weights")
    ax.axvline(5.0, color=TXTDIM, linewidth=0.6, linestyle=(0, (3, 3)))
    label(ax, 5.1, 0.55, "the regulator acts", size=6.4, color=TXTDIM)
    ax.set_ylim(-0.06, 1.12)
    ax.set_xlim(0, 10)
    ax.set_xlabel("time", fontsize=6.6)
    ax.set_ylabel("capability available to the user", fontsize=6.6)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    ax.legend(fontsize=6.4, loc="center right", facecolor=PANEL,
              edgecolor=EDGE, labelcolor=TXT)
    ax.set_title("The same capability, two ways of delivering it", color=TXT, pad=8)
    return save(fig, "revocability")


def fig_control_point():
    """The chain, and the four points at which a law can attach."""
    stages = ["training", "weights", "publication", "deployment", "use"]
    rows = [
        ("training", "nothing attaches", ""),
        ("the weights", "the classification test", "a release gate"),
        ("publication", "a freeze on the release", "and a daily fine"),
        ("deployment", "a framework of duties", "an incident report"),
        ("use", "nothing attaches", ""),
    ]
    fig, ax = canvas(2.8)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.95, "Four points at which a law can attach",
          size=8.2, color=TXT, weight="bold")
    x = 0.02
    width = 0.16
    for i, stage in enumerate(stages):
        fill = PANEL
        edge = ACCENT if stage in ("weights", "publication") else EDGE
        box(ax, x, 0.74, width, 0.14, stage, fill=fill, edge=edge,
            color=TXT if edge == ACCENT else TXTDIM, size=6.6, ha="center")
        if i < len(stages) - 1:
            arrow(ax, x + width, 0.81, x + width + 0.03, 0.81, color=ACCENTDIM)
        x += width + 0.03
    label(ax, 0.02, 0.695, "the release is irreversible", size=6.3,
          color=AMBER)
    label(ax, 0.56, 0.695, "the service is revocable", size=6.3, color=ACCENT)
    y = 0.545
    for moment, instrument, effect in rows:
        label(ax, 0.02, y, moment, size=6.4, color=TXT)
        label(ax, 0.30, y, instrument, size=6.4, color=ACCENT)
        if effect:
            label(ax, 0.62, y, effect, size=6.4, color=TXTDIM)
        y -= 0.075
    label(ax, 0.02, 0.14,
          "A regulator can supervise a service after the fact. It cannot reach "
          "the weights", size=6.3, color=AMBER)
    label(ax, 0.02, 0.075,
          "once they are out, so it regulates the moment before they are.",
          size=6.3, color=AMBER)
    return save(fig, "control_point")


def fig_chokepoint():
    """The two mirror cases."""
    fig, ax = canvas(2.8)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.94, "The chokepoint principle, twice", size=8.2,
          color=TXT, weight="bold")
    label(ax, 0.02, 0.84, "cryptography", size=7.0, color=ACCENT, weight="bold")
    box(ax, 0.02, 0.68, 0.26, 0.12, "the secret\nirreversible", fill=PANEL,
        edge=ACCENTDIM, size=6.4, ha="center")
    arrow(ax, 0.28, 0.74, 0.42, 0.74, color=ACCENTDIM)
    box(ax, 0.42, 0.68, 0.26, 0.12, "custody of the key\nreversible",
        fill=PANEL, edge=ACCENT, size=6.4, ha="center")
    label(ax, 0.72, 0.74, "gated here", size=6.4, color=AMBER)
    label(ax, 0.02, 0.56, "artificial intelligence", size=7.0, color=ACCENT,
          weight="bold")
    box(ax, 0.02, 0.40, 0.26, 0.12, "the capability\nirreversible",
        fill=PANEL, edge=ACCENTDIM, size=6.4, ha="center")
    arrow(ax, 0.28, 0.46, 0.42, 0.46, color=ACCENTDIM)
    box(ax, 0.42, 0.40, 0.26, 0.12, "the weight release\nreversible",
        fill=PANEL, edge=ACCENT, size=6.4, ha="center")
    label(ax, 0.72, 0.46, "gated here", size=6.4, color=AMBER)
    label(ax, 0.02, 0.285,
          "The state gates the nearest reversible chokepoint. Where the secret",
          size=6.4, color=TXT)
    label(ax, 0.02, 0.235,
          "could not be gated, the custody of it was. Where the capability can be",
          size=6.4, color=TXT)
    label(ax, 0.02, 0.185,
          "gated, the publication of it is.", size=6.4, color=TXT)
    label(ax, 0.02, 0.115,
          "The capacity to act is therefore spent on the artefact that could",
          size=6.3, color=AMBER)
    label(ax, 0.02, 0.065,
          "already be checked, and not on the one that could not.", size=6.3,
          color=AMBER)
    return save(fig, "chokepoint")


# ---------------------------------------------------------------------
#  Part III
# ---------------------------------------------------------------------

def _ramp(t):
    """From the panel colour to the accent, for a heat map on a dark ground."""
    c0 = np.array([0x15, 0x1D, 0x27]) / 255.0
    c1 = np.array([0x8F, 0xD6, 0xC0]) / 255.0
    c = c0 + (c1 - c0) * t
    return tuple(c)


def fig_duty_matrix():
    """Jurisdiction by layer, as a heat map from the rule set."""
    order = jurisdiction_order()
    data = np.zeros((len(order), len(al.LAYERS)))
    for i, jur in enumerate(order):
        data[i] = profile_layers(jur)
    fig, ax = canvas(5.1)
    ax.set_xlim(0, len(al.LAYERS))
    ax.set_ylim(0, len(order))
    ax.axis("off")
    for i in range(len(order)):
        for j in range(len(al.LAYERS)):
            value = data[i, j]
            ax.add_patch(Rectangle((j + 0.06, len(order) - i - 0.94), 0.88, 0.88,
                                   facecolor=_ramp(value / 5.0), edgecolor=EDGE,
                                   linewidth=0.4, zorder=2))
            if value > 0:
                label(ax, j + 0.5, len(order) - i - 0.5, str(int(value)),
                      size=6.0, color="#101418" if value >= 3 else TXT,
                      ha="center")
        label(ax, -0.06, len(order) - i - 0.5, order[i], size=6.0, color=TXT,
              ha="right")
    for j, layer in enumerate(al.LAYERS):
        label(ax, j + 0.5, len(order) + 0.30, layer.replace("_", " "), size=6.0,
              color=TXTDIM, ha="center")
    label(ax, -0.06, len(order) + 0.02, "", size=6.0, color=TXTDIM)
    label(ax, 0.10, -0.30, "0 untouched", size=6.0, color=TXTDIM)
    label(ax, 1.70, -0.30, "3 gated or on request", size=6.0, color=TXTDIM)
    label(ax, 3.70, -0.30, "5 prohibited", size=6.0, color=TXTDIM)
    label(ax, 0.0, len(order) + 1.05,
          "Control over each layer, for a frontier publisher of open weights",
          size=8.0, color=TXT, weight="bold")
    return save(fig, "duty_matrix")


def fig_instrument_tree():
    """The instruments, and where each one attaches."""
    kinds = ["statute", "delegated", "voluntary", "framework", "guideline",
             "policy", "strategy", "charter", "treaty", "bill"]
    short = {"voluntary": "vol.", "framework": "fw", "guideline": "guide",
             "policy": "policy", "strategy": "strat.", "charter": "charter",
             "treaty": "treaty", "bill": "bill", "statute": "statute",
             "delegated": "deleg."}
    fig, ax = canvas(4.4)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.975, "Every instrument in the rule set, and where it attaches",
          size=8.0, color=TXT, weight="bold")
    cols = [(0.14, "statute"), (0.26, "deleg."), (0.38, "vol./fw"),
            (0.50, "guide"), (0.62, "policy"), (0.74, "other"), (0.88, "moment")]
    for x, text in cols:
        label(ax, x, 0.935, text, size=6.2, color=ACCENT, ha="center")
    y = 0.905
    step = 0.0455
    for jur in jurisdiction_order():
        rules = [r for r in al.RULES if r.jurisdiction == jur]
        if not rules:
            continue
        label(ax, 0.02, y, jur, size=6.2, color=TXT)
        counts = {}
        for rule in rules:
            counts[rule.kind] = counts.get(rule.kind, 0) + 1
        for kind in ("statute", "delegated"):
            n = counts.get(kind, 0)
            label(ax, 0.14 if kind == "statute" else 0.26, y, str(n) if n else ".",
                  size=6.1, color=ACCENT if n else EDGE, ha="center")
        vol = counts.get("voluntary", 0) + counts.get("framework", 0)
        label(ax, 0.38, y, str(vol) if vol else ".", size=6.1,
              color=ACCENT if vol else EDGE, ha="center")
        gd = counts.get("guideline", 0)
        label(ax, 0.50, y, str(gd) if gd else ".", size=6.1,
              color=ACCENT if gd else EDGE, ha="center")
        pol = counts.get("policy", 0) + counts.get("strategy", 0) + counts.get("charter", 0)
        label(ax, 0.62, y, str(pol) if pol else ".", size=6.1,
              color=ACCENT if pol else EDGE, ha="center")
        oth = counts.get("treaty", 0) + counts.get("bill", 0)
        label(ax, 0.74, y, str(oth) if oth else ".", size=6.1,
              color=ACCENT if oth else EDGE, ha="center")
        rel = sum(1 for r in rules if r.moment == "release")
        post = sum(1 for r in rules if r.moment == "post")
        label(ax, 0.88, y, str(rel) + "r " + str(post) + "p", size=6.0,
              color=TXTDIM, ha="center")
        y -= step
    label(ax, 0.02, 0.010,
          "r counts the rules exercised before the artefact exists, p those "
          "afterwards.", size=6.2, color=AMBER)
    return save(fig, "instrument_tree")


# ---------------------------------------------------------------------
#  Part IV
# ---------------------------------------------------------------------

def fig_world_map():
    """Degree of regulation, by jurisdiction."""
    order = sorted(al.JURISDICTIONS, key=lambda j: -j.degree)
    names = [j.key for j in order]
    values = [j.degree for j in order]
    fig, ax = canvas(3.0)
    y = np.arange(len(names))
    colours = [ACCENT if v >= 3 else ACCENTDIM for v in values]
    ax.barh(y, values, color=colours, edgecolor=EDGE, linewidth=0.5, height=0.62)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=6.2)
    ax.invert_yaxis()
    ax.set_xlim(0, 5.6)
    ax.set_xlabel("degree of regulation, 0 to 5", fontsize=6.6)
    ax.grid(axis="x", linewidth=0.4, alpha=0.5)
    for yi, value in zip(y, values):
        label(ax, value + 0.08, yi, str(value), size=6.4, color=TXT)
    ax.set_title("The degree each jurisdiction has reached", color=TXT, pad=8)
    return save(fig, "world_map")


def fig_access_loss():
    """The six-tuple for each jurisdiction."""
    order = jurisdiction_order()
    data = np.zeros((len(order), len(al.LAYERS)))
    for i, jur in enumerate(order):
        data[i] = profile_layers(jur)
    fig, ax = canvas(3.4)
    x = np.arange(len(order))
    bottom = np.zeros(len(order))
    for j, layer in enumerate(al.LAYERS):
        ax.bar(x, data[:, j], bottom=bottom, width=0.66,
               color=plt.cm.viridis(0.15 + 0.7 * j / 5.0), label=layer)
        bottom += data[:, j]
    ax.set_xticks(x)
    ax.set_xticklabels(order, fontsize=5.4, rotation=90)
    ax.set_ylabel("total control", fontsize=6.6)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    ax.legend(fontsize=5.8, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.22),
              facecolor=BG, edgecolor=EDGE, labelcolor=TXT)
    return save(fig, "access_loss")


def fig_bill_volume():
    """The AI Index series on bills passed, 2016 to 2025."""
    names = ["United States", "South Korea", "Japan", "France", "Italy"]
    lows = [25, 17, 9, 9, 9]
    highs = [25, 17, 10, 10, 10]
    fig, ax = canvas(2.4)
    x = np.arange(len(names))
    ax.bar(x, [h - l for l, h in zip(lows, highs)], bottom=lows, width=0.6,
           color=ACCENTDIM, edgecolor=ACCENT, linewidth=0.8)
    for xi, lo, hi in zip(x, lows, highs):
        text = str(lo) if lo == hi else str(lo) + " to " + str(hi)
        label(ax, xi, hi + 0.6, text, size=6.4, color=TXT, ha="center")
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=6.2)
    ax.set_ylabel("AI-related bills passed, 2016 to 2025", fontsize=6.4)
    ax.set_ylim(0, 29)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    ax.set_title("Count is not degree: the record of bills", color=TXT, pad=8)
    return save(fig, "bill_volume")


def fig_layer_gap():
    """Mean control per layer, four groups."""
    groups = [
        ("European Union", ["EU"]),
        ("United States, federal", ["US-FED"]),
        ("United States, states", ["US-NY", "US-CA", "US-TX", "US-CO", "US-IL"]),
        ("Asia and the Pacific", ["KR", "CN", "JP", "IN", "HK", "TW"]),
    ]
    fig, ax = canvas(2.8)
    layers = list(al.LAYERS)
    width = 0.19
    x = np.arange(len(layers))
    for gi, (name, jurs) in enumerate(groups):
        means = []
        for layer in layers:
            idx = al.LAYERS.index(layer)
            vals = [profile_layers(j)[idx] for j in jurs]
            means.append(float(np.mean(vals)))
        ax.bar(x + (gi - 1.5) * width, means, width=width,
               color=plt.cm.viridis(0.2 + 0.7 * gi / 4.0), label=name)
    ax.set_xticks(x)
    ax.set_xticklabels([l.replace("_", " ") for l in layers], fontsize=6.0)
    ax.set_ylabel("mean control", fontsize=6.6)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    ax.legend(fontsize=5.8, loc="upper center", bbox_to_anchor=(0.5, 1.26),
              facecolor=BG, edgecolor=EDGE, labelcolor=TXT, ncol=2)
    return save(fig, "layer_gap")


# ---------------------------------------------------------------------
#  Part V
# ---------------------------------------------------------------------

def fig_transparency_index():
    """The Foundation Model Transparency Index series."""
    years = ["2023", "2024", "2025"]
    values = [37, 58, 40]
    fig, ax = canvas(2.2)
    x = np.arange(3)
    ax.bar(x, values, width=0.46, color=[ACCENTDIM, ACCENT, AMBER],
           edgecolor=EDGE, linewidth=0.8)
    for xi, value in zip(x, values):
        label(ax, xi, value + 5.0, str(value), size=7.0, color=TXT, ha="center")
    ax.set_xticks(x)
    ax.set_xticklabels(years, fontsize=6.6)
    ax.set_ylim(0, 70)
    ax.set_ylabel("average score", fontsize=6.6)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    ax.set_title("Foundation Model Transparency Index, 2023 to 2025",
                 color=TXT, pad=8)
    return save(fig, "transparency_index")


def fig_openness_index():
    """Where the openness scores fall."""
    fig, ax = canvas(2.2)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0, 0.86, "The Openness Index, 2025", size=8.0, color=TXT,
          weight="bold")
    ax.plot([2, 16], [0.52, 0.52], color=ACCENT, linewidth=3.0,
            solid_capstyle="butt")
    label(ax, 2, 0.62, "most leading models score between 2 and 16 of 100",
          size=6.4, color=ACCENT)
    for xi, name in ((0, "zero"), (100, "100")):
        label(ax, xi, 0.30, name, size=6.2, color=TXTDIM,
              ha="center" if xi == 0 else "right")
    ax.plot([0, 100], [0.22, 0.22], color=EDGE, linewidth=0.8)
    label(ax, 0, 0.10, "the two models that scored any points for pre-training "
          "data transparency are the highest", size=6.3, color=TXT)
    label(ax, 0, 0.03, "every other model scores zero in that category",
          size=6.3, color=AMBER)
    return save(fig, "openness_index")


def fig_comparison_contract():
    """What a comparison must state."""
    fig, ax = canvas(2.6)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.92, "What an open against closed comparison must state",
          size=8.0, color=TXT, weight="bold")
    items = [
        ("the benchmark", "and the version of it"),
        ("the date of the open model", "and the date of the closed model"),
        ("the conditions of comparison", "quantisation, context, decoding"),
        ("the source of every value", "with a date against each"),
    ]
    y = 0.78
    for a, b in items:
        box(ax, 0.02, y - 0.085, 0.42, 0.085, a, fill=PANEL, edge=ACCENT,
            color=TXT, size=6.4)
        label(ax, 0.48, y - 0.042, b, size=6.4, color=TXTDIM)
        y -= 0.125
    label(ax, 0.02, 0.24, "A comparison that omits any of these is stale,",
          size=6.4, color=AMBER)
    label(ax, 0.02, 0.195, "and a stale comparison is the common error in this",
          size=6.4, color=AMBER)
    label(ax, 0.02, 0.15, "field, not the misleading one.", size=6.4, color=AMBER)
    label(ax, 0.02, 0.07,
          "No such series is verified in this book, and none is plotted here.",
          size=6.3, color=TXTDIM)
    return save(fig, "comparison_contract")


def fig_compliance_cost():
    """A model of the cost of a compliance stack, with its assumptions."""
    sizes = np.array([2e5, 2e6, 2e7, 2e8, 2e9, 2e10])
    fixed = 4.0e5
    per_model = 2.2e3
    cost = fixed + per_model * sizes
    fig, ax = canvas(2.8)
    ax.loglog(sizes, cost, color=ACCENT, linewidth=1.5, marker="o",
              markersize=3.5, markerfacecolor=AMBER)
    ax.set_xlabel("annual spend of the publisher, US dollars", fontsize=6.4)
    ax.set_ylabel("cost of the compliance stack, US dollars", fontsize=6.4)
    ax.set_xlim(1.2e5, 6e10)
    ax.set_ylim(5e5, 4e11)
    ax.set_xticks([1e5, 1e6, 1e7, 1e8, 1e9, 1e10])
    ax.set_yticks([1e6, 1e7, 1e8, 1e9, 1e10, 1e11])
    ax.grid(True, which="both", linewidth=0.35, alpha=0.45)
    ax.set_title("A model, not a measurement", color=TXT, pad=8)
    ax.text(0.025, 0.955,
            "The model assumes a fixed cost of 400,000 dollars",
            transform=ax.transAxes, color=TXTDIM, fontsize=6.2,
            ha="left", va="top", zorder=5)
    ax.text(0.025, 0.885,
            "for the stack, and 2,200 dollars for every model",
            transform=ax.transAxes, color=TXTDIM, fontsize=6.2,
            ha="left", va="top", zorder=5)
    ax.text(0.025, 0.815,
            "released, independent of the size of the publisher.",
            transform=ax.transAxes, color=TXTDIM, fontsize=6.2,
            ha="left", va="top", zorder=5)
    ax.text(0.975, 0.235,
            "the small publisher pays the most,",
            transform=ax.transAxes, color=AMBER, fontsize=6.2,
            ha="right", va="top", zorder=5)
    ax.text(0.975, 0.165,
            "as a share of what it spends",
            transform=ax.transAxes, color=AMBER, fontsize=6.2,
            ha="right", va="top", zorder=5)
    return save(fig, "compliance_cost")


# ---------------------------------------------------------------------
#  Part VI
# ---------------------------------------------------------------------

def fig_encryption_arc():
    """The dated record."""
    events = [
        (1993.56, "30 Jul 1993", "the EES proposed, 58 FR 40791", ACCENTDIM),
        (1994.11, "9 Feb 1994", "FIPS 185 approved, 59 FR", ACCENT),
        (1994.20, "11 Mar 1994", "the standard takes effect", ACCENT),
        (1995.65, "30 Aug 1995", "an exploratory workshop, 60 FR 45143", ACCENTDIM),
        (1996.95, "13 Dec 1996", "escrow licensing, 61 FR 65462", ACCENTDIM),
        (1996.99, "30 Dec 1996", "encryption leaves the USML, 61 FR 68572", ACCENTDIM),
        (1998.72, "22 Sep 1998", "the encryption items rule, 63 FR 50516", ACCENTDIM),
    ]
    fig, ax = canvas(3.4)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.96, "The dated record, 1993 to 1998",
          size=8.2, color=TXT, weight="bold")
    ax.plot([0.075, 0.075], [0.26, 0.88], color=EDGE, linewidth=0.9)
    y = 0.855
    for x, date, text, colour in events:
        ax.plot([0.075], [y], marker="o", color=colour, markersize=4.5)
        label(ax, 0.10, y, date, size=6.3, color=colour)
        label(ax, 0.27, y, text, size=6.3, color=TXTDIM)
        y -= 0.085
    label(ax, 0.02, 0.185, "The state obtained its instrument on 9 February "
          "1994,", size=6.3, color=ACCENT)
    label(ax, 0.02, 0.125, "and it took effect a month later. Two and a half "
          "years afterwards", size=6.3, color=AMBER)
    label(ax, 0.02, 0.065, "it was still running a workshop on the subject.",
          size=6.3, color=AMBER)
    return save(fig, "encryption_arc")


def fig_verifiability_tradeoff():
    """The two risks, against the capacity to verify each."""
    fig, ax = canvas(2.8)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.93, "Two risks, two capacities to check them",
          size=8.0, color=TXT, weight="bold")
    ax.plot([0.10, 0.94], [0.10, 0.10], color=EDGE, linewidth=0.8)
    ax.plot([0.10, 0.10], [0.10, 0.84], color=EDGE, linewidth=0.8)
    label(ax, 0.52, 0.03, "capacity to verify from outside", size=6.2,
          color=TXTDIM, ha="center")
    label(ax, 0.055, 0.47, "size of the risk", size=6.2, color=TXTDIM,
          ha="center", va="center", rotation=90)
    ax.plot([0.86], [0.58], marker="o", color=AMBER, markersize=7)
    label(ax, 0.94, 0.70, "released weights", size=6.4, color=AMBER, ha="right")
    label(ax, 0.94, 0.625, "irreversible, and checkable", size=6.2,
          color=TXTDIM, ha="right")
    ax.plot([0.20], [0.76], marker="o", color=ACCENT, markersize=7)
    label(ax, 0.10, 0.83, "a hosted model", size=6.4, color=ACCENT)
    label(ax, 0.10, 0.70, "revocable, and not checkable", size=6.2,
          color=TXTDIM)
    label(ax, 0.10, 0.20, "The law spends its capacity on the right-hand point "
          "and leaves the", size=6.3, color=AMBER)
    label(ax, 0.10, 0.145, "left-hand one to trust.", size=6.3, color=AMBER)
    return save(fig, "verifiability_tradeoff")


# ---------------------------------------------------------------------
#  Part VII
# ---------------------------------------------------------------------

def fig_verifiability_duty():
    """The five elements, and what each does not require."""
    items = [
        ("a commitment to the served weights", "not the weights"),
        ("the evaluation artefacts", "not the evaluation summary"),
        ("the training-data summary", "not the training data"),
        ("the incident record", "not the model"),
        ("an independent audit right", "not the source"),
    ]
    fig, ax = canvas(2.8)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.93, "The duty, and what it does not ask for",
          size=8.0, color=TXT, weight="bold")
    y = 0.86
    for a, b in items:
        box(ax, 0.02, y - 0.085, 0.52, 0.085, a, fill=PANEL, edge=ACCENT,
            color=TXT, size=6.4)
        label(ax, 0.58, y - 0.042, b, size=6.4, color=AMBER)
        y -= 0.12
    label(ax, 0.02, 0.19, "None of the five is a demand to release weights,",
          size=6.4, color=TXT)
    label(ax, 0.02, 0.135, "and that is the point: the remedy the law needs is",
          size=6.4, color=TXT)
    label(ax, 0.02, 0.08, "cheaper than the one it has chosen.", size=6.4,
          color=TXT)
    return save(fig, "verifiability_duty")


def fig_pipeline():
    """The implementation, end to end."""
    stages = [
        ("the rule set", "56 rules, each with its citation"),
        ("a publisher", "jurisdiction, profile, distribution"),
        ("the six-tuple", "control over each layer"),
        ("three numbers", "gap, incidence, gate index"),
        ("a figure", "and a chapter"),
    ]
    fig, ax = canvas(2.8)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    label(ax, 0.02, 0.96, "The measurement, end to end",
          size=8.0, color=TXT, weight="bold")
    y = 0.86
    for i, (a, b) in enumerate(stages):
        box(ax, 0.02, y - 0.075, 0.26, 0.075, a, fill=PANEL, edge=ACCENT,
            color=TXT, size=6.6, ha="center", weight="bold")
        label(ax, 0.32, y - 0.037, b, size=6.4, color=TXTDIM)
        if i < len(stages) - 1:
            arrow(ax, 0.15, y - 0.079, 0.15, y - 0.112, color=ACCENTDIM)
        y -= 0.13
    label(ax, 0.02, 0.175, "Every number in the survey is printed by this "
          "program, and every", size=6.3, color=TXT)
    label(ax, 0.02, 0.120, "number in it is traceable to a statute, a rule or "
          "a held document.", size=6.3, color=TXT)
    label(ax, 0.02, 0.055, "The tests check that the quotations are present in "
          "the corpus,", size=6.3, color=AMBER)
    label(ax, 0.02, 0.005, "character for character.", size=6.3, color=AMBER)
    return save(fig, "pipeline")


def fig_rule_set():
    """The shape of the rule set."""
    kinds = {}
    moments = {}
    for rule in al.RULES:
        kinds[rule.kind] = kinds.get(rule.kind, 0) + 1
        moments[rule.moment] = moments.get(rule.moment, 0) + 1
    order = ["statute", "delegated", "voluntary", "policy", "framework",
             "treaty", "guideline", "strategy", "charter", "bill"]
    names = [k for k in order if k in kinds]
    values = [kinds[k] for k in names]
    moment_order = ["release", "post", "service"]
    moment_names = [m for m in moment_order if m in moments]
    moment_values = [moments[m] for m in moment_names]
    fig, (left, right) = plt.subplots(1, 2, figsize=(WIDTH, 2.8))
    for ax in (left, right):
        ax.set_facecolor(BG)
        for spine in ax.spines.values():
            spine.set_color(EDGE)
            spine.set_linewidth(0.6)
    y = np.arange(len(names))
    left.barh(y, values, height=0.62, color=ACCENTDIM, edgecolor=ACCENT,
              linewidth=0.8)
    for yi, value in zip(y, values):
        left.text(value + 0.3, yi, str(value), color=TXT, fontsize=6.4,
                  ha="left", va="center")
    left.set_yticks(y)
    left.set_yticklabels(names, fontsize=6.2)
    left.set_xlim(0, max(values) * 1.18)
    left.set_xlabel("rules", fontsize=6.4)
    left.grid(axis="x", linewidth=0.4, alpha=0.5)
    left.set_title("by the kind of instrument", color=TXT, fontsize=7.0, pad=8)
    y2 = np.arange(len(moment_names))
    right.barh(y2, moment_values, height=0.52, color=ACCENT, edgecolor=AMBER,
               linewidth=0.8)
    for yi, value in zip(y2, moment_values):
        right.text(value + 0.3, yi, str(value), color=TXT, fontsize=6.4,
                   ha="left", va="center")
    right.set_yticks(y2)
    right.set_yticklabels(moment_names, fontsize=6.2)
    right.set_xlim(0, max(moment_values) * 1.18)
    right.set_xlabel("rules", fontsize=6.4)
    right.grid(axis="x", linewidth=0.4, alpha=0.5)
    right.set_title("by the moment they bind", color=TXT, fontsize=7.0, pad=8)
    fig.tight_layout(pad=0.6)
    return save(fig, "rule_set")


def fig_gap_summary():
    """The three computed numbers, by jurisdiction."""
    order = ["EU", "US-FED", "US-NY", "US-CA", "US-TX", "US-CO", "US-IL",
             "KR", "CN", "JP", "IN", "HK", "TW", "BR", "IL-ISR", "AE", "UK",
             "CH", "COE"]
    order = [j for j in order if j in al.JURISDICTION_BY_KEY]
    gaps = [al.regime_gap(j, "frontier") for j in order]
    inc = [min(al.burden_asymmetry(j, "frontier"), 2.0) for j in order]
    gates = []
    for j in order:
        res = al.access(j, "frontier", "weights")
        gates.append(res.gate_index)
    fig, ax = canvas(3.4)
    x = np.arange(len(order))
    width = 0.27
    ax.bar(x - width, gaps, width=width, color=ACCENT, label="verifiability gap")
    ax.bar(x, inc, width=width, color=AMBER, label="incidence")
    ax.bar(x + width, gates, width=width, color=ACCENTDIM, label="gate index")
    ax.set_xticks(x)
    ax.set_xticklabels(order, fontsize=5.6, rotation=90)
    ax.set_ylim(0, 2.1)
    ax.grid(axis="y", linewidth=0.4, alpha=0.5)
    ax.legend(fontsize=6.0, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.16),
              facecolor=BG, edgecolor=EDGE, labelcolor=TXT)
    label(ax, -0.5, 1.95, "incidence is clipped at 2", size=6.0, color=TXTDIM)
    return save(fig, "gap_summary")


FIGURES = [
    ("openness_ladder", fig_openness_ladder),
    ("duty_levels", fig_duty_levels),
    ("access_layers", fig_access_layers),
    ("revocability", fig_revocability),
    ("control_point", fig_control_point),
    ("chokepoint", fig_chokepoint),
    ("duty_matrix", fig_duty_matrix),
    ("instrument_tree", fig_instrument_tree),
    ("world_map", fig_world_map),
    ("access_loss", fig_access_loss),
    ("bill_volume", fig_bill_volume),
    ("layer_gap", fig_layer_gap),
    ("transparency_index", fig_transparency_index),
    ("openness_index", fig_openness_index),
    ("comparison_contract", fig_comparison_contract),
    ("compliance_cost", fig_compliance_cost),
    ("encryption_arc", fig_encryption_arc),
    ("verifiability_tradeoff", fig_verifiability_tradeoff),
    ("verifiability_duty", fig_verifiability_duty),
    ("pipeline", fig_pipeline),
    ("rule_set", fig_rule_set),
    ("gap_summary", fig_gap_summary),
]


def overlaps(fig):
    """
    Pairs of text in a figure whose boxes overlap. The layout is checked by
    the program rather than by the eye, because an eye does not notice a
    collision in a figure it has seen a hundred times.
    """
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    boxes = []
    for artist in fig.findobj(matplotlib.text.Text):
        if not artist.get_text().strip():
            continue
        if not artist.get_visible():
            continue
        try:
            box = artist.get_window_extent(renderer=renderer)
        except Exception:
            continue
        if box.width <= 0 or box.height <= 0:
            continue
        boxes.append((artist.get_text()[:34].replace("\n", " "), box))
    bad = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            ox = min(a.x1, b.x1) - max(a.x0, b.x0)
            oy = min(a.y1, b.y1) - max(a.y0, b.y0)
            if ox > 1.5 and oy > 1.5:
                bad.append((boxes[i][0], boxes[j][0], round(ox, 1), round(oy, 1)))
    return bad + box_collisions(fig, renderer)


def box_collisions(fig, renderer):
    """
    Text that runs into a drawn panel without being inside it. A caption
    placed inside its own panel is intended; a caption that straddles the
    edge of one is a fault the eye reads as a smudge.
    """
    panels = []
    for ax in fig.axes:
        for patch in ax.patches:
            if not isinstance(patch, Rectangle):
                continue
            try:
                bb = patch.get_window_extent(renderer=renderer)
            except Exception:
                continue
            if bb.width > 1 and bb.height > 1:
                panels.append(bb)
    out = []
    for artist in fig.findobj(matplotlib.text.Text):
        if not artist.get_visible():
            continue
        text = artist.get_text().strip()
        if not text:
            continue
        try:
            tb = artist.get_window_extent(renderer=renderer)
        except Exception:
            continue
        if tb.width <= 0 or tb.height <= 0:
            continue
        for pb in panels:
            ox = min(tb.x1, pb.x1) - max(tb.x0, pb.x0)
            oy = min(tb.y1, pb.y1) - max(tb.y0, pb.y0)
            if ox <= 1.5 or oy <= 1.5:
                continue
            inside = (tb.x0 >= pb.x0 - 1 and tb.x1 <= pb.x1 + 1
                      and tb.y0 >= pb.y0 - 1 and tb.y1 <= pb.y1 + 1)
            if not inside:
                out.append((text[:34].replace("\n", " "), "panel edge",
                            round(ox, 1), round(oy, 1)))
                break
    return out


def main():
    made = []
    problems = []
    for name, fn in FIGURES:
        path = fn()
        made.append(path.name)
    for name, fn in FIGURES:
        fig = LAST_FIG.get(name)
        if fig is None:
            continue
        bad = overlaps(fig)
        if bad:
            problems.append(name)
            for a, b, ox, oy in bad:
                print("  OVERLAP in " + name + ": " + a + " / " + b
                      + " (" + str(ox) + " x " + str(oy) + " pt)")
        plt.close(fig)
    print("figures:", len(made))
    for name in made:
        print("  ", name)
    if problems:
        print("LAYOUT PROBLEMS in: " + ", ".join(problems))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
