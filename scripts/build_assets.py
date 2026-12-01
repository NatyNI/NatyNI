"""Build the dark profile sections as SVGs in assets/.

Every section is 1000px wide with the same dark background, so stacked
together in the README they read as one dark page on any GitHub theme.
Run locally: python3 scripts/build_assets.py <devicon-icons-dir>
"""
import base64
import pathlib
import sys
from html import escape

ICONS_DIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

BG = "#0d1117"
PANEL = "#161b22"
LINE = "#30363d"
INK = "#e6edf3"
MUTED = "#8b949e"
ACC = "#2dd4bf"
SANS = "'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
W = 1000

GRAD = """<linearGradient id="g" x1="0" x2="1" y1="0" y2="0">
<stop offset="0" stop-color="#0b3d91"/><stop offset=".5" stop-color="#0e7490"/><stop offset="1" stop-color="#14b8a6"/></linearGradient>"""


def svg(h, body, label, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{escape(label)}">\n'
        f"<defs>{GRAD}{defs}</defs>\n"
        f'<rect width="{W}" height="{h}" fill="{BG}"/>\n{body}\n</svg>\n'
    )


def title(text, y=42):
    return (
        f'<text x="40" y="{y}" font-family="{SANS}" font-size="24" font-weight="600" fill="{INK}">{escape(text)}</text>'
        f'<rect x="40" y="{y+14}" width="{W-80}" height="1" fill="{LINE}"/>'
    )


def write(name, content):
    (OUT / name).write_text(content)


# ---------- header ----------
write("header.svg", svg(230, f"""
<style>
.f{{animation:in 1.2s ease-out both}}.f2{{animation-delay:.35s}}
.w{{animation:drift 9s ease-in-out infinite alternate}}
@keyframes in{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes drift{{from{{transform:translateX(0)}}to{{transform:translateX(-40px)}}}}
@media (prefers-reduced-motion:reduce){{.f,.w{{animation:none}}}}
</style>
<path d="M0 0H1000V160C860 205 760 130 620 152S380 215 230 182 60 140 0 162Z" fill="url(#g)"/>
<g class="w"><path d="M0 0H1040V128C900 172 780 104 620 128S380 186 220 160 60 118 0 134Z" fill="#fff" opacity=".07"/></g>
<text class="f" x="500" y="92" text-anchor="middle" font-family="{SANS}" font-size="54" font-weight="700" fill="#fff">Natanael Nicolae</text>
<text class="f f2" x="500" y="132" text-anchor="middle" font-family="{SANS}" font-size="19" fill="#e0f2fe">Software Engineer · AI-Driven Workflows &amp; System Integrations</text>
""", "Natanael Nicolae — Software Engineer · AI-Driven Workflows & System Integrations"))

# ---------- typing line ----------
lines = [
    "Building custom Python MCP servers",
    "Connecting AI agents to real APIs & databases",
    "Event-driven microservices · Redis Streams · Kafka",
    "E2E testing with Playwright + Pytest",
]
fs, cw, period = 21, 21 * 0.6, 4
total = period * len(lines)
defs, body = "", []
for i, ln in enumerate(lines):
    tw = len(ln) * cw
    x0 = 500 - tw / 2
    t_type = 0.45 * period / total
    t_hold = 0.97 * period / total
    end = period / total
    defs += (
        f'<clipPath id="c{i}"><rect x="{x0:.1f}" y="10" height="50" width="0">'
        f'<animate attributeName="width" values="0;{tw:.1f};{tw:.1f};{tw:.1f}" keyTimes="0;{t_type:.4f};{end:.4f};1" '
        f'dur="{total}s" begin="{i*period}s" repeatCount="indefinite"/></rect></clipPath>'
    )
    body.append(
        f'<g opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.001;{t_hold:.4f};{end:.4f};1" '
        f'dur="{total}s" begin="{i*period}s" repeatCount="indefinite"/>'
        f'<text clip-path="url(#c{i})" x="{x0:.1f}" y="42" font-family="{MONO}" font-size="{fs}" font-weight="600" fill="{ACC}" textLength="{tw:.1f}">{escape(ln)}</text>'
        f'<rect y="22" width="2.5" height="26" fill="{ACC}">'
        f'<animate attributeName="x" values="{x0:.1f};{x0+tw+4:.1f};{x0+tw+4:.1f};{x0+tw+4:.1f}" keyTimes="0;{t_type:.4f};{end:.4f};1" dur="{total}s" begin="{i*period}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></rect></g>'
    )
write("typing.svg", svg(70, "\n".join(body), " / ".join(lines), defs))

# ---------- contact strip ----------
def pill(x, w, color, text, bold=True):
    return (
        f'<rect x="{x}" y="14" width="{w}" height="40" rx="6" fill="{color}"/>'
        f'<text x="{x + w/2}" y="40" text-anchor="middle" font-family="{SANS}" font-size="15" '
        f'font-weight="{700 if bold else 500}" fill="#fff" letter-spacing=".5">{escape(text)}</text>'
    )

