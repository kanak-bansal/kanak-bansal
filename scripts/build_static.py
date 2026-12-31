"""Draw the banner, project cards, tech stack and link buttons.

Run by hand after editing the content below: python3 scripts/build_static.py
"""
from pathlib import Path

from svg import ACCENT, AMBER, BG, LINE, MUTED, PANEL, TEXT, svg, text

OUT = Path(__file__).resolve().parent.parent / "assets"

STACK = [
    ("Languages", ["Python", "TypeScript", "JavaScript", "Java", "C++", "SQL"]),
    ("Frontend and mobile", ["React", "React Native", "Tailwind CSS", "Vite", "Electron"]),
    ("Backend and APIs", ["Node.js", "Express", "Flask", "FastAPI", "Socket.IO"]),
    ("Data", ["PostgreSQL", "Supabase", "SQLite", "Oracle PL/SQL"]),
    ("AI and ML", ["ONNX Runtime", "ML Kit", "OpenCV", "Gemini API", "Ollama"]),
    ("Cloud and DevOps", ["Docker", "Google Cloud", "GitHub Actions", "Linux", "Git"]),
]


def pulse(path, dur, begin=0, colour=ACCENT, r=3.5):
    return (f'<circle class="move" r="{r}" fill="{colour}"><animateMotion dur="{dur}s" begin="-{begin}s" '
            f'repeatCount="indefinite" path="{path}"/></circle>')


def diagram(ox, oy):
    """A small request path: client, API, then model, queue and database."""
    nodes = {"client": (0, 78), "api": (118, 78), "model": (246, 14), "events": (246, 78), "db": (246, 142)}
    w, h = 76, 34
    edges = [("client", "api"), ("api", "model"), ("api", "events"), ("api", "db")]
    out = ""
    for i, (a, b) in enumerate(edges):
        x1, y1 = ox + nodes[a][0] + w, oy + nodes[a][1] + h / 2
        x2, y2 = ox + nodes[b][0], oy + nodes[b][1] + h / 2
        m = (x1 + x2) / 2
        d = f"M{x1} {y1}C{m} {y1} {m} {y2} {x2} {y2}"
        out += f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.5"/>' + pulse(d, 1.8, i * 0.45, AMBER if b == "model" else ACCENT)
    for name, (x, y) in nodes.items():
        hot = name == "api"
        out += (f'<rect x="{ox + x}" y="{oy + y}" width="{w}" height="{h}" rx="6" fill="{PANEL}" stroke="{ACCENT if hot else LINE}"/>'
                + text(ox + x + w / 2, oy + y + 22, name, 13, TEXT if hot else MUTED, mono=True, anchor="middle"))
    return out


def banner(narrow=False):
    w, h = (420, 380) if narrow else (832, 260)
    x = 28 if narrow else 44
    dots = "".join(f'<circle cx="{i}" cy="{j}" r="1"/>' for i in range(20, w, 24) for j in range(20, h, 24))
    body = f'<g fill="{PANEL}">{dots}</g>'
    top = 74 if narrow else 112
    size = 46 if narrow else 54
    body += text(x, top, "Kanak Bansal", size, weight=700, extra='letter-spacing="-1.2"')
    body += text(x, top + 36, "Aspiring software engineer", 20, TEXT)
    body += text(x, top + 64, "B.Tech CSE, VIT Chennai", 16, MUTED)
    body += f'<rect class="cur" x="{x}" y="{top + 82}" width="12" height="3" fill="{ACCENT}"/>'
    body += diagram(48, 182) if narrow else diagram(464, 34)
    return svg(w, h, body, "Kanak Bansal, aspiring software engineer, B.Tech CSE at VIT Chennai",
               ".cur{animation:b 1.1s steps(2) infinite}@keyframes b{50%{opacity:0}}")


