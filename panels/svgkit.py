"""Small SVG writer. Text becomes outlines because GitHub blocks web fonts inside images."""
import base64
import functools
import html
import io
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = {
    "deco": "Limelight.ttf", "type": "SpecialElite.ttf", "body": "Inter-Regular.ttf",
    "bold": "Inter-SemiBold.ttf", "neon": "TiltNeon.ttf",
}
INK, PAPER, MUTED, VIOLET, PINK, AMBER = "#08040f", "#f4edff", "#b9aad6", "#c084fc", "#ff5c9a", "#ffb765"


@functools.cache
def font(name):
    face = TTFont(ROOT / "scenes" / "fonts" / FONTS[name])
    return face, face.getBestCmap(), face.getGlyphSet(), face["hmtx"], face["head"].unitsPerEm


@functools.cache
def outline(name, char):
    _, cmap, glyphs, _, _ = font(name)
    pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
    glyphs[cmap[ord(char)]].draw(pen)
    return pen.getCommands()


def measure(text, name, size, tracking=0.0):
    _, cmap, _, widths, units = font(name)
    return sum(widths[cmap[ord(c)]][0] for c in text) * size / units + tracking * len(text)


def wrap(text, name, size, limit):
    lines = [""]
    for word in text.split():
        candidate = f"{lines[-1]} {word}".strip()
        if measure(candidate, name, size) <= limit:
            lines[-1] = candidate
        else:
            lines.append(word)
    return lines


class Panel:
    def __init__(self, width, height, label, radius=14):
        self.width, self.height, self.label, self.radius = width, height, label, radius
        self.glyphs, self.defs, self.styles, self.body = {}, [], [], []

    def add(self, markup):
        self.body.append(markup)
        return self

    def style(self, css):
        self.styles.append(css)

    def text(self, x, y, text, size, name="body", fill=PAPER, anchor="start", tracking=0.0, extra=""):
        _, cmap, _, widths, units = font(name)
        total = measure(text, name, size, tracking)
        x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
        scale, marks, pen = size / units, [], 0.0
        for char in text:
            if char != " ":
                key = self.glyphs.setdefault((name, char), f"g{len(self.glyphs)}")
                marks.append(f'<use href="#{key}" x="{pen / scale:.0f}"/>')
            pen += widths[cmap[ord(char)]][0] * scale + tracking
        self.add(f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({scale:.5f} {-scale:.5f})" {extra}>{"".join(marks)}</g>')
        return total

    def paragraph(self, x, y, text, size, limit, name="body", fill=MUTED, leading=1.5):
        for line in wrap(text, name, size, limit):
            self.text(x, y, line, size, name, fill)
            y += size * leading
        return y

    def image(self, source, x, y, width, height, focus=(0.5, 0.5), zoom=1.0, extra="", quality=80):
        """Crop a render to the box and embed it at twice the display size."""
        from PIL import Image
        picture = Image.open(ROOT / "art" / f"{source}.webp").convert("RGB")
        ratio = width / height
        crop_w = min(picture.width, picture.height * ratio) / zoom
        crop_h = crop_w / ratio
        left = (picture.width - crop_w) * focus[0]
        top = (picture.height - crop_h) * focus[1]
        scale = min(1, 2 * width / crop_w)
        picture = picture.crop((round(left), round(top), round(left + crop_w), round(top + crop_h)))
        picture = picture.resize((round(crop_w * scale), round(crop_h * scale)), Image.LANCZOS)
        buffer = io.BytesIO()
        picture.save(buffer, "WEBP", quality=quality, method=6)
        data = base64.b64encode(buffer.getvalue()).decode()
        return self.add(f'<image href="data:image/webp;base64,{data}" x="{x}" y="{y}" width="{width}" height="{height}" preserveAspectRatio="none" {extra}/>')

    def gradient(self, key, stops, x1=0, y1=0, x2=1, y2=0):
        marks = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
        self.defs.append(f'<linearGradient id="{key}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{marks}</linearGradient>')

    def rain(self, amount=70, x=0, y=0, width=None, height=None, seed=5, opacity=0.34):
        """Two looping sheets of rain; each sheet repeats every `height` pixels."""
        import random
        width, height = width or self.width, height or self.height
        rng = random.Random(seed)
        self.style("@keyframes fall{to{transform:translate(-%dpx,%dpx)}}" % (height * 0.12, height))
        for sheet, (speed, long, thick) in enumerate([(0.62, 26, 1.0), (0.95, 15, 0.7)]):
            path = []
            for _ in range(amount):
                px, py = rng.uniform(0, width * 1.15), rng.uniform(0, height)
                for copy in (-height, 0):
                    shift = -copy * 0.12
                    path.append(f"M{x + px + shift:.0f} {y + py + copy:.0f}l{-long * 0.12:.1f} {long}")
            self.style(f".rain{sheet}{{animation:fall {speed}s linear infinite}}")
            self.add(f'<path class="rain{sheet}" d="{"".join(path)}" stroke="#d9c8ff" stroke-width="{thick}" stroke-linecap="round" opacity="{opacity / (sheet + 1):.2f}" fill="none"/>')

    def chip(self, x, y, text, size=12):
        width = measure(text, "body", size) + 20
        self.add(f'<rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="{size * 2}" rx="{size}" fill="#c084fc" fill-opacity=".12" stroke="#c084fc" stroke-opacity=".38"/>')
        self.text(x + 10, y + size * 1.36, text, size, "body", "#e6d8ff")
        return x + width + 7

    def chips(self, x, y, items, limit, size=12):
        cursor = x
        for item in items:
            if cursor + measure(item, "body", size) + 20 > x + limit:
                cursor, y = x, y + size * 2 + 7
            cursor = self.chip(cursor, y, item, size)
        return y + size * 2

    def save(self, path):
        glyphs = "".join(f'<path id="{key}" d="{outline(*glyph)}"/>' for glyph, key in self.glyphs.items())
        styles = "".join(self.styles) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        w, h, r = self.width, self.height, self.radius
        target = ROOT / "assets" / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(self.label)}">'
            f'<style>{styles}</style><defs>{glyphs}{"".join(self.defs)}<clipPath id="frame"><rect width="{w}" height="{h}" rx="{r}"/></clipPath></defs>'
            f'<g clip-path="url(#frame)"><rect width="{w}" height="{h}" fill="{INK}"/>{"".join(self.body)}</g>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="none" stroke="#c084fc" stroke-opacity=".28"/></svg>\n'
        )
