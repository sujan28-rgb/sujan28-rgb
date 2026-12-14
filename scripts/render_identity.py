from math import sin, cos, pi
from pathlib import Path
from xml.etree import ElementTree


root = Path(__file__).resolve().parents[1]
asset_dir = root / 'assets' / 'identity'
asset_dir.mkdir(exist_ok=True, parents=True)


def save(name, content):
    ElementTree.fromstring(content)
    (asset_dir / name).write_text(content.strip() + '\n', encoding='utf-8', newline='\n')


def mix(start, end, t):
    rgb = [round(int(start[i:i+2], 16) * (1-t) + int(end[i:i+2], 16) * t) for i in (0, 2, 4)]
    return '#' + ''.join(f'{n:02x}' for n in rgb)


# Each ring is a cross section of a bent tube. Paint the back rings first so
# the intersecting arcs read as a single folded loop.
def sculpture():
    rings = []
    for index in range(116):
        t = 2 * pi * index / 116
        x = 86 * sin(t) + 19 * sin(2*t + .3)
        y = 70 * cos(t) - 20 * sin(2*t - .2)
        z = .60 * sin(t + .3) + .55 * sin(2*t - .9)
        angle = 28 + 88 * sin(t - .9)
        rx = 49 + 13 * cos(t + .7)
        ry = 24 + 7 * sin(2*t - .2)
        color = mix('90d8ed', 'c8abff', (sin(t + .45) + 1) / 2)
        if cos(t-2.5) > 0:
            color = mix(color[1:], 'f3c38f', .9 * cos(t-2.5) ** 2)
        fill = mix('18252f', color[1:], .14 + .12*(.5+.5*sin(t)))
        rings.append((z, f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{rx:.2f}" ry="{ry:.2f}" transform="rotate({angle:.1f} {x:.2f} {y:.2f})" fill="{fill}" stroke="{color}" stroke-width="1.3"/>'))
    return '\n'.join('      '+ring for _,ring in sorted(rings))


def cover(compact):
    width, height = (480, 226) if compact else (1000, 300)
    label = 'mobile' if compact else 'desktop'
    if compact:
        left, handle_y, name_y, role_y = 24, 44, 118, 164
        name_size, handle_size, role_size = 56, 17, 19
        art_position = 'translate(415 91) scale(.72) rotate(-15)'
        role = '<tspan>Cybersecurity</tspan><tspan x="24" dy="25">AI &amp; large language models</tspan>'
        fade = '.59'
    else:
        left, handle_y, name_y, role_y = 55, 71, 164, 221
        name_size, handle_size, role_size = 91, 21, 28
        art_position = 'translate(787 155) scale(1.42) rotate(-15)'
        role = 'Cybersecurity · AI &amp; LLMs'
        fade = '.51'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title">
  <title id="title">Sujan D A — cybersecurity, AI and large language models</title>
  <defs>
    <linearGradient id="background" x2="1" y2=".28">
      <stop stop-color="#101b24"/><stop offset=".59" stop-color="#15252e"/><stop offset="1" stop-color="#282538"/>
    </linearGradient>
    <linearGradient id="reveal"><stop stop-color="white" stop-opacity="0"/><stop offset="{fade}" stop-color="white" stop-opacity="0"/><stop offset=".85" stop-color="white"/></linearGradient>
    <pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="#bdcbd3" opacity=".29"/></pattern>
    <mask id="edge"><rect width="100%" height="100%" fill="url(#reveal)"/></mask>
    <clipPath id="outer"><rect width="{width}" height="{height}" rx="13"/></clipPath>
  </defs>
  <g clip-path="url(#outer)">
    <rect width="100%" height="100%" fill="url(#background)"/>
    <rect width="100%" height="100%" fill="url(#dots)" mask="url(#edge)"/>
    <!-- Procedural ring sculpture, {label} composition -->
    <g transform="{art_position}">
{sculpture()}
    </g>
    <g fill="#b7d6db" font-family="Consolas, 'Liberation Mono', monospace" font-size="{handle_size}">
      <text x="{left}" y="{handle_y}">@sujan28-rgb</text>
    </g>
    <text x="{left-3}" y="{name_y}" fill="#fcf6eb" font-family="Georgia, 'Times New Roman', serif" font-style="italic" font-size="{name_size}" letter-spacing="-3">Sujan D A</text>
    <text x="{left}" y="{role_y}" fill="#e0e6e8" font-family="'Segoe UI', Arial, sans-serif" font-size="{role_size}">{role}</text>
  </g>
</svg>'''


save('sujan-cover.svg', cover(False))
save('sujan-cover-mobile.svg', cover(True))


def project_icon(title, start, end, artwork):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 144 144" width="144" height="144" role="img" aria-labelledby="title">
  <title id="title">{title}</title>
  <defs>
    <linearGradient id="paper" x2=".9" y2="1"><stop stop-color="{start}"/><stop offset="1" stop-color="{end}"/></linearGradient>
    <pattern id="grid" width="12" height="12" patternUnits="userSpaceOnUse"><path d="M12 0H0V12" fill="none" stroke="#fff" opacity=".13"/></pattern>
    <clipPath id="square"><rect width="144" height="144" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#square)">
    <rect width="144" height="144" fill="url(#paper)"/><rect width="144" height="144" fill="url(#grid)"/>
    {artwork}
  </g>
</svg>'''


save('evidence.svg', project_icon('Sentinel Evidence', '#12363c', '#18252f', '''
    <g stroke-linejoin="round" stroke-width="1.8">
      <path d="m20 86 48-25 56 29-49 26z" fill="#1b4750" stroke="#67a8b0"/>
      <path d="m20 75 48-25 56 29-49 26z" fill="#2a5761" stroke="#86c4cb"/>
      <path d="m20 64 48-25 56 29-49 26z" fill="#24444c" stroke="#bce9e8"/>
      <path d="m36 64 15-8 11 6 12-6 17 9 16-8" fill="none" stroke="#8ce4d5"/>
      <g fill="#cef7dc" stroke="#24444c"><circle cx="36" cy="64" r="3.4"/><circle cx="62" cy="62" r="3.4"/><circle cx="91" cy="65" r="3.4"/></g>
      <path d="M93 58V31m-6 6 6-6 6 6" fill="none" stroke="#f8c995"/>
    </g>'''))

save('quest.svg', project_icon('LifeQuest', '#342840', '#26212e', '''
    <g fill="none" stroke="#cda4ce" stroke-width="1.6" opacity=".75">
      <path d="m16 98 32-13 20 8 31-16 26 9" stroke-dasharray="3 4"/><path d="M30 36v10m-5-5h10m82 53v10m-5-5h10"/>
    </g>
    <ellipse cx="75" cy="114" rx="28" ry="5" fill="#191823" opacity=".75"/>
    <g stroke="#ffe0b4" stroke-width="1.4" stroke-linejoin="round">
      <path d="m73 24 23 28 4 20-28 33-27-34 5-22z" fill="#b885bc"/>
      <path d="m73 24-9 37-19 10 5-22z" fill="#f5bbab"/>
      <path d="m73 24 23 28-18 8z" fill="#ffe1b5"/>
      <path d="m64 61 9-37 5 36-6 45z" fill="#f6c0c6"/>
      <path d="m78 60 18-8 4 20-28 33z" fill="#b889c7"/>
      <path d="m64 61-19 10 27 34z" fill="#aa7eb0"/>
    </g>
    <path d="m110 32 2.8 6.7 6.2 2.8-6.2 2.6-2.8 6.7-2.7-6.7-6.2-2.6 6.2-2.8z" fill="#ffe2b7"/>'''))