def art_codeblue():
    route = "M36 74H112V34H214V74H300V44H362"
    streets = "".join(f'<path d="M{x} 14V94"/>' for x in (112, 214, 300)) + "".join(f'<path d="M16 {y}H396"/>' for y in (34, 74))
    return (f'<g stroke="{PANEL}" stroke-width="5">{streets}</g>'
            f'<path d="{route}" fill="none" stroke="{LINE}" stroke-width="2"/>'
            f'<path class="route" d="{route}" fill="none" stroke="{ACCENT}" stroke-width="2" pathLength="100" stroke-dasharray="100"/>'
            f'<circle cx="36" cy="74" r="5" fill="{AMBER}"/>'
            f'<circle class="ring" cx="372" cy="44" r="12" fill="none" stroke="{ACCENT}"/>'
            f'<rect x="360" y="32" width="24" height="24" rx="5" fill="{BG}" stroke="{ACCENT}"/>'
            f'<path d="M372 38V50M366 44H378" stroke="{TEXT}" stroke-width="2.5"/>' + pulse(route, 5, 0, TEXT, 4.5),
            ".route{animation:r 5s linear infinite}@keyframes r{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
            ".ring{transform-origin:372px 44px;animation:p 2.5s ease-out infinite}@keyframes p{from{transform:scale(1);opacity:.8}to{transform:scale(1.9);opacity:0}}")


def art_pqc():
    # Packet length follows the client key share: 32, 1184 and 1216 bytes.
    out = ""
    for i, (name, size, width, colour) in enumerate(
            [("X25519", "32 B", 4, AMBER), ("ML-KEM-768", "1184 B", 74, ACCENT), ("Hybrid", "1216 B", 76, ACCENT)]):
        y = 28 + i * 28
        out += text(20, y + 4, name, 12, MUTED, mono=True) + text(392, y + 4, size, 12, MUTED, mono=True, anchor="end")
        out += f'<path d="M112 {y}H326" stroke="{LINE}" stroke-width="1.5"/>'
        out += f'<rect class="pk" style="--d:{212 - width}px;animation-delay:{i * .25}s" x="113" y="{y - 5}" width="{width}" height="10" rx="2" fill="{colour}"/>'
    return out, ".pk{animation:k 3.2s ease-in-out infinite alternate}@keyframes k{to{transform:translateX(var(--d))}}"


def art_onsite():
    pts = [(188, 44), (224, 44), (206, 58), (192, 72), (220, 72)]
    mesh = "M188 44L224 44L206 58ZM188 44L192 72L206 58M224 44L220 72L206 58M192 72H220"
    c = "".join(f'<circle cx="{x}" cy="{y}" r="3" fill="{ACCENT}"/>' for x, y in pts)
    return (f'<ellipse cx="206" cy="56" rx="32" ry="40" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
            f'<path d="{mesh}" fill="none" stroke="{LINE}"/>{c}'
            f'<path d="M156 24V12H168M256 24V12H244M156 88V100H168M256 88V100H244" fill="none" stroke="{TEXT}" stroke-width="1.5"/>'
            f'<path class="scan" d="M160 16H252" stroke="{ACCENT}" stroke-width="2"/>'
            + text(20, 60, "blink, turn", 12, MUTED, mono=True) + text(392, 60, "offline", 12, MUTED, mono=True, anchor="end"),
            ".scan{animation:s 2.8s ease-in-out infinite alternate}@keyframes s{to{transform:translateY(80px)}}")


def art_aria():
    out = ""
    for i, name in enumerate(("screenshot", "model", "action")):
        x = 20 + i * 134
        out += (f'<rect x="{x}" y="28" width="104" height="36" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
                f'<rect class="st" style="animation-delay:{i}s" x="{x}" y="28" width="104" height="36" rx="6" fill="none" stroke="{ACCENT}" stroke-width="1.5"/>'
                + text(x + 52, 51, name, 13, TEXT, mono=True, anchor="middle"))
        if i < 2:
            out += f'<path d="M{x + 108} 46H{x + 128}M{x + 123} 41L{x + 128} 46L{x + 123} 51" fill="none" stroke="{MUTED}" stroke-width="1.5"/>'
    back = "M340 68V90H72V70"
    return (out + f'<path d="{back}M67 75L72 70L77 75" fill="none" stroke="{MUTED}" stroke-width="1.5"/>',
            ".st{opacity:0;animation:t 3s infinite}@keyframes t{0%,30%{opacity:1}36%,100%{opacity:0}}")


