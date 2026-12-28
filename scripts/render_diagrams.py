#!/usr/bin/env python3
"""Render the architecture, workflow, validation, and archetype diagrams."""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Polygon, Rectangle
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Noto Sans CJK SC", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "text.color": "#EAF3FF",
})
BG = "#071022"
PANEL = "#0C1830"
LINE = "#2B4268"
CYAN = "#6EE7F9"
GOLD = "#FFD166"
CORAL = "#FF6B6B"
VIOLET = "#C77DFF"
GREEN = "#95E06C"
MUTED = "#9FB0CA"
DIM = "#6F819D"


def canvas(w=16, h=9):
    fig, ax = plt.subplots(figsize=(w, h), dpi=180)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 160)
    ax.set_ylim(0, 90)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, title, body="", color=CYAN, fill=PANEL, title_size=11, body_size=8.0):
    patch = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.2",
                           linewidth=1.2, edgecolor=color, facecolor=fill, alpha=0.96)
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h - 2.2, title, ha="center", va="top", fontsize=title_size,
            color="#F4F8FF", weight="bold")
    if body:
        ax.text(x + w / 2, y + h - 5.2, body, ha="center", va="top", fontsize=body_size,
                color=MUTED, linespacing=1.3)


def arrow(ax, x1, y1, x2, y2, color=CYAN, style="-|>", lw=1.6, rad=0.0, alpha=0.9):
    p = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=14,
                        linewidth=lw, color=color, connectionstyle=f"arc3,rad={rad}", alpha=alpha)
    ax.add_patch(p)


def header(ax, kicker, title, subtitle):
    ax.text(6, 85, kicker, fontsize=9, color=CYAN, weight="bold")
    ax.text(6, 78.5, title, fontsize=25, color="#FFFFFF", weight="bold", va="top")
    ax.text(6, 71.5, subtitle, fontsize=10.5, color=MUTED, va="top")


