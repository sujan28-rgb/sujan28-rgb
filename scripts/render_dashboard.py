"""Desktop contribution dashboard rendered from GitHub API data."""
from datetime import date
from math import cos, sin, pi, log10
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET

BG = "#0c0d17"
TEXT = "#f1effa"
MUTED = "#aaa4c2"
COLORS = ["#42e9ee", "#a887ff", "#79aaff", "#de92ee", "#f8c45a", "#ff9e88"]


def text(x, y, value, size=16, color=TEXT, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(str(value))}</text>'


def polygon(points, fill, stroke="none"):
    coords = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return f'<polygon points="{coords}" fill="{fill}" stroke="{stroke}" stroke-width=".6"/>'


def frame(width, height, title):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title>',
        '<desc id="desc">Daily contribution towers, language share by code bytes, and activity totals. Tower height is proportional to daily contributions. Radar uses a shared logarithmic scale.</desc>',
        '<defs><radialGradient id="aura"><stop stop-color="#6d35d0" stop-opacity=".22"/><stop offset="1" stop-color="#6d35d0" stop-opacity="0"/></radialGradient></defs>',
        f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="13" fill="{BG}" stroke="#34304d"/>',
        f'<ellipse cx="{width*.72}" cy="{height*.45}" rx="{width*.28}" ry="{height*.45}" fill="url(#aura)"/>',
        f'<path d="M2 30H{width-2}" stroke="#75618e" opacity=".31"/>',
        '<g font-family="Segoe UI,Arial,sans-serif">',
        '<circle cx="16" cy="15" r="4.6" fill="#ff796e"/><circle cx="31" cy="15" r="4.6" fill="#f8c45a"/><circle cx="46" cy="15" r="4.6" fill="#a887ff"/>',
        text(width / 2, 20, title, 13, MUTED, "middle"),
    ]


def skyline(weeks):
    parts = []
    peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=0)
    step = 720 / max(len(weeks), 1)
    for week_index, week in enumerate(weeks):
        for day in week["contributionDays"]:
            count = day["contributionCount"]
            x = 111 + week_index * step - day["weekday"] * 10
            y = 145 + week_index * 2.8 + day["weekday"] * 5.5
            height = 72 * count / max(peak, 1)
            a, b, c, d = (x, y), (x+step-1.2, y+2.6), (x+step-11.2, y+8.1), (x-10, y+5.5)
            top = [(px, py-height) for px, py in (a, b, c, d)]
            parts.append(f'<g><title>{day["date"]} · {count} contributions</title>')
            if count:
                parts.append(polygon([top[1], top[2], c, b], "#347f9c"))
                parts.append(polygon([top[2], top[3], d, c], "#384d85"))
            parts.append(polygon(top, "#42e9ee" if count else "#171b30", "#3c4167"))
            parts.append("</g>")
    return "".join(parts)


def languages(sizes):
    parts = [text(0, 0, "Languages", 21), text(0, 25, "Public, non-fork repositories · code bytes", 13, MUTED)]
    entries = sizes.most_common(5)
    other = sum(sizes.values()) - sum(value for _, value in entries)
    if other:
        entries.append(("Other", other))
    total = sum(sizes.values())
    parts.append('<circle cx="78" cy="118" r="57" fill="none" stroke="#28243f" stroke-width="23"/>')
    offset = 0
    for i, (name, value) in enumerate(entries):
        share = value / total
        parts.append(f'<circle cx="78" cy="118" r="57" fill="none" stroke="{COLORS[i]}" stroke-width="23" pathLength="100" stroke-dasharray="{share*100} {100-share*100}" stroke-dashoffset="{-offset}" transform="rotate(-90 78 118)"/>')
        offset += share * 100
        y = 66 + 25 * i
        parts.append(f'<circle cx="167" cy="{y-5}" r="4" fill="{COLORS[i]}"/>')
        parts.append(text(180, y, name, 14))
        parts.append(text(360, y, f"{share:.1%}", 14, MUTED, "end"))
    parts.append(text(78, 115, len(sizes), 26, TEXT, "middle"))
    parts.append(text(78, 137, "languages", 12, MUTED, "middle"))
    if not total:
        parts.append(text(160, 110, "No language data yet", 14, MUTED))
    return "".join(parts)


