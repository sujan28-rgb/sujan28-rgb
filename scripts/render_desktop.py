"""Render the SVGs used by the GitHub profile. Uses only the standard library."""

from html import escape
from pathlib import Path
from xml.etree import ElementTree


OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "desktop"
OUTPUT.mkdir(exist_ok=True, parents=True)
SANS = "system-ui, -apple-system, 'Segoe UI', sans-serif"
MONO = "ui-monospace, Consolas, 'Liberation Mono', monospace"


def save(filename, title, width, height, content):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
  <title id="title">{escape(title)}</title>
  {definitions()}\n  <g font-family="{SANS}">{content}</g>
</svg>
'''
    ElementTree.fromstring(svg)
    (OUTPUT / filename).write_text(svg, encoding="utf-8", newline="\n")


def label(x, y, value, size, fill="#f1effa", weight=400, anchor="start", mono=False):
    family = f' font-family="{MONO}"' if mono else ""
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"{family}>{escape(value)}</text>'


def lights(x, y, radius=4.6):
    return "".join(f'<circle cx="{x+i*(radius*3.2):.1f}" cy="{y}" r="{radius}" fill="{color}"/>' for i, color in enumerate(("#ff796e", "#f8c45a", "#71cc93")))


def shell(x, y, w, h, caption, inner, bar=29, body="url(#glass)", shadow=False):
    drop = ' filter="url(#shadow)"' if shadow else ""
    return f'''<g transform="translate({x} {y})">
      <rect x=".8" y=".8" width="{w-1.6}" height="{h-1.6}" rx="13" fill="{body}" fill-opacity=".97" stroke="#34304d" stroke-width="1.5"{drop}/>
      <path d="M2 {bar}H{w-2}" stroke="#75618e" opacity=".31"/>
      {lights(16,bar/2)}{label(w/2,bar/2+4.6,caption,13,"#a8a4bf",550,"middle")}
      {inner}
    </g>'''



def definitions():
    return """<defs>
      <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#11121f"/><stop offset="1" stop-color="#080910"/></linearGradient>
      <linearGradient id="name" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#c7c8ef" stop-opacity=".38"/><stop offset=".5" stop-color="#7986b8" stop-opacity=".12"/><stop offset="1" stop-color="#b294ff" stop-opacity=".4"/></linearGradient>
      <linearGradient id="edge"><stop stop-color="#39e9ef" stop-opacity="0"/><stop offset=".5" stop-color="#39e9ef"/><stop offset="1" stop-color="#9560ff" stop-opacity="0"/></linearGradient>
      <radialGradient id="cyan"><stop stop-color="#00dbe9" stop-opacity=".25"/><stop offset="1" stop-color="#00dbe9" stop-opacity="0"/></radialGradient>
      <radialGradient id="violet"><stop stop-color="#7835ed" stop-opacity=".4"/><stop offset="1" stop-color="#7835ed" stop-opacity="0"/></radialGradient>
    </defs>"""


def hero(compact):
    w, h = (440, 710) if compact else (900, 610)
    background = f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="18" fill="#080910" stroke="#25263c"/>'
    background += f'<ellipse cx="{w*.12}" cy="{h*.35}" rx="{w*.6}" ry="{h*.7}" fill="url(#violet)"/>'
    background += f'<ellipse cx="{w*.77}" cy="{h*.85}" rx="{w*.5}" ry="{h*.45}" fill="url(#violet)"/>'
    background += f'<ellipse cx="{w*.35}" cy="{h*.5}" rx="{w*.52}" ry="{h*.4}" fill="url(#cyan)"/>'
    background += label(26, 36, "@sujan28-rgb", 13, "#a6a5bb", mono=True)
    name_size = 51 if compact else 103
    name_y = 112 if compact else 148
    background += f'<text x="{w/2}" y="{name_y}" text-anchor="middle" font-size="{name_size}" font-weight="800" letter-spacing="-3" fill="url(#name)" stroke="#a7a4d4" stroke-opacity=".3" stroke-width=".7">sujan dharma</text>'
    x, y, tw, th = (20, 150, 400, 405) if compact else (66, 184, 768, 282)
    font = 14 if compact else 17
    lines = [
        ("$ whoami", "#42e9ee"),
        ("Sujan Dharma · B.Tech student", "#f1effa"),
        ("Amrita Vishwa Vidyapeetham", "#f1effa"),
        ("", "#f1effa"),
        ("$ cat interests.txt", "#42e9ee"),
        ("Cybersecurity · AI · Large language models", "#b9b3d3"),
        ("", "#f1effa"),
        ("$ cat role.txt", "#42e9ee"),
        ("AI Wing Trainee · Intel IoT Club", "#c0a2ff"),
        ("", "#f1effa"),
        ("$ ls projects/", "#42e9ee"),
        ("sentinel-evidence/  lifequest/", "#f1effa"),
    ]
    if compact:
        lines[5:6] = [("Cybersecurity · AI", "#b9b3d3"), ("Large language models", "#b9b3d3")]
        inner = "".join(label(22, 61+i*23, value, font, color, mono=True) for i,(value,color) in enumerate(lines))
        cursor_y = 61 + len(lines)*23
    else:
        lines[5] = ("Cybersecurity · AI · LLMs", "#b9b3d3")
        # Two command groups keep the desktop terminal wide and readable.
        inner = "".join(label(26, 67+i*27, value, font, color, mono=True) for i,(value,color) in enumerate(lines[:6]))
        inner += "".join(label(420, 67+i*27, value, font, color, mono=True) for i,(value,color) in enumerate(lines[7:]))
        cursor_y = 244
    inner += label(22 if compact else 420, cursor_y, "$", font, "#42e9ee", mono=True)
    inner += f'<rect x="{42 if compact else 444}" y="{cursor_y-13}" width="8" height="16" fill="#42e9ee" class="cursor"/>'
    inner += '<style>@keyframes blink{50%{opacity:0}}@media(prefers-reduced-motion:no-preference){.cursor{animation:blink 1.2s step-end 5}}</style>'
    background += f'<path d="M{x} {y}H{x+tw}" stroke="url(#edge)" stroke-width="3"/>'
    background += shell(x,y,tw,th,"sujan@github ~ terminal",inner,bar=36,body="url(#glass)")
    background += f'<path d="M{x+20} {y+th}H{x+tw-20}" stroke="url(#edge)" stroke-width="2"/>'
    footer_y = 582 if compact else 496
    cards = [("Security", "Traceable evidence"), ("AI", "Local intelligence"), ("Web", "Rewarding experiences")]
    for i,(title,subtitle) in enumerate(cards):
        cw = 122 if compact else 244
        cx = (20 if compact else 66) + i*(cw+12)
        background += f'<rect x="{cx}" y="{footer_y}" width="{cw}" height="84" rx="11" fill="url(#glass)" stroke="#29243f"/>'
        background += label(cx+14,footer_y+30,title,17,"#f1effa",600)
        if compact:
            words = subtitle.split(" ")
            background += "".join(label(cx+14,footer_y+51+j*15,word,11,"#a8a4bf") for j,word in enumerate(words))
        else:
            background += label(cx+14,footer_y+56,subtitle,14,"#a8a4bf")
    clip = f'<defs><clipPath id="hero-clip"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs>'
    return w,h,clip + '<g clip-path="url(#hero-clip)">' + background + '</g>'


for compact in (False, True):
    w,h,art = hero(compact)
    save("whoami-desktop-mobile.svg" if compact else "whoami-desktop.svg",
         "Sujan Dharma — cybersecurity, AI and a terminal introduction", w,h,art)


def folder(accent):
    return f'''<g transform="translate(22 56)" stroke-linejoin="round">
      <path d="M1 8q0-4 4-4h13l5 5h20q4 0 4 4v20H1Z" fill="{accent}" opacity=".7"/>
      <path d="M1 15h46l-2 20q0 3-4 3H6q-4 0-4-3z" fill="{accent}"/>
      <path d="M4 17h39" stroke="#fff" opacity=".45"/>
    </g>'''


for name,title,caption,sub,stack,accent in [
    ("evidence.svg","Sentinel Evidence","Console","Trace findings to Windows events.","Python · FastAPI · SQLite","#42e9ee"),
    ("quest.svg","LifeQuest","Quest log","Turn a completed habit into XP.","React · TypeScript · Node.js","#b997ff"),
]:
    inner=folder(accent)+label(82,78,title,23,weight=700)
    inner+=label(22,119,sub,16,"#e0dced")+label(22,144,stack,14,"#a8a4bf",mono=True)
    save(name,title,330,160,shell(0,0,330,160,caption,inner,body="url(#glass)"))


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
        inner+=label(20 if compact else 30,y,key,15 if compact else 17,"#42e9ee",600,mono=True)
        if compact:
            lines={"Security":["Windows events · Normalization","Evidence tracing"],"Web":["React · HTML · CSS · Tailwind CSS","Node.js · FastAPI"]}.get(key,[value])
            inner+="".join(label(20,y+21+19*j,line,16,"#f1effa") for j,line in enumerate(lines))
        else:
            inner+=label(178,y,value,20,"#f1effa")
    save("toolkit-mobile.svg" if compact else "toolkit.svg","System Information — Sujan’s toolkit",w,h,shell(0,0,w,h,"System Information",inner,body="url(#glass)"))


dock_apps=[
    ("projects","Projects","#64bef1","#317bcc",'<path d="M14 23h9l4 4h12v12H14z" fill="#fff"/><path d="M14 29h25" stroke="#5098cf"/>'),
    ("portfolio","Portfolio","#b0a0df","#7560a8",'<rect x="14" y="23" width="26" height="17" rx="3" fill="none" stroke="#fff" stroke-width="2.2"/><path d="M22 23v-3h10v3m-17 7q12 6 24 0" fill="none" stroke="#fff" stroke-width="2"/>'),
    ("linkedin","LinkedIn","#4997cf","#0a66a5",'<text x="27" y="39" fill="white" text-anchor="middle" font-family="Arial,sans-serif" font-size="28" font-weight="700">in</text>'),
    ("mail","Email","#78b9ff","#2f6bce",'<rect x="13" y="22" width="28" height="18" rx="3" fill="#f4fbff"/><path d="m14 24 13 10 13-10" stroke="#5794dd" stroke-width="2" fill="none"/>'),
]
for key,title,top,bottom,icon in dock_apps:
    bg=f'<defs><linearGradient id="a" x2=".16" y2="1"><stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient></defs>'
    panel=f'<rect x=".5" y=".5" width="61" height="73" rx="11" fill="#0c0d17" stroke="#34304d"/><g transform="translate(4 -2)"><rect x="8" y="11" width="38" height="38" rx="10" fill="url(#a)"/>{icon}</g>'
    save("dock-"+key+".svg",title,62,74,bg+panel+label(31,63,title,11.5,"#c8c2dd",650,"middle"))