items = [(150, "#0A66C2", "in  LinkedIn"), (260, "#0e7490", "✉  natinicolae@yahoo.com"), (190, "#14b8a6", "🌍  Open to remote")]
gap = 14
x = (W - sum(w for w, _, _ in items) - gap * (len(items) - 1)) / 2
parts = []
for w, c, t in items:
    parts.append(pill(x, w, c, t))
    x += w + gap
write("contact.svg", svg(70, "".join(parts), "LinkedIn · natinicolae@yahoo.com · Open to remote"))

# ---------- about (code editor) ----------
K, N, S, F, V, P = "#ff7b72", "#d2a8ff", "#a5d6ff", "#d2a8ff", "#79c0ff", INK
code = [
    [("class ", K), ("Natanael", N), (":", P)],
    [("    role       = ", P), ('"Software Developer @ theMarketer"', S)],
    [("    focus      = [", P), ('"AI-powered automation"', S), (", ", P), ('"MCP servers"', S), (", ", P), ('"API & system integrations"', S), (", ", P), ('"event-driven backends"', S), ("]", P)],
    [("    pipelines  = [", P), ('"Redis Streams"', S), (", ", P), ('"Kafka"', S), (", ", P), ('"RabbitMQ"', S), (", ", P), ('"queue workers"', S), ("]", P)],
    [("    quality    = [", P), ('"Playwright"', S), (", ", P), ('"Pytest"', S), (", ", P), ('"CI/CD quality gates"', S), ("]", P)],
    [("    education  = ", P), ('"MSc Advanced Automation & Industrial Informatics"', S)],
    [("    open_to    = ", P), ('"remote"', S)],
    [],
    [("    def ", K), ("motto", F), ("(", P), ("self", V), ("):", P)],
    [("        return ", K), ('"Bridging AI agents and real systems, one integration at a time."', S)],
]
lh, top = 24, 120
h = top + len(code) * lh + 40
rows = []
for i, segs in enumerate(code):
    y = top + i * lh
    rows.append(f'<text x="64" y="{y}" font-family="{MONO}" font-size="13.4" xml:space="preserve">' + "".join(
        f'<tspan fill="{c}">{escape(s)}</tspan>' for s, c in segs) + "</text>")
    rows.append(f'<text x="50" y="{y}" text-anchor="end" font-family="{MONO}" font-size="12" fill="#484f58">{i+1}</text>')
write("about.svg", svg(h, title("👨‍💻  About me") + f"""
<rect x="20" y="74" width="{W-40}" height="{h-90}" rx="10" fill="{PANEL}" stroke="{LINE}"/>
<circle cx="42" cy="92" r="5" fill="#ff5f56"/><circle cx="60" cy="92" r="5" fill="#ffbd2e"/><circle cx="78" cy="92" r="5" fill="#27c93f"/>
<text x="{W/2}" y="96" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}">natanael.py</text>
""" + "\n".join(rows), "About me"))

# ---------- tech stack ----------
def icon(name):
    p = ICONS_DIR / name / f"{name}-original.svg"
    return "data:image/svg+xml;base64," + base64.b64encode(p.read_bytes()).decode()

row1 = "python fastapi flask typescript javascript react vuejs tailwindcss php".split()
row2 = "postgresql mysql mongodb redis apachekafka rabbitmq docker nginx googlecloud githubactions linux".split()
tile, tg = 64, 12
LIGHT_TILES = {"flask", "mysql", "apachekafka"}
parts = [title("🧰  Tech stack")]
for r, names in enumerate([row1, row2]):
    x0 = (W - (len(names) * tile + (len(names) - 1) * tg)) / 2
    y = 86 + r * (tile + tg)
    for j, n in enumerate(names):
        x = x0 + j * (tile + tg)
        fill = "#dfe6ee" if n in LIGHT_TILES else "#1f2430"
        parts.append(f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="14" fill="{fill}"/>'
                     f'<image href="{icon(n)}" x="{x+14}" y="{y+14}" width="36" height="36"/>')
tools = [("MCP", "#14b8a6"), ("Claude", "#D97757"), ("Cursor", "#2b2b2b"), ("Playwright", "#2EAD33"), ("Pytest", "#0A9EDC"), ("scikit-learn", "#F7931E"), ("Prompt engineering", "#6e40c9")]
widths = [len(t) * 8.6 + 28 for t, _ in tools]
x = (W - sum(widths) - 10 * (len(tools) - 1)) / 2
y = 86 + 2 * (tile + tg) + 6
for (t, c), w in zip(tools, widths):
    parts.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="30" rx="15" fill="{c}"/>'
                 f'<text x="{x + w/2:.1f}" y="{y+20}" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="600" fill="#fff">{t}</text>')
    x += w + 10
