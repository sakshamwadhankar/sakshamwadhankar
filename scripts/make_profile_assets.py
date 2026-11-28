#!/usr/bin/env python3
"""Generate every image asset for the sakshamwadhankar profile README.

Outputs (all local, zero hotlinks):
  assets/headline.gif  - demon-glyph "rain" banner, 960x220, 14 frames, 12 fps
  assets/typing.gif    - transparent GIF: blinking cursor typing "saksham"
  assets/pixel.gif     - tiny orange demon-face pixel sprite, blinking
  assets/divider.gif   - animated 1px divider line
  icons/gmail.png, icons/linkedin.png, icons/portfolio.png,
  icons/github.png, icons/huggingface.png  - 35 px brand icons

Brand SVGs for icons are fetched from simple-icons (official glyph paths)
and rasterized locally via svglib + rlPyCairo (pycairo backend).
"""

import io
import os
import random
import urllib.request

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
ICONS = os.path.join(ROOT, "icons")
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(ICONS, exist_ok=True)

ORANGE_TOP = (255, 106, 20)    # #ff6a14
ORANGE_BOT = (255, 61, 16)     # #ff3d10
BLACK = (0, 0, 0)

FONT_PATH = r"C:\Windows\Fonts\consola.ttf"
FONT_BOLD = r"C:\Windows\Fonts\consolab.ttf"


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


# ---------------------------------------------------------------- headline --
GLYPHS = list("ΛΔΞΨΩΣΠΦΘ01†‡§#%&$@<>*+=/")


