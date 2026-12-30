"""Draw the last year of public contributions as a city at night: python panels/city.py"""
import datetime
import random
import re
import urllib.request

from svgkit import AMBER, MUTED, PAPER, Panel

SOURCE = "https://github.com/users/V1shnuuu/contributions"
LIGHTS = ["#2a1850", "#7a45c9", "#b57bff", "#ffb765", "#ffe9c4"]


def read(page):
    """Return [(date, level, count)] in date order from GitHub's public calendar."""
    counts = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions?', page))
    days = []
    for cell in re.findall(r"<td[^>]*data-date[^>]*>", page):
        attribute = dict(re.findall(r'([\w-]+)="([^"]*)"', cell))
        count = counts[attribute["id"]]
        days.append((datetime.date.fromisoformat(attribute["data-date"]), int(attribute["data-level"]), 0 if count == "No" else int(count.replace(",", ""))))
    if not 365 <= len(days) <= 371:
        raise ValueError(f"expected a year of contributions, found {len(days)} days")
    return sorted(days)


def months(days):
    """Group days into weeks, and weeks into the month in which each week starts."""
    start = days[0][0]
    weeks = {}
    for day in days:
        weeks.setdefault((day[0] - start).days // 7, []).append(day)
    groups = []
    for week in weeks.values():
        name = week[0][0].strftime("%b")
        if not groups or groups[-1][0] != name:
            groups.append((name, []))
        groups[-1][1].append(week)
    return groups


def city(days, narrow):
    total, active = sum(d[2] for d in days), sum(d[2] > 0 for d in days)
    best = max(days, key=lambda d: d[2])
    best_day = f"{best[0].day} {best[0]:%b}"
    label = f"Who left the lights on? {total} contributions in the last year, on {active} days. The brightest window is {best_day}, with {best[2]}."
    groups = months(days)
    rows = [groups] if not narrow else [groups[: (len(groups) + 1) // 2], groups[(len(groups) + 1) // 2:]]
    width, height = (440, 676) if narrow else (846, 470)
    panel = Panel(width, height, label)
    panel.gradient("facade", [(0, "#1c0d3a", 1), (1, "#0a0418", 1)], 0, 0, 0, 1)
    panel.gradient("sky", [(0, "#0b0518", 1), (.6, "#24104a", 1), (1, "#4a1c74", 1)], 0, 0, 0, 1)
    panel.add(f'<rect width="{width}" height="{height}" fill="url(#sky)"/>')
    if not narrow:
        panel.defs.append('<radialGradient id="halo"><stop offset="0" stop-color="#d9b8ff" stop-opacity=".55"/><stop offset="1" stop-color="#d9b8ff" stop-opacity="0"/></radialGradient>')
        panel.add(f'<circle cx="{width - 74}" cy="74" r="120" fill="url(#halo)"/><circle cx="{width - 74}" cy="74" r="32" fill="#eadcff"/>')
    rng = random.Random(7)
    panel.style("@keyframes twinkle{50%{opacity:.35}}.t{animation:twinkle 4s ease-in-out infinite}")
    panel.text(24 if narrow else 38, 62 if narrow else 68, "Who left the lights on?", 31 if narrow else 40, "deco")
    panel.text(24 if narrow else 38, 90 if narrow else 98, "Each window is a day. Lit means I contributed." if narrow else "Each window is one day of the past year. The brighter it is, the more I contributed.", 15, "body", "#d5c8ee")

    for index, row in enumerate(rows):
        base = (312 if index == 0 else 568) if narrow else 360
        gap, wall = (9, 6) if narrow else (7, 5)
        columns = sum(len(weeks) for _, weeks in row)
        margin = 22 if narrow else 30
        step = (width - 2 * margin - gap * (len(row) - 1) - 2 * wall * len(row)) / columns
        lift = 19 if narrow else 21
        skyline, x = [], 0
        while x < width:
            block = rng.uniform(26, 58)
            skyline.append(f"M{x:.0f} {base}v-{rng.uniform(120, 225):.0f}h{block:.0f}V{base}z")
            x += block + rng.uniform(0, 8)
        panel.add(f'<path d="{"".join(skyline)}" fill="#1a0b36" opacity=".75"/>')
        x = margin
        for name, weeks in row:
            wide = len(weeks) * step + 2 * wall
            tall = 7 * lift + 14
            attic = rng.choice([0, 12, 22, 34, 46]) if len(weeks) > 1 else 0
            roof = base - tall - attic
            shape = rng.randrange(3)
            centre = x + wide / 2
            if shape == 0:
                panel.add(f'<path d="M{centre:.1f} {roof}v-26" stroke="#3b1d6b" stroke-width="2"/><circle class="t" cx="{centre:.1f}" cy="{roof - 27}" r="2.500" fill="#ff5c7c"/>')
            elif shape == 1:
                panel.add(f'<rect x="{centre - wide * .28:.1f}" y="{roof - 12}" width="{wide * .56:.1f}" height="13" fill="#1c0d3a"/>')
            else:
                panel.add(f'<path d="M{centre - 7:.1f} {roof}v-9h14v9M{centre - 9:.1f} {roof - 9}l9 -8 9 8z" fill="#1c0d3a" stroke="#12082a"/>')
            panel.add(f'<rect x="{x:.1f}" y="{roof}" width="{wide:.1f}" height="{tall + attic}" fill="url(#facade)" stroke="#7d4bd0" stroke-opacity=".5"/>')
            if attic:
                panel.add(f'<path d="M{x - 2:.1f} {roof + attic + 2}h{wide + 4:.1f}" stroke="#7d4bd0" stroke-opacity=".6" stroke-width="2"/>')
            for column, week in enumerate(weeks):
                for date, level, count in week:
                    line = (date.weekday() + 1) % 7
                    wx, wy = x + wall + column * step + 1.4, roof + attic + 9 + line * lift
                    glow = f' class="t" style="animation-delay:-{rng.uniform(0, 4):.1f}s"' if level and rng.random() < .3 else ""
                    if level >= 3:
                        panel.add(f'<rect x="{wx - 2:.1f}" y="{wy - 2:.1f}" width="{step + 1.2:.1f}" height="{lift - 2}" rx="3" fill="{LIGHTS[level]}" opacity=".28"/>')
                    panel.add(f'<rect{glow} x="{wx:.1f}" y="{wy:.1f}" width="{step - 2.8:.1f}" height="{lift - 6}" rx="1.500" fill="{LIGHTS[level]}"/>')
            if len(weeks) > 1:
                panel.text(centre, base + 18, name, 12, "body", "#cbb8ea", "middle")
            x += wide + gap
        panel.add(f'<path d="M0 {base}h{width}" stroke="#6a37b0" stroke-opacity=".6"/>')

    panel.rain(40 if narrow else 80, opacity=.2)
    facts = [(str(total), "contributions"), (str(active), "days with the lights on"), (str(best[2]), f"on {best_day}, the brightest")]
    for i, (figure, words) in enumerate(facts):
        if narrow:
            x, y = 24 + i * 136, 634
            panel.text(x, y, figure, 28, "deco", AMBER if i == 2 else PAPER)
            panel.text(x, y + 22, ["contributions", "days lit", f"on {best_day}"][i], 14, "body", MUTED)
        else:
            x = 38 + i * 262
            used = panel.text(x, 434, figure, 38, "deco", AMBER if i == 2 else PAPER)
            panel.text(x + used + 11, 430, words, 14.5, "body", MUTED)
    return panel


def draw(page):
    days = read(page)
    city(days, False).save("city.svg")
    city(days, True).save("city-mobile.svg")


if __name__ == "__main__":
    with urllib.request.urlopen(SOURCE, timeout=30) as reply:
        draw(reply.read().decode())
