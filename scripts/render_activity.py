"""Render the public profile activity panel from GitHub's contribution calendar."""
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
        parts.append(f'<g><title>{day["date"]}: {day["contributionCount"]} contributions</title>')
        if h:
            parts.append(f'<path d="M{x-6} {y-h}l7 3v{h}l-7 -3z" fill="#6d559a"/><path d="M{x+1} {y-h+3}l7 -3v{h}l-7 3z" fill="#503b7b"/>')
        parts.append(f'<path d="M{x-6} {y-h}l7 -3 7 3 -7 3z" fill="{colors[level]}"/></g>')
parts.append('<text x="32" y="333" fill="#c5bdd6" font-size="16">Each tile is one day. Taller towers mark more activity.</text></g></svg>')
svg = "\n".join(parts) + "\n"
ET.fromstring(svg)
Path("assets/activity/skyline.svg").write_text(svg, encoding="utf-8")
