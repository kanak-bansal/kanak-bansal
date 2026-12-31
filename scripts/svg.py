"""Shared colours and SVG helpers for the profile artwork."""
from html import escape

BG, PANEL, LINE = "#0d1117", "#161b22", "#30363d"
TEXT, MUTED, ACCENT, AMBER = "#e6edf3", "#9198a1", "#3fb950", "#d29922"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"


def text(x, y, value, size=14, fill=TEXT, weight=400, mono=False, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{MONO if mono else SANS}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{escape(str(value))}</text>')


def svg(w, h, body, title, css=""):
    """Wrap body in a bordered dark panel. All motion stops for reduced-motion users."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f"<title>{escape(title)}</title><style>{css}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}.move{display:none}}</style>"
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{LINE}"/>'
            f"{body}</svg>\n")