def make_headline(path, W=960, H=220, frames=14):
    font = load_font(FONT_PATH, 15)
    rng = random.Random(4242)

    # faint dark glyph-wall texture (static background)
    wall = Image.new("RGB", (W, H), BLACK)
    wd = ImageDraw.Draw(wall)
    for _ in range(420):
        x = rng.randrange(0, W, 12)
        y = rng.randrange(0, H, 18)
        wd.text((x, y), rng.choice(GLYPHS), font=font, fill=(26, 13, 6))

    n_cols = 40
    cols = []
    for i in range(n_cols):
        cols.append({
            "x": i * (W // n_cols) + rng.randint(-4, 4),
            "y": rng.uniform(-H, H),
            "speed": rng.uniform(26, 46),
            "trail": rng.randint(6, 11),
        })

    frames_img = []
    for _ in range(frames):
        img = wall.copy()
        d = ImageDraw.Draw(img)
        for c in cols:
            c["y"] += c["speed"]
            if c["y"] - c["trail"] * 18 > H:
                c["y"] = rng.uniform(-80, -10)
                c["speed"] = rng.uniform(26, 46)
            head = int(c["y"])
            for t in range(c["trail"]):
                y = head - t * 18
                if y < -18 or y >= H:
                    continue
                g = GLYPHS[(int(c["x"]) + t + int(c["y"])) % len(GLYPHS)]
                # per-row gradient: #ff6a14 (top) -> #ff3d10 (bottom)
                col = lerp(ORANGE_TOP, ORANGE_BOT, min(1.0, max(0.0, y / H)))
                if t == 0:                       # bright head
                    d.text((c["x"], y), g, font=font, fill=col)
                else:                            # fading trail
                    f = 1.0 - t / (c["trail"] + 1)
                    dim = tuple(int(v * f * 0.55) for v in col)
                    d.text((c["x"], y), g, font=font, fill=dim)
        frames_img.append(img)

    frames_img[0].save(
        path, save_all=True, append_images=frames_img[1:],
        duration=int(1000 / 12), loop=0, optimize=False)
    print("wrote", path)


# ------------------------------------------------------- transparent helper --
def rgba_to_pal_transparent(img, ncolors=255):
    """Convert RGBA image to P-mode GIF frame with index 0 = transparent."""
    alpha = img.getchannel("A")
    mask = alpha.point(lambda a: 255 if a <= 12 else 0)
    q = img.convert("RGB").quantize(colors=ncolors, method=Image.Quantize.FASTOCTREE)
    shifted = q.point(lambda i: min(i + 1, 255))
    out = shifted.copy()
    out.paste(0, mask)  # transparent pixels -> index 0
    pal = [(0, 0, 0)]
    pal += [tuple(q.getpalette()[i * 3:i * 3 + 3]) for i in range(ncolors)]
    out.putpalette([v for c in pal for v in c])
    return out


# ----------------------------------------------------------------- typing --
def make_typing(path, W=340, H=90):
    font = load_font(FONT_PATH, 42)
    word = "saksham"
    frames_rgba = []

    def frame(text, cursor_on):
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.text((14, 20), text, font=font, fill=ORANGE_TOP + (255,))
        if cursor_on:
            w = d.textlength(text, font=font)
            d.rectangle([14 + w + 4, 18, 14 + w + 26, 66], fill=ORANGE_BOT + (255,))
        return img

    for i in range(1, len(word) + 1):
        frames_rgba.append(frame(word[:i], True))
    frames_rgba.append(frame(word, False))   # blink off
    frames_rgba.append(frame(word, True))
    frames_rgba.append(frame(word, False))   # blink off again

    pal_frames = [rgba_to_pal_transparent(f) for f in frames_rgba]
    durations = [170] * len(word) + [220, 220, 220]
    pal_frames[0].save(
        path, save_all=True, append_images=pal_frames[1:],
        duration=durations, loop=0, transparency=0, disposal=2)
    print("wrote", path)


# ------------------------------------------------------------------ pixel --
DEMON_OPEN = [
    "................",
    ".X............X.",
    ".XX..........XX.",
    "..X..........X..",
    "..XXXXXXXXXXXX..",
    ".XXXXXXXXXXXXXX.",
    ".XXXXXXXXXXXXXX.",
    ".XXXXXXXXXXXXXX.",
    ".XXXXXXXXXXXXXX.",
    ".XXXXXXXXXXXXXX.",
    ".XXXXXXXXXXXXXX.",
    "..XXXXXXXXXXXX..",
    "..XXXXXXXXXXXX..",
    "..XXXXXXXXXXXX..",
    "...XXXXXXXXXX...",
    "....XXXXXXXX....",
    "................",
]


def make_pixel(path, scale=6):
    def render(eyes_open):
        img = Image.new("RGBA", (16 * scale, 16 * scale), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for y, row in enumerate(DEMON_OPEN):
            for x, ch in enumerate(row):
                if ch != "X":
                    continue
                col = lerp(ORANGE_TOP, ORANGE_BOT, y / 15)
                # eyes / mouth cut-outs stay transparent-dark
                if (7 <= y <= 8 and (3 <= x <= 4 or 11 <= x <= 12)) or \
                   (y == 10 and x in (5, 9)) or y == 12:
                    if y == 12 and x in (2, 4, 7, 9, 12):
                        col = lerp(ORANGE_TOP, ORANGE_BOT, 0.8) + (255,)  # fangs
                    elif not eyes_open and 7 <= y <= 8:
                        col = col[:3] + (255,)  # blinked shut: solid face
                    else:
                        col = (20, 8, 2, 255)
                d.rectangle([x * scale, y * scale, (x + 1) * scale - 1,
                             (y + 1) * scale - 1], fill=col)
        return img

    frames = [render(True), render(True), render(False), render(True)]
    pal = [rgba_to_pal_transparent(f) for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:],
                duration=[650, 650, 160, 650], loop=0, transparency=0, disposal=2)
    print("wrote", path)


# ---------------------------------------------------------------- divider --
def make_divider(path, W=480, H=4, frames=20):
    frames_img = []
    for f in range(frames):
        img = Image.new("RGB", (W, H), BLACK)
        d = ImageDraw.Draw(img)
        d.line([(0, H // 2), (W, H // 2)], fill=(48, 18, 6), width=1)
        seg = W // 4
        x0 = int(f * W / frames)
        for x in range(seg):
            xx = (x0 + x) % W
            t = x / seg
            col = lerp(ORANGE_TOP, ORANGE_BOT, t)
            fade = 1.0 - abs(t - 0.5) * 1.2
            col = tuple(int(v * max(0.25, fade)) for v in col)
            d.line([(xx, 0), (xx, H)], fill=col)
        frames_img.append(img)
    frames_img[0].save(path, save_all=True, append_images=frames_img[1:],
                       duration=90, loop=0)
    print("wrote", path)


# ------------------------------------------------------------------ icons --
UA = {"User-Agent": "Mozilla/5.0 (profile-assets script)"}


def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=30).read()


def svg_to_png(svg_bytes, size, bg=0xFFFFFF):
    """Rasterize a simple-icons style SVG to an RGB PIL image at `size` px.

    renderPM has no true alpha channel, so we render on a solid bg and let
    the caller rebuild alpha from luminance (simple-icons are monochrome).
    """
    from svglib.svglib import svg2rlg
    from reportlab.graphics import renderPM
    tmp = os.path.join(ASSETS, "_tmp_icon.svg")
    with open(tmp, "wb") as f:
        f.write(svg_bytes)
    d = svg2rlg(tmp)
    factor = size / max(d.width, d.height)
    d.width *= factor
    d.height *= factor
    d.scale(factor, factor)
    buf = io.BytesIO()
    renderPM.drawToFile(d, buf, fmt="PNG", bg=bg)
    os.remove(tmp)
    return Image.open(buf).convert("RGBA")


def recolor_by_luminance(img, color, invert=False):
    """Rebuild a monochrome glyph as solid `color` with proper alpha.

    Works for any brand color: alpha comes from the glyph's distance to the
    background channel-wise (dark-on-white or bright-on-black), with a x2
    gain so solid interiors reach full opacity and edges stay anti-aliased.
    """
    from PIL import ImageChops
    r, g, b = img.split()[:3]
    if invert:  # bright glyph on black bg
        core = ImageChops.lighter(r, ImageChops.lighter(g, b))
        alpha = core.point(lambda v: min(255, v * 2))
    else:       # colored/dark glyph on white bg
        core = ImageChops.darker(r, ImageChops.darker(g, b))
        alpha = core.point(lambda v: min(255, (255 - v) * 2))
    out = Image.new("RGBA", img.size, color + (0,))
    out.putalpha(alpha)
    return out


def save_icon(img, name):
    img = img.resize((35, 35), Image.LANCZOS)
    img.save(os.path.join(ICONS, name))
    print("wrote icons/" + name)


def brand_icon(slug, color, name):
    svg = fetch(f"https://cdn.simpleicons.org/{slug}/{color}")
    rgba = svg_to_png(svg, 140)
    save_icon(recolor_by_luminance(rgba, tuple(int(color[i:i+2], 16) for i in (0, 2, 4))), name)


def github_icon():
    """White github mark on a dark rounded tile - visible on light & dark."""
    svg = fetch("https://cdn.simpleicons.org/github/FFFFFF")
    rgba = svg_to_png(svg, 140, bg=0x000000)
    glyph = recolor_by_luminance(rgba, (255, 255, 255), invert=True)
    glyph = glyph.resize((24, 24), Image.LANCZOS)
    tile = Image.new("RGBA", (35, 35), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle([0, 0, 34, 34], radius=8, fill=(23, 21, 21, 255))
    tile.alpha_composite(glyph, (6, 6))
    save_icon(tile, "github.png")


def linkedin_icon():
    """Official LinkedIn glyph from Wikimedia (transparent RGBA)."""
    raw = fetch("https://commons.wikimedia.org/wiki/Special:FilePath/"
                "LinkedIn_icon.svg?width=140")
    save_icon(Image.open(io.BytesIO(raw)).convert("RGBA"), "linkedin.png")


def portfolio_icon():
    """Small orange 'S' tile for the portfolio link."""
    tile = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    for y in range(140):  # vertical gradient ff6a14 -> ff3d10
        col = lerp(ORANGE_TOP, ORANGE_BOT, y / 139) + (255,)
        d.line([(0, y), (139, y)], fill=col)
    d.rounded_rectangle([0, 0, 139, 139], radius=30)
    mask = Image.new("L", (140, 140), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 139, 139], radius=30, fill=255)
    tile.putalpha(mask)
    font = load_font(r"C:\Windows\Fonts\arialbd.ttf", 92)
    d2 = ImageDraw.Draw(tile)
    bbox = d2.textbbox((0, 0), "S", font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d2.text(((140 - tw) / 2 - bbox[0], (140 - th) / 2 - bbox[1]), "S",
            font=font, fill=(10, 5, 0, 255))
    save_icon(tile, "portfolio.png")


def main():
    make_headline(os.path.join(ASSETS, "headline.gif"))
    make_typing(os.path.join(ASSETS, "typing.gif"))
    make_pixel(os.path.join(ASSETS, "pixel.gif"))
    make_divider(os.path.join(ASSETS, "divider.gif"))
    brand_icon("gmail", "EA4335", "gmail.png")
    linkedin_icon()
    brand_icon("huggingface", "FFD21E", "huggingface.png")
    github_icon()
    portfolio_icon()
    print("all assets done")


if __name__ == "__main__":
    main()