write("stack.svg", svg(y + 52, "".join(parts), "Tech stack"))

# ---------- projects ----------
write("projects-title.svg", svg(72, title("⭐  Featured projects"), "Featured projects"))
projects = [
    ("ecogrid", "⚡", "EcoGrid AI", "ML forecasts consumption and solar output for hybrid PV systems, then an optimizer", "picks solar, battery or grid and estimates cost and CO₂ savings.", ["FastAPI", "scikit-learn", "React", "TypeScript"]),
    ("findmyseat", "🪑", "Find My Seat", "Guests scan a QR code and find their wedding table on an interactive floor plan.", "Live in production on Google Cloud.", ["Flask", "React", "Tailwind", "Nginx", "GCP"]),
    ("microservices", "🧩", "Microservices Explainer", "Interactive diagrams of authentication flows across a microservices architecture.", "Hosted on GitHub Pages.", ["HTML", "JavaScript", "GitHub Pages"]),
    ("loadbalancer", "⚖️", "Go Load Balancer", "Custom load balancer that spins up servers on VMs and routes traffic,", "with rolling and blue-green deployment strategies.", ["Go", "Nginx", "Bash"]),
]
for slug, emo, name, d1, d2, tags in projects:
    tg_parts, tx = [], 96
    for t in tags:
        w = len(t) * 7.6 + 22
        tg_parts.append(f'<rect x="{tx:.1f}" y="104" width="{w:.1f}" height="24" rx="12" fill="#0f2f2f" stroke="#1f5f5a"/>'
                        f'<text x="{tx + w/2:.1f}" y="120" text-anchor="middle" font-family="{SANS}" font-size="12.5" fill="#5eead4">{escape(t)}</text>')
        tx += w + 8
    write(f"project-{slug}.svg", svg(148, f"""
<rect x="20" y="8" width="{W-40}" height="132" rx="10" fill="{PANEL}" stroke="{LINE}"/>
<rect x="20" y="8" width="5" height="132" rx="2" fill="url(#g)"/>
<text x="48" y="58" font-family="{SANS}" font-size="30">{emo}</text>
<text x="96" y="44" font-family="{SANS}" font-size="20" font-weight="700" fill="#4493f8">{escape(name)}</text>
<text x="{W-44}" y="44" text-anchor="end" font-family="{SANS}" font-size="13" fill="{MUTED}">View repo →</text>
<text x="96" y="70" font-family="{SANS}" font-size="14.5" fill="{INK}">{escape(d1)}</text>
<text x="96" y="91" font-family="{SANS}" font-size="14.5" fill="{INK}">{escape(d2)}</text>
""" + "".join(tg_parts), f"{name}: {d1} {d2}"))

# ---------- languages ----------
langs = [("Python", "#3572A5", 40), ("TypeScript", "#3178c6", 22), ("JavaScript", "#f1e05a", 16), ("SQL", "#e38c00", 10), ("Go", "#00ADD8", 6), ("PHP", "#4F5D95", 6)]
bw, bx = W - 80, 40
bar, x = [], bx
for _, c, p in langs:
    w = bw * p / 100
    bar.append(f'<rect x="{x:.1f}" y="84" width="{w:.1f}" height="14" fill="{c}"/>')
    x += w
leg = []
for i, (n, c, p) in enumerate(langs):
    cx = 40 + (i % 3) * 310
    cy = 134 + (i // 3) * 32
    leg.append(f'<circle cx="{cx+7}" cy="{cy-5}" r="7" fill="{c}"/>'
               f'<text x="{cx+24}" y="{cy}" font-family="{SANS}" font-size="16" fill="{INK}">{n}</text>'
               f'<text x="{cx+270}" y="{cy}" text-anchor="end" font-family="{SANS}" font-size="15" fill="{MUTED}">{p}%</text>')
write("langs.svg", svg(196, title("💻  Languages I work with") +
      f'<clipPath id="lc"><rect x="{bx}" y="84" width="{bw}" height="14" rx="7"/></clipPath><g clip-path="url(#lc)">{"".join(bar)}</g>' + "".join(leg),
      "Languages I work with: " + ", ".join(f"{n} {p}%" for n, _, p in langs)))

# ---------- contributions title + footer ----------
write("contrib-title.svg", svg(72, title("🐍  Contributions"), "Contributions"))
write("footer.svg", svg(120, """
<path d="M0 120V55C140 15 260 80 400 60S640 10 780 40 940 80 1000 60V120Z" fill="url(#g)" opacity=".35"/>
<path d="M0 120V72C150 40 270 98 420 80S650 36 790 60 940 94 1000 76V120Z" fill="url(#g)"/>
""", "footer"))

print("built:", sorted(p.name for p in OUT.glob("*.svg")))
