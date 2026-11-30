"""Generate the BU-template CacheShift poster (40 x 30 in, landscape) as a design-canvas file."""
import re
from pathlib import Path

W, H = 2000, 1500            # 40 x 30 in at 50 px per inch (1 pt = 0.694 px)
INK, MUTED = "#14202B", "#46525E"
RED = "#A40800"              # template section bars
HEAD = "#98B3CD"             # template header band
BORDER = "#BDBDBD"
WRONG, FIX, CHEAP, DEAR = "#B8322F", "#1F8A70", "#3D6FB6", "#A8740F"
FIX_DARK = "#13614E"
QR = "/_blob/ed9aa3173b6bfb387a2579c2951b58d8"
BU = "/_blob/483cf9a1e0d8a56dd83316859996cac1"
ECE = "/_blob/3a2594a15ce9afd764477b1bf46d2d7d"

BODY = 27        # ~39 pt
SMALL = 23       # ~33 pt
LABEL_W, BAR_W, VAL_W = 252, 214, 88
ROW = f"display: grid; grid-template-columns: {LABEL_W}px {BAR_W}px {VAL_W}px; align-items: center; gap: 10px"


def box(title, inner, grow=False, gap=12, title_px=32, justify="flex-start"):
    flex = "flex: 1;" if grow else ""
    return f"""<section style="{flex} display: flex; flex-direction: column; background: #ffffff; border: 2px solid {BORDER}; border-radius: 16px; overflow: hidden">
<h2 style="margin: 0; background: {RED}; color: #ffffff; text-align: center; font-size: {title_px}px; line-height: 1; font-weight: 600; padding: {12 + (32 - title_px) // 2}px 12px {13 + (32 - title_px) // 2}px">{title}</h2>
<div style="flex: 1; padding: 14px 22px 16px; display: flex; flex-direction: column; justify-content: {justify}; gap: {gap}px">
{inner}
</div>
</section>"""


def bullets(items, gap=8):
    lis = "\n".join(f"<li>{t}</li>" for t in items)
    return f'<ul style="margin: 0; padding-left: 30px; display: flex; flex-direction: column; gap: {gap}px">\n{lis}\n</ul>'


def caption(t):
    return f'<p style="margin: 0; color: {MUTED}; font-size: {SMALL}px; line-height: 1.25">{t}</p>'


def bar_rows(rows, vmax, track=True, bar_h=28, gap=6):
    """rows: (label, value, text, colour, lo, hi, strong)"""
    out = []
    for label, v, text, colour, lo, hi, strong in rows:
        w = round(BAR_W * v / vmax)
        bg = "background: #E4E9EE;" if track else ""
        inner = f'<div style="position: absolute; left: 0; top: 0; width: {w}px; height: {bar_h}px; background: {colour}"></div>' if w else ""
        if lo is not None:
            l, r = round(BAR_W * lo / vmax), round(BAR_W * hi / vmax)
            inner += f'<div style="position: absolute; left: {l}px; top: {bar_h // 2 - 1}px; width: {max(r - l, 2)}px; height: 3px; background: {INK}"></div>'
        lab_style = f' style="font-weight: 600; color: {FIX_DARK}"' if strong else ""
        val_style = f"font-weight: 700; color: {FIX_DARK}" if strong else "font-weight: 700"
        out.append(f'<div style="{ROW}"><span{lab_style}>{label}</span><div style="position: relative; height: {bar_h}px; {bg}">{inner}</div><span style="{val_style}">{text}</span></div>')
    return f'<div style="display: flex; flex-direction: column; gap: {gap}px">\n' + "\n".join(out) + "\n</div>"


