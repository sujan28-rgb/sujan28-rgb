"""Render the public profile activity panel from GitHub's contribution calendar."""
from collections import Counter
from xml.sax.saxutils import escape
import json
import subprocess
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

query = """
{
  user(login: "sujan28-rgb") {
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionCount contributionLevel } }
      }
    }
  }
}
"""
raw = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query])
user = json.loads(raw)["data"]["user"]
calendar = user["contributionsCollection"]["contributionCalendar"]
weeks = calendar["weeks"]
days = [day for week in weeks for day in week["contributionDays"]]
active = sum(day["contributionCount"] > 0 for day in days)
peak = max(day["contributionCount"] for day in days)
first, last = (date.fromisoformat(day["date"]) for day in (days[0], days[-1]))
period = f"{first:%d %b %Y} – {last:%d %b %Y}"
parts = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 364" role="img" aria-labelledby="title desc">
<title id="title">GitHub activity · SUJAN D A</title>
<desc id="desc">{period}. {calendar['totalContributions']} contributions across {active} active days. Tall violet blocks mark busier days.</desc>
<style>
@keyframes rise {{ from {{ transform:scaleY(.08) }} to {{ transform:scaleY(1) }} }}
@media (prefers-reduced-motion:no-preference) {{ .tower {{ animation:rise 0.85s ease-out backwards }} }}
</style>
<defs><linearGradient id="bg"><stop stop-color="#101420"/><stop offset="1" stop-color="#241b40"/></linearGradient></defs>
<rect x="1" y="1" width="958" height="362" rx="14" fill="url(#bg)" stroke="#40345e"/>
<g font-family="Segoe UI,Arial,sans-serif"><text x="32" y="39" fill="#c6baff" font-size="16" letter-spacing="2">CONTRIBUTION SKYLINE</text>
<text x="928" y="39" text-anchor="end" fill="#c5bdd6" font-size="15">{period}</text>"""]
stats = [(user["repositories"]["totalCount"], "Public repositories"),
         (calendar["totalContributions"], "Contributions"), (active, "Active days"), (peak, "Best day")]
for index, (value, label) in enumerate(stats):
    x = 32 + 230 * index
    parts.append(f'<text x="{x}" y="98" fill="#faf8ff" font-size="39" font-weight="700">{value}</text><text x="{x}" y="124" fill="#c5bdd6" font-size="17">{label}</text>')
parts.append('<path d="M32 148H928" stroke="#463955"/>')
levels = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
colors = ["#312b45", "#7358ad", "#9575d6", "#b092f0", "#d5bdff"]
for week_no, week in enumerate(weeks):
    for day in week["contributionDays"]:
        row = day["weekday"]
        level = levels.index(day["contributionLevel"])
        x = 38 + week_no * 16 + (6 - row) * 7
        y = 237 + row * 8
        h = [0, 12, 26, 45, 70][level]
        motion = f' class="tower" style="transform-origin:{x}px {y}px;animation-delay:{week_no * 14}ms"' if h else ""
        parts.append(f'<g{motion}><title>{day["date"]}: {day["contributionCount"]} contributions</title>')
        if h:
            parts.append(f'<path d="M{x-6} {y-h}l7 3v{h}l-7 -3z" fill="#6d559a"/><path d="M{x+1} {y-h+3}l7 -3v{h}l-7 3z" fill="#503b7b"/>')
        parts.append(f'<path d="M{x-6} {y-h}l7 -3 7 3 -7 3z" fill="{colors[level]}"/></g>')
parts.append('<text x="32" y="333" fill="#c5bdd6" font-size="16">Each tile is one day. Taller towers mark more activity.</text></g></svg>')
svg = "\n".join(parts) + "\n"
ET.fromstring(svg)
Path("assets/activity/skyline.svg").write_text(svg, encoding="utf-8")

def panel(title, body, subtitle):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 466 192" role="img" aria-label="{title}">
<defs><linearGradient id="panel"><stop stop-color="#101420"/><stop offset="1" stop-color="#241b40"/></linearGradient></defs>
<rect x="1" y="1" width="464" height="190" rx="14" fill="url(#panel)" stroke="#40345e"/>
<g font-family="Segoe UI,Arial,sans-serif" fill="#f6f2ff">
<text x="24" y="34" font-size="16" fill="#c6baff" letter-spacing="2">{title}</text>
{body}
<text x="24" y="171" font-size="14" fill="#c5bdd6">{subtitle}</text></g></svg>"""


def write_card(name, content):
    ET.fromstring(content)
    Path(f"assets/activity/{name}.svg").write_text(content + "\n", encoding="utf8")


# The current calendar day remains open until it ends.
run = best = 0
for day in days:
    run = run + 1 if day["contributionCount"] else 0
    best = max(best, run)
current = run
if not days[-1]["contributionCount"]:
    for day in reversed(days[:-1]):
        if not day["contributionCount"]:
            break
        current += 1

streak = ""
for x, value, label in [(24, current, "Current streak"), (248, best, "Best in this period")]:
    unit = "day" if value == 1 else "days"
    streak += f'<text x="{x}" y="101" font-size="38" font-weight="700">{value} {unit}</text><text x="{x}" y="128" font-size="16" fill="#c5bdd6">{label}</text>'
write_card("streak", panel("CONTRIBUTION STREAK", streak, period))


def api(path, *flags):
    return json.loads(subprocess.check_output(["gh", "api", path, *flags]))


sizes = Counter()
pages = api("users/sujan28-rgb/repos?type=owner&per_page=100", "--paginate", "--slurp")
for page in pages:
    for repo in page:
        if not repo["fork"] and not repo["private"]:
            sizes.update(api(f"repos/{repo['full_name']}/languages"))
total = sum(sizes.values())
bars = []
for i, (language, size) in enumerate(sizes.most_common(4)):
    y = 63 + 24 * i
    share = size / total
    bars.append(f'<text x="24" y="{y}" font-size="16">{escape(language)}</text><rect x="158" y="{y-9}" width="199" height="7" rx="3" fill="#393049"/><rect x="158" y="{y-9}" width="{199*share:.2f}" height="7" rx="3" fill="#b499f4"/><text x="441" y="{y}" text-anchor="end" font-size="15">{share:.1%}</text>')
if not bars:
    bars.append('<text x="24" y="94" font-size="16">No language data available yet.</text>')
write_card("languages", panel("TOP LANGUAGES", "".join(bars), "Share of code bytes in public, non-fork repositories"))
