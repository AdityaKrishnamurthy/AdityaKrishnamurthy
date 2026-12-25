#!/usr/bin/env python3
"""
Generate a 26-week GitHub contribution heatmap SVG with ordered rounded boxes
for AdityaKrishnamurthy using live public contribution data.
"""

import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USER", "AdityaKrishnamurthy")
REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_SVG = REPO_ROOT / "images" / "heatmap.svg"

# Deep Obsidian + Vibrant Sunset (Plum -> Hot Magenta -> Electric Orange -> Luminous Gold)
BG = "#08090d"
DOT = "#171822"
BORDER = "#222433"
TEXT = "#f8fafc"
TEXT_SEC = "#a5adc0"
TEXT_MUTED = "#6d7489"

# 5-step high-contrast palette: (fill, text_color, border_stroke)
SCALE = [
    ("#12131b", "#3a3f54", "#1e202e"),  # 0 contributions
    ("#4c1d4f", "#fce7f3", "#6b2970"),  # level 1: deep plum + crisp light pink text
    ("#be185d", "#ffffff", "#db2777"),  # level 2: vibrant magenta + pure white text
    ("#f97316", "#08090d", "#fb923c"),  # level 3: electric orange + obsidian text
    ("#facc15", "#08090d", "#fde047"),  # level 4: luminous gold + obsidian text
]


def load_contributions():
    url = f"https://github-contributions-api.jogruber.de/v4/{USERNAME}?y=last"
    req = urllib.request.Request(url, headers={"User-Agent": "AdityaKrishnamurthy-Profile"})
    data = json.loads(urllib.request.urlopen(req, timeout=20).read().decode("utf-8"))
    return data["contributions"]


def main():
    raw = load_contributions()
    days = [(dt.date.fromisoformat(d["date"]), int(d["count"])) for d in raw]
    days.sort(key=lambda x: x[0])

    weeks = []
    cur_week = []
    for d, n in days:
        if d.weekday() == 6 and cur_week:
            weeks.append(cur_week)
            cur_week = []
        cur_week.append((d, n))
    if cur_week:
        weeks.append(cur_week)

    last_26 = weeks[-26:]
    non_zero = sorted(n for w in last_26 for _, n in w if n > 0)
    if non_zero:
        cuts = [non_zero[int(len(non_zero) * f)] for f in (0.25, 0.55, 0.82)]
    else:
        cuts = [1, 2, 3]

    def shade(n: int):
        if n <= 0:
            return SCALE[0]
        lv = sum(n > c for c in cuts)
        return SCALE[min(lv + 1, 4)]

    box = 36.0
    gap = 6.0
    step = box + gap
    origin_x = 48.0
    origin_y = 128.0

    cells = []
    month_labels = []
    seen_months = set()
    last_label_x = -999.0

    for ci, week in enumerate(last_26):
        hx = origin_x + ci * step
        for d, n in week:
            row = (d.weekday() + 1) % 7
            hy = origin_y + row * step

            if (d.year, d.month) not in seen_months and (d.day <= 7 or ci == 0):
                seen_months.add((d.year, d.month))
                if hx - last_label_x >= 55:
                    last_label_x = hx
                    month_labels.append(
                        f'<text x="{hx:.1f}" y="112" class="m" font-size="13.5" font-weight="500" '
                        f'fill="{TEXT_SEC}">{d.strftime("%b")}</text>'
                    )

            fill, fg, stroke = shade(n)
            label_svg = (
                f'<text x="{hx + box / 2:.1f}" y="{hy + box / 2 + 4.5:.1f}" class="m" '
                f'font-size="{12.5 if n < 100 else 10.5}" font-weight="800" '
                f'fill="{fg}" text-anchor="middle">{n}</text>'
                if n > 0
                else ""
            )
            cells.append(
                f'<g class="pop" style="animation-delay:{ci * 0.022:.3f}s">'
                f'<rect x="{hx:.1f}" y="{hy:.1f}" width="{box:.0f}" height="{box:.0f}" rx="8" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
                f"{label_svg}</g>"
            )

    total_6m = sum(n for w in last_26 for _, n in w)
    active_6m = sum(1 for w in last_26 for _, n in w if n > 0)
    best_streak = cur = 0
    for w in last_26:
        for _, n in w:
            if n > 0:
                cur += 1
                best_streak = max(best_streak, cur)
            else:
                cur = 0

    W, H = 1184, 482
    legend_x = 978.0
    legend_y = 442.0
    legend_boxes = [
        f'<rect x="{legend_x + k * 23:.0f}" y="{legend_y:.0f}" width="16" height="16" rx="4" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
        for k, (fill, _, stroke) in enumerate(SCALE)
    ]

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{total_6m:,} contributions in the last 6 months, shown per day.">
<style>
.s{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}}
.m{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.pop{{transform-box:fill-box;transform-origin:center;animation:pop .42s cubic-bezier(.34,1.56,.64,1) both}}
@keyframes pop{{from{{opacity:0;transform:scale(.45)}}to{{opacity:1;transform:scale(1)}}}}
@media (prefers-reduced-motion:reduce){{.pop{{animation:none!important}}}}
</style>
<defs>
  <pattern id="dotgrid" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.1" fill="{DOT}"/>
  </pattern>
  <linearGradient id="sunset-grad" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#ec4899"/>
    <stop offset="52%" stop-color="#f97316"/>
    <stop offset="100%" stop-color="#facc15"/>
  </linearGradient>
</defs>
<rect width="{W}" height="{H}" rx="20" fill="{BG}"/>
<rect width="{W}" height="{H}" rx="20" fill="url(#dotgrid)"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="19.5" fill="none" stroke="{BORDER}"/>
<rect x="48" y="34" width="56" height="3.5" rx="1.75" fill="url(#sunset-grad)"/>
<text x="48" y="72" class="s" font-size="32" font-weight="800" letter-spacing="-0.6" fill="url(#sunset-grad)">{total_6m:,}<tspan fill="{TEXT}" font-size="20" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
<text x="{W - 48}" y="68" class="m" font-size="13.5" fill="{TEXT_MUTED}" text-anchor="end">{active_6m} active days · best streak {best_streak}d</text>
{''.join(month_labels)}
{''.join(cells)}
<text x="48" y="455" class="m" font-size="13.5" fill="{TEXT_MUTED}">contributions per day · @{USERNAME}</text>
<text x="{legend_x - 12:.0f}" y="455" class="m" font-size="13.5" fill="{TEXT_MUTED}" text-anchor="end">less</text>
{''.join(legend_boxes)}
<text x="{legend_x + len(SCALE) * 23 + 6:.0f}" y="455" class="m" font-size="13.5" fill="{TEXT_MUTED}">more</text>
</svg>
'''
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT_SVG} ({len(svg)/1024:.1f} KB) | 6m={total_6m} | active={active_6m} | best={best_streak}d")


if __name__ == "__main__":
    main()