def dot_rows(rows, lo_ax, hi_ax, band, centre, ticks, colour_last=False):
    """Dot-and-range chart on a shared axis; band = (lo, hi) shaded region; centre = reference line."""
    def x(v):
        return round(BAR_W * (v - lo_ax) / (hi_ax - lo_ax))
    out = []
    for i, (label, est, lo, hi, text) in enumerate(rows):
        dot = FIX if (colour_last and i == len(rows) - 1) else INK
        val_style = f"font-weight: 700; color: {FIX_DARK}" if dot == FIX else "font-weight: 700"
        out.append(
            f'<div style="{ROW}"><span>{label}</span><div style="position: relative; height: 30px">'
            f'<div style="position: absolute; left: {x(band[0])}px; top: 0; width: {x(band[1]) - x(band[0])}px; height: 30px; background: #E1E9F1"></div>'
            f'<div style="position: absolute; left: {x(centre)}px; top: 0; width: 2px; height: 30px; background: #7A8794"></div>'
            f'<div style="position: absolute; left: {x(lo)}px; top: 14px; width: {x(hi) - x(lo)}px; height: 3px; background: {INK}"></div>'
            f'<div style="position: absolute; left: {x(est) - 9}px; top: 6px; width: 18px; height: 18px; border-radius: 50%; background: {dot}"></div>'
            f'</div><span style="{val_style}">{text}</span></div>')
    tick = "".join(f'<span style="position: absolute; left: {x(v)}px; top: 0; transform: translateX(-50%)">{t}</span>' for v, t in ticks)
    out.append(f'<div style="{ROW}; font-size: {SMALL - 2}px; color: {MUTED}"><span></span><div style="position: relative; height: 26px">{tick}</div><span></span></div>')
    return '<div style="display: flex; flex-direction: column; gap: 6px">\n' + "\n".join(out) + "\n</div>"


def diagram():
    s = 1.45  # scale the original 304 x 192 diagram
    def node(l, t, text, border, bg="#ffffff", bold=False):
        fw = "font-weight: 600;" if bold else ""
        return (f'<div style="position: absolute; left: {round(l*s)}px; top: {round(t*s)}px; width: {round(80*s)}px; height: {round(48*s)}px; '
                f'box-sizing: border-box; padding: 4px; display: flex; align-items: center; justify-content: center; text-align: center; '
                f'background: {bg}; border: 3px solid {border}; border-radius: 10px; {fw}">{text}</div>')
    def arrow(i, l, t, w, h, d, colour, label):
        return (f'<svg role="img" aria-label="{label}" width="{round(w*s)}" height="{round(h*s)}" viewBox="0 0 {w} {h}" preserveAspectRatio="none" '
                f'style="position: absolute; left: {round(l*s)}px; top: {round(t*s)}px; width: {round(w*s)}px; height: {round(h*s)}px; overflow: visible; fill: none; stroke: {colour}; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round">'
                f'<defs><marker id="dc-arrow-head-filled-{i}" orient="auto" markerWidth="5" markerHeight="5" refX="2" refY="2" overflow="visible"><path d="M0 0 L4 2 L0 4 Z" fill="{colour}" stroke="none" style="stroke: none; fill: {colour}; fill: context-stroke"/></marker></defs>'
                f'<path d="{d}" marker-end="url(#dc-arrow-head-filled-{i})"></path></svg>')
    parts = [
        arrow(1, 80, 92, 31, 8, "M 0 4 L 27 4", "#4A5866", "From Your app to Cache"),
        arrow(2, 192, 92, 31, 8, "M 0 4 L 27 4", "#4A5866", "From Cache to Router, when no saved question matches"),
        arrow(3, 148, 120, 8, 23, "M 4 0 L 4 19", FIX, "From Cache to Saved answer, when a saved question matches"),
        arrow(4, 260, 49, 8, 23, "M 4 23 L 4 4", CHEAP, "From Router up to Cheap model, for easy questions"),
        arrow(5, 260, 120, 8, 23, "M 4 0 L 4 19", DEAR, "From Router down to Expensive model, for hard questions"),
        node(0, 72, "Your app", "#4A5866"),
        node(112, 72, "Cache", FIX, bold=True),
        node(224, 72, "Router", INK, bold=True),
        node(224, 0, "Cheap model", CHEAP, "#E6EDF7"),
        node(224, 144, "GPT-4", DEAR, "#F7EEDC"),
        node(112, 144, "Saved answer", FIX, "#E1F2EC"),
    ]
    return (f'<div style="position: relative; width: {round(304*s)}px; height: {round(192*s)}px; align-self: center; flex: none; font-size: {SMALL}px; line-height: 1.1">\n'
            + "\n".join(parts) + "\n</div>")


