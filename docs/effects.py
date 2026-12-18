#!/usr/bin/env python3
"""Draws docs/effects.svg: the main contrasts of the project as a forest plot.

No dependencies. Numbers are copied from the result files named in each row;
this script does not recompute them. Run: python docs/effects.py
"""
from pathlib import Path

# (label, source, mean, low, high) in percentage points; None starts a group.
ROWS = [
    ("A BETTER TEACHER: student of a self-trained teacher vs student of the base model", None),
    ("Template tasks, whole test", "RP10", 2.61, 1.31, 3.91),
    ("   task types seen in training", "RP10", 5.06, 3.37, 6.76),
    ("   held-out task types", "RP10", -2.30, -4.66, 0.07),
    ("Diverse tasks", "E07", 0.46, -0.62, 1.54),
    ("TWO ROUNDS vs one round with the same total budget", None),
    ("Template tasks", "RP10", 0.71, -0.43, 1.85),
    ("Diverse tasks", "E07", -0.14, -1.10, 0.82),
    ("MORE OR DIFFERENT MATERIAL, scored on public exams (HumanEval + MBPP in C#)", None),
    ("Diverse tasks instead of templates", "E07", 0.46, -0.41, 1.32),
    ("3.3x more examples and steps *", "E08", 0.84, 0.05, 1.63),
    ("A MUCH LARGER TEACHER: student of a 14B model vs student of the base model (descriptive)", None),
    ("Diverse tasks", "E07", 3.05, 2.42, 3.68),
]

W = 960
PAD = 32
PLOT_L, PLOT_R = 400, 730
LO, HI = -6.0, 8.0
COL_MEAN, COL_CI = 800, W - PAD
ROW_H, GROUP_H = 30, 44
INK, INK2, GRID, BAND, SERIES, SURFACE = "#191919", "#666666", "#dcdcdc", "#f1f3f5", "#257de0", "#ffffff"
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"


def x(v):
    return PLOT_L + (v - LO) / (HI - LO) * (PLOT_R - PLOT_L)


def num(v):
    return f"{v:+.2f}".replace("-", "\u2212")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


def main():
    top = 118
    body, y = [], top
    spans = []  # vertical extent of each group's plot area
    start = None
    for row in ROWS:
        if row[1] is None:
            if start is not None:
                spans.append((start, y))
            y += GROUP_H - ROW_H
            body.append(f'<text x="{PAD}" y="{y + 4}" font-size="11" font-weight="600" fill="{INK2}" '
                        f'letter-spacing="0.4">{esc(row[0])}</text>')
            y += 14
            start = y
            continue
        label, src, m, lo, hi = row
        cy = y + ROW_H / 2
        body.append(f'<text x="{PAD}" y="{cy + 4.5}" font-size="13.5" fill="{INK}" xml:space="preserve">{esc(label)}'
                    f'<tspan fill="{INK2}" font-size="11.5">  {src}</tspan></text>')
        body.append(f'<line x1="{x(lo):.1f}" x2="{x(hi):.1f}" y1="{cy}" y2="{cy}" stroke="{SERIES}" stroke-width="2"/>')
        for v in (lo, hi):
            body.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{cy - 5}" y2="{cy + 5}" stroke="{SERIES}" stroke-width="2"/>')
        body.append(f'<circle cx="{x(m):.1f}" cy="{cy}" r="5.5" fill="{SERIES}" stroke="{SURFACE}" stroke-width="2"/>')
        body.append(f'<text x="{COL_MEAN}" y="{cy + 4.5}" font-size="13.5" font-weight="600" fill="{INK}" '
                    f'text-anchor="end">{num(m)}</text>')
        body.append(f'<text x="{COL_CI}" y="{cy + 4.5}" font-size="12.5" fill="{INK2}" text-anchor="end">'
                    f'{num(lo)} to {num(hi)}</text>')
        y += ROW_H
    spans.append((start, y))
    axis_y = y + 10
    height = axis_y + 84

    back = []
    for a, b in spans:
        back.append(f'<rect x="{x(-3):.1f}" y="{a}" width="{x(3) - x(-3):.1f}" height="{b - a}" fill="{BAND}"/>')
        for t in range(-6, 9, 3):
            back.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{a}" y2="{b}" stroke="{INK if t == 0 else GRID}" '
                        f'stroke-width="1"/>')
    ticks = "".join(
        f'<text x="{x(t):.1f}" y="{axis_y + 12}" font-size="11.5" fill="{INK2}" text-anchor="middle">'
        f'{"0" if t == 0 else num(t)[:2]}</text>' for t in range(-6, 9, 3))

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" font-family="{FONT}" role="img" aria-labelledby="t d">
<title id="t">After the first round of self-training, almost nothing moved a student by three points</title>
<desc id="d">Forest plot of nine differences in solve rate between student models, in percentage points, with 95% intervals. Only two means reach three points: a self-trained teacher on known task types (+5.06) and the descriptive comparison with a 14B teacher (+3.05, interval 2.42 to 3.68).</desc>
<rect width="{W}" height="{height}" rx="10" fill="{SURFACE}"/>
<text x="{PAD}" y="46" font-size="20" font-weight="700" fill="{INK}">After the first round, almost nothing moved a student by three points</text>
<text x="{PAD}" y="70" font-size="13" fill="{INK2}">Difference in share of tasks solved, percentage points. Every student starts from the same base model (Qwen2.5-Coder-1.5B).</text>
<text x="{COL_MEAN}" y="104" font-size="11.5" font-weight="600" fill="{INK2}" text-anchor="end">Mean</text>
<text x="{COL_CI}" y="104" font-size="11.5" font-weight="600" fill="{INK2}" text-anchor="end">95% interval</text>
<text x="{x(0):.1f}" y="104" font-size="11.5" fill="{INK2}" text-anchor="middle">shaded: under the 3-point threshold set in advance</text>
{chr(10).join(back)}
{chr(10).join(body)}
{ticks}
<text x="{PAD}" y="{axis_y + 44}" font-size="11.5" fill="{INK2}">Dot: mean over 10 independent lines; each student is the average of 3 trainings per line (one for the 14B student). Bar: 95% interval across lines.</text>
<text x="{PAD}" y="{axis_y + 62}" font-size="11.5" fill="{INK2}">* E08: interval from resampling exam questions. The first round itself (not shown) adds +15.9 points on template tasks.</text>
</svg>
'''
    out = Path(__file__).with_name("effects.svg")
    out.write_text(svg, encoding="utf-8", newline="\n")
    print(out, height)


if __name__ == "__main__":
    main()
