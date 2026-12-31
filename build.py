"""Draws terminal.svg: fastfetch on Arch, plus the public contribution graph. Standard library only."""

import re
import urllib.request
from datetime import date
from html import escape

USER = "yeshwanth-aiplanet"
W, H, CH = 880, 652, 8.4
LOGO = r'''
                  -`
                 .o+`
                `ooo/
               `+oooo:
              `+oooooo:
              -+oooooo+:
            `/:-:++oooo+:
           `/++++/+++++++:
          `/++++++++++++++:
         `/+++ooooooooooooo/`
        ./ooosssso++osssssso+`
       .oossssso-````/ossssss+`
      -osssssso.      :ssssssso.
     :osssssss/        osssso+++.
    /ossssssss/        +ssssooo/-
  `/ossssso+/:-        -:/+osssso+-
 `+sso+:-`                 `.-/+oso:
`++:.                           `-/+/
.`                                 `/'''.strip("\n").split("\n")
INFO = [
    ("OS", "Arch Linux x86_64 (btw)"), ("Host", "AI Planet"), ("WM", "Hyprland (Wayland)"),
    ("Shell", "zsh"), ("Terminal", "kitty"), ("Editor", "nvim"), None,
    ("Building", "AI agent workflows"), ("Languages", "Python, TypeScript"), ("Backend", "FastAPI, Temporal"),
    ("Frontend", "React, Tailwind"), ("Data", "Postgres, Redis"),
]
PALETTE = ["#2e3440", "#bf616a", "#a3be8c", "#ebcb8b", "#1793d1", "#b48ead", "#88c0d0", "#e5e9f0"]
LEVELS = ["#1b232c", "#0d4360", "#11668f", "#1793d1", "#7fd0f5"]


def contributions():
    """(total, [(date, level)]) as visitors see them. Fails rather than draw a half-read graph."""
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=30).read().decode()
    days = []
    for td in re.findall(r"<td[^>]*data-date[^>]*>", html):
        day, level = re.search(r'data-date="([\d-]+)"', td), re.search(r'data-level="([0-4])"', td)
        days.append((date.fromisoformat(day[1]), int(level[1])))
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", html)
    if not total or len(days) < 360:
        raise SystemExit("GitHub's contributions page has changed; keeping the current image")
    return total[1], sorted(days)


out = []


def nb(s):  # SVG collapses ordinary spaces
    return escape(s).replace(" ", "\u00a0")


def text(x, y, *parts, extra=""):
    # Each part is placed by its column: renderers drop spaces at the edge of a tspan
    for c, s in parts:
        body = s.lstrip()
        if body:
            out.append(f'<text x="{x + (len(s) - len(body)) * CH:.1f}" y="{y}" class="{c}"{extra}>{nb(body)}</text>')
        x += len(s) * CH


def prompt(y, cmd=""):
    text(28, y, ("b", "[yeshwanth@archlinux "), ("fg", "~"), ("b", "]$ "), ("fg", cmd))


def main():
    total, days = contributions()
    prompt(66, "fastfetch")
    for i, line in enumerate(LOGO):
        s = line.lstrip()
        # A fixed width per row keeps the logo's shape in any monospace font
        width = f' textLength="{len(s) * CH:.1f}" lengthAdjust="spacingAndGlyphs"'
        text(36 + (len(line) - len(s)) * CH, 98 + i * 17, ("b", s), extra=width)

    x, y = 440, 110
    text(x, y, ("b", "yeshwanth"), ("fg", "@"), ("b", "archlinux"))
    out.append(f'<path d="M{x} {y + 10}h160" stroke="#4c566a"/>')
    y += 32
    for row in INFO:
        if row is None:
            y += 10
            continue
        text(x, y, ("b", row[0]))
        text(x + 110, y, ("fg", row[1]))
        y += 20
    out.extend(f'<rect x="{x + i * 26}" y="{y - 2}" width="26" height="15" fill="{c}"/>' for i, c in enumerate(PALETTE))

    prompt(452, "./contributions --last-year")
    first = days[0][0].toordinal() - (days[0][0].weekday() + 1) % 7  # the Sunday the graph starts on
    top, step, month = 490, 15.3, None
    for day, level in days:
        week, dow = divmod(day.toordinal() - first, 7)
        gx = 32 + week * step
        out.append(f'<rect x="{gx:.1f}" y="{top + dow * 14}" width="11.5" height="11" rx="2" fill="{LEVELS[level]}"/>')
        if dow == 0 and day.month != month:
            if day.day <= 7:
                out.append(f'<text x="{gx:.1f}" y="{top - 8}" class="t">{day:%b}</text>')
            month = day.month
    text(28, 608, ("w", total), ("fg", " contributions in the last year"))
    for i, c in enumerate(LEVELS):
        out.append(f'<rect x="{748 + i * 15.3:.1f}" y="598" width="11.5" height="11" rx="2" fill="{c}"/>')
    out.append('<text x="740" y="608" class="t" text-anchor="end">Less</text><text x="828" y="608" class="t">More</text>')
    prompt(634)
    out.append(f'<rect x="{28 + 25 * CH:.1f}" y="621" width="9" height="17" class="cur"/>')

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A terminal on Arch Linux showing fastfetch and a year of contributions">
<style>
text{{font:14px "JetBrains Mono","DejaVu Sans Mono",Menlo,Consolas,monospace;font-variant-ligatures:none}}
.fg{{fill:#d8dee9}} .b{{fill:#1793d1;font-weight:700}} .w{{fill:#fff;font-weight:700}} .t{{fill:#8b98a5;font-size:12px}}
.cur{{fill:#d8dee9;animation:k 1.1s steps(1) infinite}}
@keyframes k{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.cur{{animation:none}}}}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8" fill="#0f1419" stroke="#1793d1" stroke-width="2"/>
<text x="{W / 2}" y="26" text-anchor="middle" class="t">~ : zsh</text>
''' + "\n".join(out) + "\n</svg>\n"
    with open("terminal.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()