def radar(collection):
    metrics = [
        ("Commits", collection["totalCommitContributions"]),
        ("Issues", collection["totalIssueContributions"]),
        ("Pull requests", collection["totalPullRequestContributions"]),
        ("Reviews", collection["totalPullRequestReviewContributions"]),
        ("Repositories", collection["totalRepositoryContributions"]),
    ]
    parts = [text(0, 0, "Activity", 21), text(0, 25, "Contribution types · shared log scale", 13, MUTED)]
    cx, cy, radius = 180, 142, 73
    angles = [-pi / 2 + i * 2 * pi / 5 for i in range(5)]
    scale = max(1, max(log10(value + 1) for _, value in metrics))
    for fraction in (.25, .5, .75, 1):
        points = [(cx + radius*fraction*cos(a), cy + radius*fraction*sin(a)) for a in angles]
        parts.append(polygon(points, "none", "#5c527b"))
    for angle in angles:
        parts.append(f'<path d="M{cx} {cy}L{cx+radius*cos(angle)} {cy+radius*sin(angle)}" stroke="#5c527b" stroke-width=".6"/>')
    points = [(cx+radius*log10(value+1)/scale*cos(a), cy+radius*log10(value+1)/scale*sin(a)) for a, (_, value) in zip(angles, metrics)]
    parts.append('<g fill-opacity=".35">' + polygon(points, "#a887ff", "#a887ff") + '</g>')
    for (label, value), angle, point in zip(metrics, angles, points):
        parts.append(f'<circle cx="{point[0]}" cy="{point[1]}" r="3" fill="#42e9ee"/>')
        lx, ly = cx + 104*cos(angle), cy + 97*sin(angle)
        anchor = "middle" if abs(cos(angle)) < .1 else ("start" if cos(angle) > 0 else "end")
        parts.append(text(round(lx, 2), round(ly, 2), f"{label} {value}", 12, MUTED, anchor))
    return "".join(parts)


def render_dashboard(user, sizes):
    collection = user["contributionsCollection"]
    calendar = collection["contributionCalendar"]
    weeks = calendar["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    period = "No contribution dates"
    if days:
        first, last = [date.fromisoformat(d["date"]) for d in (days[0], days[-1])]
        period = f"{first:%d %b %Y} – {last:%d %b %Y}"
    active = sum(d["contributionCount"] > 0 for d in days)
    for mobile in (False, True):
        width, height = (440, 890) if mobile else (880, 790)
        parts = frame(width, height, "Activity Monitor")
        parts += [text(26, 67, "GitHub contributions", 23), text(26, 93, period, 14, MUTED)]
        parts.append(text(26, 132, f'{calendar["totalContributions"]:,} contributions', 23, "#42e9ee"))
        parts.append(text(26, 157, f"{active} active days · {user['repositories']['totalCount']} public repositories", 14, MUTED))
        scale = .48 if mobile else 1
        parts.append(f'<g transform="translate(0 120) scale({scale})">{skyline(weeks)}</g>')
        legend_y = 316 if mobile else 463
        parts.append(text(26, legend_y, "One tower per day · height shows contributions", 13, MUTED))
        parts.append(text(26, legend_y+21, "Oldest → newest", 13, MUTED))
        chart_y = 390 if mobile else 540
        parts.append(f'<g transform="translate(26 {chart_y})">{languages(sizes)}</g>')
        radar_x, radar_y = (26, 645) if mobile else (460, 540)
        parts.append(f'<g transform="translate({radar_x} {radar_y})">{radar(collection)}</g>')
        parts.append("</g></svg>")
        svg = "\n".join(parts) + "\n"
        ET.fromstring(svg)
        suffix = "-mobile" if mobile else ""
        Path(f"assets/activity/desktop{suffix}.svg").write_text(svg, encoding="utf-8")