# ---------------------------------------------------------------- content
col1 = [
    box("Goal", f"""<p style="margin: 0; font-size: 31px; line-height: 1.25; font-weight: 700">Cut AI costs without adding errors.</p>
{bullets([
    "<b>Cache:</b> reuses answers for near-matches",
    "<b>Router:</b> easy → cheap, hard → GPT-4",
    "<b>Risk:</b> a question gets another's answer",
])}"""),
    box("What we built", f"""{diagram()}
<div style="display: flex; align-items: center; justify-content: space-between; gap: 16px">
{bullets([
    "Report: wrong answers first",
    "Safe-setting finder",
    "<b>Live dashboard: demo here</b>",
])}
<div style="display: flex; flex-direction: column; align-items: center; gap: 4px; flex: none">
<img src="{QR}" alt="QR code linking to the CacheShift GitHub repository" style="width: 124px; height: 124px">
<span style="font-size: {SMALL - 3}px; line-height: 1.1">Code and data</span>
</div>
</div>""", grow=True, justify="space-evenly"),
    box("How we tested", bullets([
        "Recorded GPT-4 and Mixtral answers",
        "Graded MMLU, HellaSwag, ARC; 777k chat prompts",
        "95% ranges; plans fixed before runs",
    ])),
]

wrong_chart = bar_rows([
    ("ARC", 0, "0", WRONG, None, None, False),
    ("MMLU", 41.2, "41", WRONG, 36.4, 46.6, False),
    ("MMLU + fix", 4.9, "4.9", FIX, 3.3, 6.6, True),
    ("HellaSwag", 32.6, "33", WRONG, 27.5, 38.1, False),
    ("HellaSwag + fix", 21.3, "21", WRONG, 17.0, 25.6, False),
], 50, bar_h=36, gap=12)

cost_chart = bar_rows([
    ("GPT-4 only", 1.45, "$1.45", DEAR, None, None, False),
    ("Router", 0.70, "$0.70", CHEAP, None, None, False),
    ("Router + cache", 0.33, "$0.33", FIX, None, None, False),
    ("… + fix", 0.35, "$0.35", FIX, None, None, False),
], 1.5, track=False, bar_h=36, gap=12)

G = '<div style="display: flex; flex-direction: column; gap: 10px">'
col2 = [
    box("Results: wrong answers and cost", f"""{G}
<h3 style="margin: 0; font-size: 30px; line-height: 1.2; font-weight: 700">Wrong answers the cache caused</h3>
{caption("Per 1,000 answers, match setting 0.90 (of 1)")}
{wrong_chart}
{bullets(["Cause: same long intro, different question"])}
</div>
<div style="background: #E1F2EC; border-left: 8px solid {FIX}; padding: 18px 22px; display: flex; flex-direction: column; gap: 8px">
<h3 style="margin: 0; font-size: 30px; line-height: 1.2; font-weight: 700; color: {FIX_DARK}">The fix: compare only what differs</h3>
{bullets(["Ignore the intro two questions share"], gap=4)}
<div style="display: flex; align-items: baseline; gap: 18px; margin: 4px 0">
<span style="font-size: 68px; line-height: 1; font-weight: 800; color: {FIX_DARK}; white-space: nowrap; flex: none">41 → 4.9</span>
<span style="font-size: {BODY}px; line-height: 1.2">MMLU, per<br>1,000: <b>−88%</b></span>
</div>
{bullets(["HellaSwag: only −35%"], gap=4)}
</div>
{G}
<h3 style="margin: 0; font-size: 30px; line-height: 1.2; font-weight: 700">The cache halves the bill</h3>
{caption("Per 1,000 MMLU questions")}
{cost_chart}
</div>""", grow=True, gap=14, justify="space-between"),
]

drift_chart = dot_rows([
    ("Real chat traffic", 2.2, 0.3, 4.1, "+2.2"),
    ("MMLU", 1.3, 0.6, 1.9, "+1.3"),
    ("Repeated easy Qs", 0.3, -0.5, 1.1, "+0.3"),
    ("Repeated hard Qs", 1.5, 0.8, 2.2, "+1.5"),
], -4, 6, (-3, 3), 0, [(-3, "−3"), (0, "0"), (3, "+3"), (6, "+6")])

retune_chart = dot_rows([
    ("970 requests", 55.3, 48.8, 61.9, "55%"),
    ("13,750 requests", 50.2, 48.6, 52.0, "50%"),
], 45, 63, (47, 53), 50, [(47, "47"), (50, "50"), (53, "53"), (60, "60%")], colour_last=True)

