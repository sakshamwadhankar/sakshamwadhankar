# Edit the reference BEZEHEL.gif in place-style: frosted-blur the baked-in
# "BEZEHEL" wordmark band, then stamp "SAKSHAM" in the same style/position.
# Streams all 451 frames (low memory), preserves per-frame durations.
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = r"C:\Users\Asus\Documents\GitHub\profile-readme\reference\BEZEHEL.gif"
OUT = r"C:\Users\Asus\Documents\GitHub\profile-readme\assets\headline.gif"

BAND_TOP = 412          # feather start
BAND_SOLID = 432        # full blur from here down
BLUR = 15

def font(size):
    for p in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\consolab.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()

F = font(196)

# measure SAKSHAM at 196px, then compute per-letter positions to span x 18..1062
def letter_positions():
    widths = []
    for ch in "SAKSHAM":
        b = F.getbbox(ch)
        widths.append(b[2] - b[0])
    span = 1062 - 18
    gap = (span - sum(widths)) / (len("SAKSHAM") - 1)
    xs, x = [], 18
    for w in widths:
        xs.append(x)
        x += w + gap
    return xs

XS = letter_positions()
TEXT_Y = 424

# soft text layer (static across frames — build once)
text_layer = Image.new("RGBA", (1079, 648), (0, 0, 0, 0))
td = ImageDraw.Draw(text_layer)
for i, ch in enumerate("SAKSHAM"):
    td.text((XS[i], TEXT_Y), ch, font=F, fill=(233, 229, 222, 116))
text_layer = text_layer.filter(ImageFilter.GaussianBlur(1.6))

# feather mask for the frosted band
mask = Image.new("L", (1079, 648), 0)
md = ImageDraw.Draw(mask)
md.rectangle([0, BAND_SOLID, 1079, 648], fill=255)
for i in range(BAND_SOLID - BAND_TOP):
    a = int(255 * i / (BAND_SOLID - BAND_TOP))
    md.line([(0, BAND_TOP + i), (1079, BAND_TOP + i)], fill=a)
mask = mask.filter(ImageFilter.GaussianBlur(3))

src = Image.open(SRC)
n = src.n_frames
print("source frames:", n)

count = 0
frames = []
durations = []
for f in range(n):
    src.seek(f)
    durations.append(src.info.get("duration", 130))
    frame = src.convert("RGBA")

    # frosted band: blur bottom region, paste back with feathered mask
    band = frame.crop((0, BAND_TOP, 1079, 648)).filter(ImageFilter.GaussianBlur(BLUR))
    frame.alpha_composite(band, (0, BAND_TOP))
    frame.paste(band, (0, BAND_TOP), mask.crop((0, BAND_TOP, 1079, 648)))

    # wordmark
    frame.alpha_composite(text_layer)

    rgb = frame.convert("RGB").quantize(colors=128, dither=Image.Dither.NONE)
    frames.append(rgb)
    count += 1
    if count % 60 == 0:
        print("  processed", count)

frames[0].save(OUT, save_all=True, append_images=frames[1:],
               duration=durations, loop=0, optimize=True)
print("saved:", OUT, "| frames:", count, "| bytes:", os.path.getsize(OUT))