PROJECTS = [
    ("codeblue", art_codeblue, "CodeBlue", "CtrlAltDuo/CodeBlue",
     ["Ambulance dispatch and hospital coordination.", "Assigns the nearest free unit and streams its", "location to callers, drivers and admins."],
     "TypeScript · React · Express · PostgreSQL"),
    ("pqc", art_pqc, "Post-Quantum Cryptography", "cloud-project2026/quantum_cryptography",
     ["Benchmarks X25519, ML-KEM-768 and a hybrid", "key exchange. Records latency and byte cost,", "then charts them across runs."],
     "Python · Flask · SQLite · Docker"),
    ("onsite", art_onsite, "OnSite", "CtrlAltDuo/OnSite",
     ["Field attendance that works without a network.", "Face matching and two-layer liveness checks", "run on the phone and sync later."],
     "React Native · TypeScript · ONNX Runtime"),
    ("aria", art_aria, "Aria", "CtrlAltDuo/Aria",
     ["Desktop agent that reads the screen, asks a", "vision model for the next step and performs it.", "Logs every action and has a kill switch."],
     "Python · FastAPI · Electron · Gemini · Ollama"),
]


def project(art, name, repo, lines, tech):
    drawing, css = art()
    body = drawing + f'<path d="M1 112H411" stroke="{LINE}"/>' + text(20, 143, name, 19, weight=600)
    body += "".join(text(20, 169 + i * 21, line, 14.5, MUTED) for i, line in enumerate(lines))
    return svg(412, 252, body + text(20, 236, tech, 12, TEXT, mono=True), f"{name}: {' '.join(lines)} {tech}. {repo}", css)


def stack(narrow=False):
    w = 420 if narrow else 832
    left, y, n, body = (24 if narrow else 220), 24, 0, ""
    for group, items in STACK:
        if narrow:
            body += text(24, y + 14, group, 14, MUTED)
            y += 26
        else:
            body += text(28, y + 20, group, 14.5, MUTED)
        x = left
        for item in items:
            cw = round(len(item) * 7.9 + 24)
            if x + cw > w - 20:
                x, y = left, y + 38
            body += (f'<g class="chip" style="animation-delay:{n * .16:.2f}s"><rect x="{x}" y="{y}" width="{cw}" height="30" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
                     + text(x + cw / 2, y + 20, item, 13, TEXT, mono=True, anchor="middle") + "</g>")
            x, n = x + cw + 8, n + 1
        y += 46
    css = f".chip rect{{animation:c {n * .16:.2f}s infinite;animation-delay:inherit}}@keyframes c{{0%,6%{{stroke:{ACCENT}}}14%,100%{{stroke:{LINE}}}}}"
    return svg(w, y + 8, body, "Tech stack. " + " ".join(f"{g}: {', '.join(i)}." for g, i in STACK), css)


def button(label, value):
    w = round(len(label) * 8 + len(value) * 7.9 + 52)
    body = text(16, 25, label, 14, weight=600) + text(w - 16, 25, value, 13, MUTED, mono=True, anchor="end")
    return svg(w, 40, body, f"{label}: {value}")


def main():
    files = {"banner.svg": banner(), "banner-narrow.svg": banner(True), "stack.svg": stack(), "stack-narrow.svg": stack(True),
             "link-linkedin.svg": button("LinkedIn", "kanakbansal2008"), "link-github.svg": button("GitHub", "kanak-bansal")}
    files |= {f"project-{slug}.svg": project(*rest) for slug, *rest in PROJECTS}
    OUT.mkdir(exist_ok=True)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