refs = box("References", f"""<div style="display: flex; flex-direction: column; gap: 4px; font-size: {SMALL - 3}px; line-height: 1.25">
<span>RouterBench (Hu et al., 2024)</span><span>RouteLLM (Ong et al., 2024)</span><span>MMLU, ARC and HellaSwag benchmarks</span>
</div>""", gap=0, title_px=27)
acks_text = "EC601 course staff, and the RouterBench and RouteLLM teams for open data and models."
acks = box("Acknowledgments", f'<p style="margin: 0; font-size: {SMALL - 3}px; line-height: 1.3">{acks_text}</p>', gap=0, title_px=27)
refs_row = f'<div style="display: grid; grid-template-columns: 1fr 1fr; gap: 18px">\n{refs}\n{acks}\n</div>'

col3 = [
    box("Results: router budget", f"""<h3 style="margin: 0; font-size: 30px; line-height: 1.2; font-weight: 700">The budget barely moved</h3>
{caption("Cache's effect on share sent to GPT-4, points")}
{drift_chart}
<h3 style="margin: 6px 0 0; font-size: 30px; line-height: 1.2; font-weight: 700">Router re-tuning needs volume</h3>
{caption("Share sent to GPT-4 after re-tuning; plan 50%")}
{retune_chart}""", gap=10),
    box("Conclusions", bullets([
        "Turn the cache on: <b>half the cost</b>",
        "Count wrong answers on <b>your</b> questions",
        "Start at <b>0.95</b>; add the fix for long intros",
        "Re-tune only with thousands of requests",
    ]), grow=True, justify="center"),
    refs_row,
]


def column(items):
    return '<div style="display: flex; flex-direction: column; gap: 18px; min-height: 0">\n' + "\n".join(items) + "\n</div>"


page = f"""<div style="width: {W}px; height: {H}px; box-sizing: border-box; padding: 28px 36px 20px; background: #ffffff; color: {INK}; font-family: Inter, Arial, sans-serif; font-size: {BODY}px; line-height: 1.3; display: flex; flex-direction: column; gap: 22px">

<header style="background: {HEAD}; border-radius: 48px; padding: 18px 40px; display: flex; align-items: center; gap: 32px">
<img src="{BU}" alt="Boston University logo" style="height: 116px; width: auto; flex: none">
<div style="flex: 1; display: flex; flex-direction: column; align-items: center; gap: 8px; text-align: center">
<h1 style="margin: 0; font-size: 80px; line-height: 1; font-weight: 800; letter-spacing: -0.01em">CacheShift</h1>
<p style="margin: 0; font-size: 38px; line-height: 1.15; font-weight: 600">Halve the AI bill; catch the cache's wrong answers</p>
<p style="margin: 0; font-size: 30px; line-height: 1.2">Spencer Aldrich, Anthony Capraru</p>
</div>
<img src="{ECE}" alt="Boston University Electrical and Computer Engineering logo" style="height: 104px; width: auto; flex: none">
</header>

<main style="flex: 1; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 30px; min-height: 0">
{column(col1)}
{column(col2)}
{column(col3)}
</main>

<footer style="text-align: center; font-size: 30px; font-weight: 700; line-height: 1">EC601 Product Design in ECE Poster Session, December 4, 2026</footer>
</div>"""

doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>CacheShift poster</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;display=swap" rel="stylesheet">
<style>
body{{margin:0}}
a{{color:#1F6E5A}}
</style>
</helmet>
{page}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{W},"height":{H}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
"""

out = Path(__file__).parent / "project" / "Main.dc.html"
out.write_text(doc)

# preview copy: no support.js, helmet unwrapped, blobs swapped for local files
prev = doc.replace('<script src="./support.js"></script>', "")
prev = prev.replace("<helmet>", "<div hidden>").replace("</helmet>", "</div>")
prev = prev.replace(QR, "qr-repo.svg").replace(BU, "logos/bu@4x.png").replace(ECE, "logos/bu-ece.png")
(Path(__file__).parent / "preview.html").write_text(prev)

text = re.sub(r"<svg.*?</svg>", " ", page, flags=re.S)
text = re.sub(r"<[^>]+>", " ", text)
words = re.findall(r"[A-Za-z0-9$][\w$.,%+×−\-']*", text)
print("words on poster:", len(words))
