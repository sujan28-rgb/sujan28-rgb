"""Render the SVGs used by the GitHub profile. Uses only the standard library."""

from html import escape
from math import cos, pi, sin
from pathlib import Path
from random import Random
from xml.etree import ElementTree


OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "desktop"
OUTPUT.mkdir(exist_ok=True, parents=True)
SANS = "system-ui, -apple-system, 'Segoe UI', sans-serif"
MONO = "ui-monospace, Consolas, 'Liberation Mono', monospace"


def save(filename, title, width, height, content):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
  <title id="title">{escape(title)}</title>
  <g font-family="{SANS}">{content}</g>
</svg>
'''
    ElementTree.fromstring(svg)
    (OUTPUT / filename).write_text(svg, encoding="utf-8", newline="\n")


def label(x, y, value, size, fill="#eaf2f3", weight=400, anchor="start", mono=False):
    family = f' font-family="{MONO}"' if mono else ""
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{family}>{escape(value)}</text>'


def lights(x, y, radius=4.6):
    return "".join(f'<circle cx="{x+i*(radius*3.2):.1f}" cy="{y}" r="{radius}" fill="{color}"/>' for i, color in enumerate(("#ff796e", "#f8c45a", "#71cc93")))


def shell(x, y, w, h, caption, inner, bar=29, body="#24333c", shadow=False):
    drop = ' filter="url(#shadow)"' if shadow else ""
    return f'''<g transform="translate({x} {y})">
      <rect x=".8" y=".8" width="{w-1.6}" height="{h-1.6}" rx="13" fill="{body}" fill-opacity=".97" stroke="#77939c" stroke-width="1.5"{drop}/>
      <path d="M2 {bar}H{w-2}" stroke="#91a9b0" opacity=".31"/>
      {lights(16,bar/2)}{label(w/2,bar/2+4.6,caption,13,"#d7e4e7",550,"middle")}
      {inner}
    </g>'''


def mountain_path(width, height, baseline, amplitude, phase, seed):
    random = Random(seed)
    samples = []
    for x in range(-5, width+9, 7):
        s = x/width
        y = height*(baseline + amplitude*(.57*sin(2*pi*s+phase)+.30*sin(4*pi*s+phase*.2)+.13*cos(8*pi*s-phase)))
        samples.append(f"{x},{y+random.uniform(-.9,.9):.1f}")
    return "M" + " ".join(samples) + f" L{width+6} {height+1} H-5Z"


def forest(width, height, seed, far):
    rng = Random(seed)
    trees = []
    x = -12
    base = height*(.979 if far else 1.013)
    spacing = (5,9) if far else (9,18)
    color = "#15283b" if far else "#0c1c2d"
    ground = " ".join(f"{u},{base + height*.034*sin(u/width*2*pi-.60)-1:.1f}" for u in range(-4,width+9,6))
    while x < width+12:
        y = base + height*.034*sin(x/width*2*pi-.60)
        tree_height = rng.uniform(.032,.084)*height*(1 if far else 1.15)
        if not far:
            tree_height *= 1 + .65 * abs(x/width-.5)*2
        trees.append(f'<use href="#pine" transform="translate({x:.1f} {y:.1f}) scale({tree_height/100:.3f})"/>')
        x += rng.uniform(*spacing)
    return f'<g fill="{color}"><path d="M{ground}V{height+3}H-8Z"/>' + "".join(trees) + "</g>"


def northern_lights(width, height):
    """Draw a folded ribbon with a luminous lower edge and fine vertical rays."""
    samples = []
    for i in range(181):
        s = i / 180
        x = width * (1.12 * s - .06)
        y = height * (.27 + .095 * sin(2*pi*s - .65)
                      + .052 * sin(4*pi*s + .6) - .16 * sin(pi*s)**6)
        length = height * (.12 + .12 * sin(2*pi*s - .5)**2)
        samples.append((x, y, length))

    def path(points):
        return "M" + " ".join(f"{x:.1f},{y:.1f}" for x,y in points)

    edge = [(x, y) for x,y,_ in samples]
    top = [(x + length*.36, y-length) for x,y,length in reversed(samples)]
    veil = path(edge + top) + "Z"
    rays = []
    for i,(x,y,length) in enumerate(samples):
        strength = .15 + .40 * (.5 + .5*sin(i*.75 + sin(i*.21)))**2
        rays.append(f'<path d="M{x:.1f},{y:.1f}q{length*.09:.1f},{-length*.55:.1f} {length*.36:.1f},{-length:.1f}" stroke-opacity="{strength:.2f}"/>')
    return (f'<path d="{veil}" fill="url(#veil)" opacity=".75"/>'
            f'<path d="{path(edge)}" fill="none" stroke="url(#ribbon)" stroke-width="17" opacity=".54" filter="url(#haze)"/>'
            '<g fill="none" stroke="url(#ray)" stroke-width="1.25">' + "".join(rays) + '</g>'
            f'<path d="{path(edge)}" fill="none" stroke="url(#ribbon)" stroke-width="2.1" opacity=".82" filter="url(#soft)"/>')


def wallpaper(w, h):
    ridges = [(.65,.11,1.5,"#384662"),(.72,.085,-.9,"#303e59"),(.78,.082,1.7,"#293650"),(.84,.065,3.9,"#202f47"),(.92,.043,1.2,"#18283d")]
    layers = "".join(f'<path fill="{color}" d="{mountain_path(w,h,base,amount,phase,i)}"/>' for i,(base,amount,phase,color) in enumerate(ridges))
    rng = Random(28)
    stars = []
    for _ in range(round(w*.21)):
        x,y = rng.uniform(0,w), rng.uniform(30,h*.66)
        radius,opacity = rng.uniform(.48,1.12),rng.uniform(.30,.85)
        stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius:.2f}" opacity="{opacity:.2f}"/>')
    return f'''<defs>
      <linearGradient id="sky" x1=".1" y1="0" x2=".55" y2="1"><stop stop-color="#09142b"/><stop offset=".42" stop-color="#142a47"/><stop offset=".72" stop-color="#3c4869"/><stop offset="1" stop-color="#777795"/></linearGradient>
      <radialGradient id="airglow"><stop stop-color="#449a9e" stop-opacity=".58"/><stop offset="1" stop-color="#266f87" stop-opacity="0"/></radialGradient>
      <linearGradient id="veil" x1="0" y1="0" x2=".08" y2="1"><stop stop-color="#305d91" stop-opacity="0"/><stop offset=".40" stop-color="#50b4ad" stop-opacity=".14"/><stop offset=".76" stop-color="#64d4b5" stop-opacity=".55"/><stop offset="1" stop-color="#8bf3cb" stop-opacity=".66"/></linearGradient>
      <linearGradient id="ribbon"><stop stop-color="#648ac7"/><stop offset=".20" stop-color="#65c6dc"/><stop offset=".54" stop-color="#a0f4d1"/><stop offset=".80" stop-color="#68cfcc"/><stop offset="1" stop-color="#969bd8"/></linearGradient>
      <linearGradient id="ray" x1="0" y1="1" x2=".16" y2="0"><stop stop-color="#cbffe5"/><stop offset=".45" stop-color="#76ddc6" stop-opacity=".56"/><stop offset="1" stop-color="#88a9ee" stop-opacity="0"/></linearGradient>
      <filter id="haze" x="-15%" y="-55%" width="130%" height="220%"><feGaussianBlur stdDeviation="7"/></filter>
      <filter id="soft" x="-6%" y="-15%" width="112%" height="140%"><feGaussianBlur stdDeviation="1.45"/></filter>
      <filter id="shadow" x="-25%" y="-25%" width="155%" height="170%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#18333f" flood-opacity=".3"/></filter>
      <path id="pine" d="M0-100 -7-74 -4-77 -13-57 -7-61 -19-39 -10-44 -25-19 -13-24 -29-6 -3-12 -3 6 3 6 3-12 28-6 13-24 23-19 10-44 18-39 7-61 12-57 4-77 7-74Z"/>
      <clipPath id="screen"><rect width="{w}" height="{h}" rx="13"/></clipPath>
    </defs>
    <rect width="{w}" height="{h}" fill="url(#sky)"/>
    <ellipse cx="{w*.59:.1f}" cy="{h*.29:.1f}" rx="{w*.54:.1f}" ry="{h*.46:.1f}" fill="url(#airglow)"/>
    <g fill="#e2ecf5">{"".join(stars)}</g>
    {northern_lights(w,h)}{layers}{forest(w,h,18,True)}{forest(w,h,34,False)}'''


def menubar(w, compact):
    return f'''<rect width="{w}" height="30" fill="#e9eeed" fill-opacity=".93"/>
      <g transform="translate(14 7)" fill="none" stroke="#30434c" stroke-width="1.6" stroke-linejoin="round">
        <rect width="22" height="15" rx="3"/><path d="m4 11 5-5 4 4 3-3 3 4"/>
      </g>
      {label(45,21,"Sujan’s desktop",15,"#263a44",650)}
      {'' if compact else label(200,21,"Finder",14,"#344953",500)}
      <g transform="translate({w-72} 8)" fill="none" stroke="#40515b" stroke-width="1.6" stroke-linecap="round">
        <path d="M0 5q8-7 16 0M3 8q5-5 10 0m-7 3q2-2 4 0"/><circle cx="8" cy="13" r="1" fill="#40515b" stroke="none"/>
        <rect x="31" y="2" width="18" height="10" rx="2"/><path d="M51 5v4"/><rect x="34" y="5" width="11" height="4" rx=".6" fill="#40515b" stroke="none"/>
      </g>'''


def avatar(cx,cy,r):
    return f'''<g transform="translate({cx} {cy}) scale({r/36})">
      <defs><clipPath id="avatarClip"><circle r="35"/></clipPath></defs>
      <g clip-path="url(#avatarClip)">
        <rect x="-36" y="-36" width="72" height="72" fill="#c9dbe0"/>
        <circle cx="13" cy="-14" r="8" fill="#fff2d5"/>
        <path d="m-39 12 22-20 8 5 9-13 15 18 8-5 21 17v27h-83z" fill="#829eae"/>
        <path d="m-39 17 28-9 13 8 17-8 24 14v19h-82z" fill="#456b7c"/>
        <path d="m-40 23 15-4 19 7 24-6 23 6v16h-81z" fill="#264754"/>
      </g><circle r="35.3" fill="none" stroke="#cedbde" stroke-opacity=".85"/>
    </g>'''


def profile_panel(compact):
    if compact:
        w,h=270,173
        inner = avatar(48,79,26) + label(88,77,"Sujan D A",27,weight=700) + label(88,101,"@sujan28-rgb",14,"#c5d5d9",mono=True)
        inner += label(26,133,"Cybersecurity analyst",17,weight=600) + label(26,154,"AI & large language models",15,"#caddde")
        return shell(20,48,w,h,"Profile",inner,body="#354752",shadow=True)
    w,h=304,263
    inner = avatar(w/2,88,39)
    inner += label(w/2,158,"Sujan D A",35,weight=700,anchor="middle") + label(w/2,184,"@sujan28-rgb",16,"#cfdfdf",anchor="middle",mono=True)
    inner += '<path d="M30 201H274" stroke="#a3b7bd" opacity=".30"/>'
    inner += label(w/2,226,"Cybersecurity analyst",18,weight=650,anchor="middle") + label(w/2,248,"AI & large language models",15,"#cfdddf",anchor="middle")
    return shell(55,61,w,h,"Profile",inner,body="#354752",shadow=True)


def terminal_panel(compact):
    x, y, w = (51, 209, 329) if compact else (333, 133, 515)
    size = 15 if compact else 18
    pad = 17 if compact else 24
    first = 52 if compact else 58
    gap = 20 if compact else 23
    lines = [
        ("$ whoami", "#a6e1d6"),
        ("Sujan Dharma · B.Tech student", "#f2f5f4"),
        ("Amrita Vishwa Vidyapeetham", "#f2f5f4"),
        ("AI Wing Trainee · Intel IoT Club", "#f2f5f4"),
        ("$ ls projects/", "#a6e1d6"),
        ("sentinel-evidence/  lifequest/", "#f4dec0"),
    ]
    inner = "".join(label(pad, first + i*gap, value, size, color, mono=True)
                    for i, (value, color) in enumerate(lines))
    cy = first + len(lines)*gap
    h = cy + (14 if compact else 17)
    inner+=label(pad,cy,"$",size,"#a6e1d6",mono=True)
    inner+='<style>@keyframes blink{50%{opacity:0}}.cursor{animation:blink 1.25s step-end 3}@media(prefers-reduced-motion:reduce){.cursor{animation:none}}</style>'
    inner+=f'<rect class="cursor" x="{pad+size*1.35:.1f}" y="{cy-size*.73:.1f}" width="{size*.48:.1f}" height="{size*.8:.1f}" rx="1" fill="#c4d9da"/>'
    return shell(x,y,w,h,"Terminal",inner,body="#202c35",shadow=True)


for compact in (False,True):
    w,h=(400,408) if compact else (900,439)
    backdrop=wallpaper(w,h)
    defs,scene=backdrop.split("</defs>",1)
    art=defs+"</defs>"+f'<g clip-path="url(#screen)">{scene}{menubar(w,compact)}{profile_panel(compact)}{terminal_panel(compact)}</g>'
    save("whoami-desktop-mobile.svg" if compact else "whoami-desktop.svg","Sujan’s desktop — Profile and Terminal",w,h,art)


def folder(accent):
    return f'''<g transform="translate(22 56)" stroke-linejoin="round">
      <path d="M1 8q0-4 4-4h13l5 5h20q4 0 4 4v20H1Z" fill="{accent}" opacity=".7"/>
      <path d="M1 15h46l-2 20q0 3-4 3H6q-4 0-4-3z" fill="{accent}"/>
      <path d="M4 17h39" stroke="#fff" opacity=".45"/>
    </g>'''


for name,title,caption,sub,stack,accent in [
    ("evidence.svg","Sentinel Evidence","Console","Trace findings to Windows events.","Python · FastAPI · SQLite","#8ed2d5"),
    ("quest.svg","LifeQuest","Quest log","Turn a completed habit into XP.","React · TypeScript · Node.js","#ecc995"),
]:
    inner=folder(accent)+label(82,78,title,23,weight=700)
    inner+=label(22,119,sub,16,"#e0eaec")+label(22,144,stack,14,"#bed0d6",mono=True)
    save(name,title,330,160,shell(0,0,330,160,caption,inner,body="#293b46"))


toolkit=[
    ("Security","Windows events · Normalization · Evidence tracing"),
    ("Languages","Python · TypeScript · JavaScript · SQL"),
    ("Web","React · HTML · CSS · Tailwind CSS · Node.js · FastAPI"),
    ("Storage","SQLite · PostgreSQL · MongoDB"),
]
for compact in (False,True):
    w,h=(400,331) if compact else (880,202)
    inner=''
    for i,(key,value) in enumerate(toolkit):
        y=(53+i*68) if compact else (64+i*36)
        inner+=label(20 if compact else 30,y,key,15 if compact else 17,"#a9d7d6",600,mono=True)
        if compact:
            lines={"Security":["Windows events · Normalization","Evidence tracing"],"Web":["React · HTML · CSS · Tailwind CSS","Node.js · FastAPI"]}.get(key,[value])
            inner+="".join(label(20,y+21+19*j,line,16,"#eff5f5") for j,line in enumerate(lines))
        else:
            inner+=label(178,y,value,20,"#eff5f5")
    save("toolkit-mobile.svg" if compact else "toolkit.svg","System Information — Sujan’s toolkit",w,h,shell(0,0,w,h,"System Information",inner,body="#2b3b47"))


dock_apps=[
    ("projects","Projects","#64bef1","#317bcc",'<path d="M14 23h9l4 4h12v12H14z" fill="#fff"/><path d="M14 29h25" stroke="#5098cf"/>'),
    ("portfolio","Portfolio","#b0a0df","#7560a8",'<rect x="14" y="23" width="26" height="17" rx="3" fill="none" stroke="#fff" stroke-width="2.2"/><path d="M22 23v-3h10v3m-17 7q12 6 24 0" fill="none" stroke="#fff" stroke-width="2"/>'),
    ("linkedin","LinkedIn","#4997cf","#0a66a5",'<text x="27" y="39" fill="white" text-anchor="middle" font-family="Arial,sans-serif" font-size="28" font-weight="700">in</text>'),
    ("mail","Email","#78b9ff","#2f6bce",'<rect x="13" y="22" width="28" height="18" rx="3" fill="#f4fbff"/><path d="m14 24 13 10 13-10" stroke="#5794dd" stroke-width="2" fill="none"/>'),
]
for key,title,top,bottom,icon in dock_apps:
    bg=f'<defs><linearGradient id="a" x2=".16" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient></defs>'
    panel=f'<rect x=".5" y=".5" width="61" height="73" rx="11" fill="#e4eaed" stroke="#a3b5be"/><g transform="translate(4 -2)"><rect x="8" y="11" width="38" height="38" rx="10" fill="url(#a)"/>{icon}</g>'
    save("dock-"+key+".svg",title,62,74,bg+panel+label(31,63,title,11.5,"#263641",650,"middle"))