def save(fig, name):
    path = OUT / name
    fig.savefig(path, facecolor=fig.get_facecolor(), bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("wrote", path)


# ------------------------------------------------------------------ architecture
def architecture():
    fig, ax = canvas()
    header(ax, "SYSTEM ARCHITECTURE", "From real sources to checked bridge models",
           "Metadata-only corpus, bilingual knowledge base, deterministic generators, static and physical audits, and a 3D graph.")
    # Source layer
    ax.text(5, 64, "01  SOURCE LAYER", fontsize=10, color=CYAN, weight="bold")
    box(ax, 5, 47, 34, 14.5, "OpenAlex", "1,191 scholarly records\n131 Chinese · 660 open access\n37 queries · DOI + abstract", color=CYAN)
    box(ax, 5, 31.5, 34, 13.5, "Abaqus 2024 docs", "47 official entries\nkeywords · guides · theory\nlogin-protected portal", color=GOLD)
    box(ax, 5, 18, 34, 12, "GitHub + evidence", "27 repositories\n15 OA PDFs · 120 excerpts\nshort cited sentences", color=VIOLET)
    # Knowledge layer
    ax.text(47, 64, "02  KNOWLEDGE LAYER", fontsize=10, color=GOLD, weight="bold")
    box(ax, 47, 47, 40, 14.5, "Corpus", "1,265 sources\nmetadata + abstract + URL\nno fabricated records", color=CYAN)
    box(ax, 47, 31.5, 40, 13.5, "Bilingual knowledge", "168 concepts · 11 families\n70 rules · 11 archetypes\nEN / 中文", color=GOLD)
    box(ax, 47, 18, 40, 12, "Graph", "1,514 nodes · 7,599 edges\nmentions · supports · uses\ngoverns · related", color=VIOLET)
    # Action layer
    ax.text(96, 64, "03  ACTION LAYER", fontsize=10, color=GREEN, weight="bold")
    box(ax, 96, 47, 36, 14.5, "Retrieval", "search_corpus.py\nBM25 over sources, concepts, rules\nEnglish + Chinese queries", color=CYAN)
    box(ax, 96, 31.5, 36, 13.5, "Generation", "generate_model.py\n7 archetypes · deterministic\nspec → .inp + model card", color=GOLD)
    box(ax, 96, 18, 36, 12, "Verification", "validate_inp.py\naudit_realism.py\nstatic + physical checks", color=GREEN)
    # Web layer
    box(ax, 138, 18, 17, 43.5, "3D ATLAS", "Three.js\nbilingual\nsearch\nfilters\nlibrary\ninspector", color=CYAN, title_size=10, body_size=8)
    # Arrows
    for y in (54, 38, 24):
        arrow(ax, 40, y, 46, y, color=MUTED)
    arrow(ax, 87, 54, 95, 54, color=MUTED)
    arrow(ax, 87, 38, 95, 38, color=MUTED)
    arrow(ax, 87, 24, 95, 24, color=MUTED)
    arrow(ax, 132, 38, 137, 38, color=CYAN)
    # Outputs strip
    ax.add_patch(FancyBboxPatch((5, 5), 150, 9, boxstyle="round,pad=0.5,rounding_size=1.2",
                                linewidth=1, edgecolor=LINE, facecolor="#0A1428"))
    ax.text(8, 11.8, "OUTPUTS", fontsize=9, color=CYAN, weight="bold", va="top")
    ax.text(8, 7.8, "<name>.inp    ·    model card    ·    source trace    ·    validation JSON    ·    audit JSON    ·    bilingual docs    ·    interactive 3D atlas",
            fontsize=9, color=MUTED, va="top")
    # footnote
    ax.text(155, 2, "No source metadata fabricated · no solver claim without an Abaqus run", ha="right", fontsize=8, color=DIM)
    save(fig, "architecture.png")


# ---------------------------------------------------------------------- workflow
def workflow():
    fig, ax = canvas()
    header(ax, "MODELLING WORKFLOW", "Eight steps from brief to checked deck",
           "The same sequence is used by the skill and by the parametric generators; each step leaves a trace in the model card.")
    steps = [
        ("01", "Brief intake", "spans, width, depth, piers,\nmaterials, supports, loads,\nunits, drawing revision", CYAN),
        ("02", "Archetype", "choose spine / grillage /\nshell / solid / hybrid\nand the closest playbook", GOLD),
        ("03", "Units + axes", "one unit system; X bridge,\nY transverse, Z up;\nstation table", VIOLET),
        ("04", "Load path", "deck → bearing → pier cap\n→ pier → foundation;\nreleases and fixities", GREEN),
        ("05", "Sections + materials", "derive A, I, J, mass;\ntrue thickness; elastic/CDP/\nplastic/soil/thermal", CORAL),
        ("06", "Mesh", "resolve gradients;\n3–4 solid layers;\n4–6 shell across web", CYAN),
        ("07", "Steps + loads", "gravity → prestress →\nlive → modal/dynamic;\nNLGEOM where needed", GOLD),
        ("08", "Verify + deliver", "linter → auditor →\nAbaqus solve → reactions,\nfrequencies, energy, model card", GREEN),
    ]
    x0, y0 = 6, 45
    w, h = 34, 21
    for i, (num, title, body, color) in enumerate(steps):
        col, row = i % 4, i // 4
        x = x0 + col * 38
        y = y0 - row * 28
        box(ax, x, y, w, h, title, body, color=color, title_size=11.5, body_size=8.4)
        ax.add_patch(Circle((x + 4.2, y + h - 2.4), 1.8, facecolor=color, edgecolor="none", alpha=0.95))
        ax.text(x + 4.2, y + h - 2.45, num, ha="center", va="center", fontsize=8, color="#061020", weight="bold")
        if col < 3:
            arrow(ax, x + w + 0.8, y + h / 2, x + 37, y + h / 2, color=color, lw=1.4)
    # Row connector
    arrow(ax, 155, 56, 155, 28, color=MUTED, rad=-0.0, lw=1.4)
    # bottom command strip
    ax.add_patch(FancyBboxPatch((6, 5), 148, 10, boxstyle="round,pad=0.5,rounding_size=1.2",
                                linewidth=1, edgecolor=LINE, facecolor="#0A1428"))
    ax.text(9, 12.8, "COMMANDS", fontsize=8.5, color=CYAN, weight="bold", va="top")
    ax.text(9, 9.3, "python scripts/search_corpus.py \"cable-stayed modal\"   →   python scripts/generate_model.py spec.json --out-dir out",
            fontsize=7.6, color=MUTED, va="top", family="monospace")
    ax.text(9, 6.4, "python scripts/validate_inp.py out/model.inp   →   python scripts/audit_realism.py out/model.inp out/spec.json   →   cd web && python -m http.server",
            fontsize=7.6, color=MUTED, va="top", family="monospace")
    save(fig, "workflow.png")


# -------------------------------------------------------------------- validation
def validation():
    fig, ax = canvas(16, 8.2)
    header(ax, "VALIDATION PIPELINE", "Static checks, physical checks, then the solver",
           "A clean linter is necessary, not sufficient. The audit catches common physical errors; Abaqus closes equilibrium and convergence.")
    y = 43
    boxes = [
        (4, "Spec JSON", "geometry · materials\nsupports · loads", CYAN),
        (30, "Generator", "deterministic .inp\nmodel card · trace", GOLD),
        (56, "Linter", "syntax · references\nsections · materials\nequations · springs", GREEN),
        (82, "Auditor", "mass · gravity\nbearing/cable counts\nproportions · normals", GREEN),
        (108, "Abaqus", "static · modal\ndynamic · nonlinear\nenergy · convergence", CORAL),
        (134, "Verified model", "reactions · modes\nmesh sensitivity\nreview record", CYAN),
    ]
    for x, title, body, color in boxes:
        box(ax, x, y, 22, 22, title, body, color=color, title_size=11, body_size=8.2)
    for i in range(len(boxes) - 1):
        arrow(ax, boxes[i][0] + 22.8, y + 11, boxes[i + 1][0] - 0.8, y + 11, color=MUTED, lw=1.5)
    # feedback loops
    arrow(ax, 67, y - 0.5, 41, y - 0.5, color=GREEN, rad=0.28, lw=1.4)
    ax.text(52, 32, "fix units, sections,\nconstraints, springs", ha="center", va="top", fontsize=8, color=GREEN)
    arrow(ax, 93, y - 0.5, 67, y - 0.5, color=GREEN, rad=0.28, lw=1.4)
    ax.text(80, 32, "fix mass, gravity,\ncounts, normals", ha="center", va="top", fontsize=8, color=GREEN)
    arrow(ax, 119, y - 0.5, 93, y - 0.5, color=CORAL, rad=0.28, lw=1.4)
    ax.text(106, 32, "calibrate material,\ncontact, mesh, steps", ha="center", va="top", fontsize=8, color=CORAL)
    # status strip
    ax.add_patch(FancyBboxPatch((4, 8), 152, 9, boxstyle="round,pad=0.5,rounding_size=1.2",
                                linewidth=1, edgecolor=LINE, facecolor="#0A1428"))
    ax.text(7, 14.7, "HARD RULES", fontsize=8.5, color=CYAN, weight="bold", va="top")
    ax.text(7, 10.8, "No invented keywords   ·   No silent unit mixing   ·   No shared deck/pier nodes at bearings   ·   No cable compression   ·   No zero-length springs   ·   No unverified claim of correctness",
            fontsize=8.2, color=MUTED, va="top")
    save(fig, "validation.png")


# --------------------------------------------------------------------- archetypes
def draw_bridge(ax, kind, x, y, w, h):
    # ground line
    ax.plot([x + 1, x + w - 1], [y + 2, y + 2], color=LINE, lw=1.0, alpha=0.7)
    if kind == "girder":
        ax.plot([x + 3, x + w - 3], [y + h * 0.62, y + h * 0.62], color=CYAN, lw=2.2)
        for yy in [y + h * 0.55, y + h * 0.50]:
            ax.plot([x + 3, x + w - 3], [yy, yy], color=MUTED, lw=1.0, alpha=0.6)
        for px in (x + w * 0.35, x + w * 0.65):
            ax.plot([px, px], [y + 2, y + h * 0.50], color=GOLD, lw=2.0)
            ax.plot([px - 2, px + 2], [y + h * 0.49, y + h * 0.49], color=GOLD, lw=2.0)
    elif kind == "box":
        top = y + h * 0.70; bot = y + h * 0.40
        ax.plot([x + 4, x + w - 4], [top, top], color=CYAN, lw=2.2)
        ax.plot([x + 9, x + w - 9], [bot, bot], color=CYAN, lw=2.2)
        ax.plot([x + 9, x + 4], [bot, top], color=CYAN, lw=1.8)
        ax.plot([x + w - 9, x + w - 4], [bot, top], color=CYAN, lw=1.8)
        ax.plot([x + 9, x + 9], [bot, top], color=CYAN, lw=1.2, alpha=0.7)
        ax.plot([x + w - 9, x + w - 9], [bot, top], color=CYAN, lw=1.2, alpha=0.7)
        for px in (x + w * 0.32, x + w * 0.68):
            ax.plot([px, px], [y + 2, bot], color=GOLD, lw=2.0)
    elif kind == "cable":
        ax.plot([x + 2, x + w - 2], [y + h * 0.52, y + h * 0.52], color=CYAN, lw=2.2)
        for px in (x + w * 0.36, x + w * 0.64):
            ax.plot([px, px], [y + 2, y + h * 0.86], color=GOLD, lw=2.2)
            for dx in [-6, -3, 3, 6]:
                ax.plot([px, px + dx], [y + h * 0.86, y + h * 0.53], color=MUTED, lw=0.9, alpha=0.8)
        for px in (x + 4, x + w - 4):
            ax.plot([px, px], [y + 2, y + h * 0.52], color=GOLD, lw=1.4)
    elif kind == "susp":
        ax.plot([x + 2, x + w - 2], [y + h * 0.50, y + h * 0.50], color=CYAN, lw=2.2)
        for px in (x + w * 0.30, x + w * 0.70):
            ax.plot([px, px], [y + 2, y + h * 0.86], color=GOLD, lw=2.2)
        xs = [x + 2 + i * (w - 4) / 40 for i in range(41)]
        zs = []
        for xx in xs:
            u = (xx - (x + w / 2)) / (w * 0.30)
            zs.append(y + h * 0.86 - h * 0.30 * (1 - min(1, abs(u)) ** 2))
        ax.plot(xs, zs, color=CYAN, lw=1.8)
        for i in range(4, 37, 3):
            ax.plot([xs[i], xs[i]], [y + h * 0.50, zs[i]], color=MUTED, lw=0.7, alpha=0.7)
    elif kind == "arch":
        ax.plot([x + 2, x + w - 2], [y + h * 0.62, y + h * 0.62], color=CYAN, lw=2.2)
        xs = [x + 4 + i * (w - 8) / 40 for i in range(41)]
        zs = [y + 2 + (h * 0.55) * (1 - (2 * (xx - (x + w / 2)) / (w - 8)) ** 2) for xx in xs]
        ax.plot(xs, zs, color=GOLD, lw=2.2)
        for i in range(5, 36, 4):
            ax.plot([xs[i], xs[i]], [y + h * 0.62, zs[i]], color=MUTED, lw=0.8)
    elif kind == "truss":
        top = y + h * 0.78; bot = y + h * 0.48
        ax.plot([x + 3, x + w - 3], [top, top], color=CYAN, lw=1.8)
        ax.plot([x + 3, x + w - 3], [bot, bot], color=CYAN, lw=1.8)
        n = 6
        for i in range(n):
            xa = x + 3 + i * (w - 6) / n
            xb = x + 3 + (i + 1) * (w - 6) / n
            ax.plot([xa, xa], [bot, top], color=GOLD, lw=1.0, alpha=0.8)
            if i % 2 == 0:
                ax.plot([xa, xb], [bot, top], color=MUTED, lw=1.0, alpha=0.8)
            else:
                ax.plot([xa, xb], [top, bot], color=MUTED, lw=1.0, alpha=0.8)
        ax.plot([x + 3, x + 3], [y + 2, bot], color=GOLD, lw=2.0)
        ax.plot([x + w - 3, x + w - 3], [y + 2, bot], color=GOLD, lw=2.0)
    elif kind == "pier":
        ax.plot([x + w / 2, x + w / 2], [y + h * 0.38, y + h * 0.82], color=GOLD, lw=3.0)
        ax.plot([x + w * 0.28, x + w * 0.72], [y + h * 0.38, y + h * 0.38], color=GOLD, lw=2.2)
        for dx in (-w * 0.18, w * 0.18):
            ax.plot([x + w / 2 + dx, x + w / 2 + dx], [y + 2, y + h * 0.34], color=CYAN, lw=2.0)
        for yy in [y + 2 + k * h * 0.07 for k in range(5)]:
            ax.plot([x + w * 0.26, x + w * 0.74], [yy, yy], color=LINE, lw=0.6, alpha=0.6)



def archetypes():
    fig, ax = canvas(16, 10)
    header(ax, "ARCHETYPES", "Seven parametric generators, eleven playbooks",
           "Each generator maps a structured brief to elements, sections, constraints, mesh, steps, and an audit trail.")
    items = [
        ("girder", "Girder grillage", "梁桥 · B31 + SPRINGA"),
        ("box", "Box-girder shell", "箱梁 · S4R + B31"),
        ("cable", "Cable-stayed", "斜拉桥 · B31 + T3D2"),
        ("susp", "Suspension", "悬索桥 · B31 + T3D2"),
        ("arch", "Arch", "拱桥 · B31 + T3D2/B31"),
        ("truss", "Truss", "桁架桥 · T3D2 + B31"),
        ("pier", "Pier + foundation", "桥墩基础 · B31 + SPRINGA"),
    ]
    for i, (kind, en, zh) in enumerate(items):
        col, row = i % 4, i // 4
        x = 6 + col * 38
        y = 41 - row * 29
        ax.add_patch(FancyBboxPatch((x, y), 35, 27, boxstyle="round,pad=0.5,rounding_size=1.2",
                                    linewidth=1.1, edgecolor=LINE, facecolor=PANEL))
        ax.text(x + 2.5, y + 24.6, en, fontsize=11, color="#FFFFFF", weight="bold", va="top")
        ax.text(x + 2.5, y + 21.6, zh, fontsize=8.5, color=MUTED, va="top")
        draw_bridge(ax, kind, x + 1, y + 2, 33, 17)
    # legend / extra playbooks
    ax.add_patch(FancyBboxPatch((6, 2), 148, 7, boxstyle="round,pad=0.5,rounding_size=1.2",
                                linewidth=1, edgecolor=LINE, facecolor="#0A1428"))
    ax.text(9, 7.8, "ALSO IN THE PLAYBOOK", fontsize=8.0, color=CYAN, weight="bold", va="top")
    ax.text(9, 4.6, "Rigid-frame   ·   Composite steel–concrete   ·   Railway / track–bridge   ·   Pedestrian / vibration serviceability   ·   Segmental / prestressed   ·   Masonry arch",
            fontsize=8.4, color=MUTED, va="top")
    save(fig, "archetypes.png")


if __name__ == "__main__":
    architecture()
    workflow()
    validation()
    archetypes()
