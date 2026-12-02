"""One designed PDF page per celebration — site jewel tones, not HTML export.

Output: print/wedding-invitation-by-function.pdf

Pages:
  1 Cover · 2 Invitation · 3–8 each event · 9 RSVP · 10 Closing

Run: python3 tools/make-functions-pdf.py
"""

from __future__ import annotations

import os

import img2pdf
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(TOOLS, "fonts")
PRINT_DIR = os.path.join(ROOT, "print")

# A4 portrait @ 300 DPI
DPI = 300
W, H = 2480, 3508

BANDS = {
    "night": ((13, 23, 51), (18, 31, 64), (29, 51, 96)),
    "saffron": ((224, 154, 58), (201, 118, 29), (88, 41, 10)),
    "jade": ((31, 122, 102), (20, 87, 75), (247, 236, 215)),
    "plum": ((133, 48, 90), (94, 31, 60), (247, 236, 215)),
    "rose": ((201, 85, 127), (169, 58, 98), (247, 236, 215)),
    "ochre": ((212, 171, 44), (176, 136, 21), (74, 55, 5)),
}

CREAM = (247, 236, 215)
CREAM_DIM = (247, 236, 215, 200)
GOLD = (227, 194, 120)
GOLD_DEEP = (185, 143, 46)


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def _devanagari(size: int) -> ImageFont.FreeTypeFont:
    for name in ("NotoSansDevanagari-Regular.ttf",):
        path = os.path.join(FONTS, name)
        if os.path.isfile(path):
            return ImageFont.truetype(path, size)
    return _font("Cinzel-SemiBold.ttf", size)


def _gradient(band: str) -> Image.Image:
    top, mid, _ink = BANDS[band]
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        for x in range(W):
            r = int(top[0] + (mid[0] - top[0]) * t)
            g = int(top[1] + (mid[1] - top[1]) * t)
            b = int(top[2] + (mid[2] - top[2]) * t)
            # vignette
            cx, cy = W / 2, H * 0.42
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            v = min(1.0, d / (W * 0.72))
            r = int(r * (1 - v * 0.22))
            g = int(g * (1 - v * 0.22))
            b = int(b * (1 - v * 0.22))
            px[x, y] = (r, g, b)
    return img


def _damask(base: Image.Image, strength: int = 28) -> Image.Image:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    tile = 118
    stroke = (255, 255, 255, strength)
    for ty in range(-tile, H + tile, tile):
        for tx in range(-tile, W + tile, tile):
            cx, cy = tx + tile // 2, ty + tile // 2
            draw.ellipse([cx - 12, cy - 28, cx + 12, cy - 4], outline=stroke, width=2)
            draw.line([(cx, cy - 4), (cx, cy + 22)], fill=stroke, width=2)
    return Image.alpha_composite(base.convert("RGBA"), layer).convert("RGB")


def _text_palette(band: str) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
    if band in ("saffron", "ochre"):
        return ((88, 41, 10), (74, 55, 5), (255, 250, 240))
    return (GOLD, CREAM, (247, 236, 215))


def _line_h(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    b = draw.textbbox((0, 0), text, font=font, anchor="mt")
    return b[3] - b[1]


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur: list[str] = []
    for w in words:
        trial = " ".join(cur + [w])
        box = draw.textbbox((0, 0), trial, font=font, anchor="lt")
        if box[2] - box[0] <= max_w or not cur:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def _rule(draw: ImageDraw.ImageDraw, y: int, cx: int, half: int, color: tuple[int, int, int]) -> None:
    draw.line([(cx - half, y), (cx - 36, y)], fill=color, width=4)
    draw.line([(cx + 36, y), (cx + half, y)], fill=color, width=4)
    draw.polygon(
        [(cx, y - 12), (cx + 14, y + 2), (cx, y + 16), (cx - 14, y + 2)],
        outline=color,
        fill=color,
    )


def _arch_mask(w: int, h: int) -> Image.Image:
    mask = Image.new("L", (w, h), 0)
    m = ImageDraw.Draw(mask)
    m.rectangle([0, int(h * 0.44), w, h], fill=255)
    m.pieslice([0, 0, w, int(h * 0.92)], 180, 0, fill=255)
    return mask


def _paste_arch(canvas: Image.Image, img_path: str, cx: int, top: int, width: int) -> int:
    height = int(width * 1.28)
    src = Image.open(os.path.join(ROOT, img_path)).convert("RGB")
    cw, ch = src.size
    ratio = width / height
    if cw / ch > ratio:
        nw = int(ch * ratio)
        src = src.crop(((cw - nw) // 2, 0, (cw + nw) // 2, ch))
    else:
        nh = int(cw / ratio)
        src = src.crop((0, 0, cw, min(ch, nh)))
    src = src.resize((width, height), Image.LANCZOS)
    mask = _arch_mask(width, height)
    framed = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    framed.paste(src, (0, 0), mask)
    x = cx - width // 2
    layer = canvas.convert("RGBA")
    layer.paste(framed, (x, top), framed)
    canvas.paste(layer.convert("RGB"))
    draw = ImageDraw.Draw(canvas)
    box = (x - 16, top - 16, x + width + 16, top + height + 16)
    for inset, col, bw in ((0, GOLD, 5), (10, GOLD_DEEP, 2)):
        draw.rounded_rectangle(
            [box[0] + inset, box[1] + inset, box[2] - inset, box[3] - inset],
            radius=28,
            outline=col,
            width=bw,
        )
    return top + height


def _draw_ogee(draw: ImageDraw.ImageDraw, cx: int, bottom: int, accent: tuple[int, int, int]) -> None:
    w = int(W * 0.42)
    h = int(H * 0.12)
    top = bottom - h
    draw.arc([cx - w, top, cx + w, bottom + h], 200, 340, fill=accent, width=6)


def page_cover() -> Image.Image:
    page = _damask(_gradient("night"), 22)
    draw = ImageDraw.Draw(page)
    accent, cream, _ = _text_palette("night")
    cx = W // 2

    skyline_path = os.path.join(ROOT, "skyline.png")
    if os.path.isfile(skyline_path):
        sky = Image.open(skyline_path).convert("RGBA")
        sw = W
        sh = int(sky.size[1] * (sw / sky.size[0]))
        sky = sky.resize((sw, sh), Image.LANCZOS)
        page.paste(sky, (0, H - sh - 40), sky)

    draw.text((cx, int(H * 0.12)), "WEDDING INVITATION", font=_font("Cinzel-SemiBold.ttf", 52), fill=accent, anchor="mt")
    draw.text((cx, int(H * 0.17)), "॥ शुभ विवाह ॥", font=_devanagari(56), fill=cream, anchor="mt")

    draw.text((cx, int(H * 0.38)), "SHIVALI", font=_font("Cinzel-SemiBold.ttf", 118), fill=cream, anchor="mt")
    draw.text((cx, int(H * 0.46)), "— weds —", font=_font("Cinzel-SemiBold.ttf", 44), fill=accent, anchor="mt")
    draw.text((cx, int(H * 0.52)), "AASTIK", font=_font("Cinzel-SemiBold.ttf", 118), fill=cream, anchor="mt")

    _rule(draw, int(H * 0.62), cx, 420, accent)
    draw.text(
        (cx, int(H * 0.645)),
        "Saturday, 23rd January 2027",
        font=_font("Cinzel-SemiBold.ttf", 48),
        fill=cream,
        anchor="mt",
    )
    draw.text(
        (cx, int(H * 0.70)),
        "Samba · Jammu & Kashmir",
        font=_font("CormorantGaramond-Regular.ttf", 44),
        fill=accent,
        anchor="mt",
    )
    return page


def page_invitation() -> Image.Image:
    page = _damask(_gradient("saffron"), 32)
    cx = W // 2
    accent, cream, body = _text_palette("saffron")
    draw = ImageDraw.Draw(page)
    bottom = _paste_arch(page, "art-couple.jpg", cx, int(H * 0.08), int(W * 0.52))
    draw = ImageDraw.Draw(page)

    y = bottom + 48
    draw.text((cx, y), "INVITATION", font=_font("Cinzel-SemiBold.ttf", 48), fill=accent, anchor="mt")
    y += 72
    lead = "There are moments in life too joyful to celebrate alone."
    draw.text((cx, y), lead, font=_font("CormorantGaramond-Regular.ttf", 46), fill=body, anchor="mt")
    y += 64

    margin = int(W * 0.14)
    para = (
        "With hearts full of happiness and gratitude, our family requests the honour "
        "of your presence and your affectionate blessings on the auspicious occasion "
        "of the marriage of"
    )
    for line in _wrap(draw, para, _font("CormorantGaramond-Regular.ttf", 42), W - margin * 2):
        draw.text((cx, y), line, font=_font("CormorantGaramond-Regular.ttf", 42), fill=body, anchor="mt")
        y += _line_h(draw, line, _font("CormorantGaramond-Regular.ttf", 42)) + 8

    y += 12
    draw.text((cx, y), "Shivali  &  Aastik", font=_font("GreatVibes-Regular.ttf", 96), fill=accent, anchor="mt")
    y += 100
    tail = (
        "as they begin their journey together, surrounded by the love of those "
        "dearest to them."
    )
    for line in _wrap(draw, tail, _font("CormorantGaramond-Regular.ttf", 42), W - margin * 2):
        draw.text((cx, y), line, font=_font("CormorantGaramond-Regular.ttf", 42), fill=body, anchor="mt")
        y += _line_h(draw, line, _font("CormorantGaramond-Regular.ttf", 42)) + 8
    return page


def page_event(
    band: str,
    when: str,
    title: str,
    time: str,
    venue: str,
    art: str | None = None,
) -> Image.Image:
    page = _damask(_gradient(band), 30 if band != "night" else 22)
    cx = W // 2
    accent, cream, body = _text_palette(band)
    draw = ImageDraw.Draw(page)

    y = int(H * 0.08)
    if art:
        y = _paste_arch(page, art, cx, y, int(W * 0.48)) + 56
        draw = ImageDraw.Draw(page)
    else:
        _draw_ogee(draw, cx, int(H * 0.34), accent)
        y = int(H * 0.38)

    draw.text((cx, y), "CELEBRATIONS", font=_font("Cinzel-SemiBold.ttf", 40), fill=accent, anchor="mt")
    y += 64
    draw.text((cx, y), when.upper(), font=_font("Cinzel-SemiBold.ttf", 38), fill=accent, anchor="mt")
    y += 72
    draw.text((cx, y), title.upper(), font=_font("Cinzel-SemiBold.ttf", 82), fill=cream, anchor="mt")
    y += _line_h(draw, title, _font("Cinzel-SemiBold.ttf", 82)) + 24
    _rule(draw, y, cx, 380, accent)
    y += 48
    draw.text((cx, y), time, font=_font("CormorantGaramond-Regular.ttf", 48), fill=body, anchor="mt")
    y += 72
    margin = int(W * 0.16)
    for line in _wrap(draw, venue, _font("CormorantGaramond-Regular.ttf", 44), W - margin * 2):
        draw.text((cx, y), line, font=_font("CormorantGaramond-Regular.ttf", 44), fill=body, anchor="mt")
        y += _line_h(draw, line, _font("CormorantGaramond-Regular.ttf", 44)) + 10
    return page


def page_rsvp() -> Image.Image:
    page = _damask(_gradient("plum"), 28)
    cx = W // 2
    accent, cream, body = _text_palette("plum")
    draw = ImageDraw.Draw(page)
    y = int(H * 0.22)
    draw.text((cx, y), "WE WOULD BE DELIGHTED", font=_font("Cinzel-SemiBold.ttf", 44), fill=accent, anchor="mt")
    draw.text((cx, y + 56), "TO HEAR FROM YOU", font=_font("Cinzel-SemiBold.ttf", 44), fill=accent, anchor="mt")
    y += 160
    draw.text((cx, y), "PLEASE R.S.V.P.", font=_font("Cinzel-SemiBold.ttf", 88), fill=cream, anchor="mt")
    y += 140
    _rule(draw, y, cx, 400, accent)
    y += 56
    draw.text(
        (cx, y),
        "Kindly respond via WhatsApp or phone.",
        font=_font("CormorantGaramond-Regular.ttf", 48),
        fill=body,
        anchor="mt",
    )
    y += 80
    draw.text(
        (cx, y),
        "Your blessings and company mean the world to us.",
        font=_font("CormorantGaramond-Regular.ttf", 44),
        fill=body,
        anchor="mt",
    )
    return page


def page_closing() -> Image.Image:
    page = _damask(_gradient("night"), 20)
    cx = W // 2
    accent, cream, _ = _text_palette("night")
    draw = ImageDraw.Draw(page)

    # simple diya silhouette
    dy = int(H * 0.36)
    draw.ellipse([cx - 120, dy + 60, cx + 120, dy + 120], fill=(180, 120, 40), outline=GOLD, width=4)
    draw.polygon([(cx, dy - 40), (cx + 28, dy + 30), (cx - 28, dy + 30)], fill=GOLD)

    draw.text((cx, int(H * 0.58)), "WITH COMPLIMENTS FROM", font=_font("Cinzel-SemiBold.ttf", 46), fill=accent, anchor="mt")
    draw.text((cx, int(H * 0.64)), "Near & Dear Ones", font=_font("GreatVibes-Regular.ttf", 110), fill=cream, anchor="mt")
    _rule(draw, int(H * 0.76), cx, 360, accent)
    draw.text(
        (cx, int(H * 0.80)),
        "Shivali  &  Aastik",
        font=_font("GreatVibes-Regular.ttf", 72),
        fill=accent,
        anchor="mt",
    )
    return page


def main() -> None:
    os.makedirs(PRINT_DIR, exist_ok=True)
    tmp_dir = os.path.join(PRINT_DIR, "_pages")
    os.makedirs(tmp_dir, exist_ok=True)

    builders = [
        ("01-cover.jpg", page_cover),
        ("02-invitation.jpg", page_invitation),
        (
            "03-ramayan-path.jpg",
            lambda: page_event(
                "jade",
                "Sunday, 17th January 2027",
                "Ramayan Path",
                "9:00 am onwards",
                "At our residence — Gurah Jattan, Ghagwal, Samba, J&K",
            ),
        ),
        (
            "04-satsang.jpg",
            lambda: page_event(
                "plum",
                "Monday, 18th January 2027",
                "Satsang",
                "11:00 am – 3:00 pm",
                "At our residence — Gurah Jattan, Ghagwal, Samba, J&K",
                "art-satsang.jpg",
            ),
        ),
        (
            "05-lunch.jpg",
            lambda: page_event(
                "ochre",
                "Wednesday, 20th January 2027",
                "Lunch",
                "2:00 pm onwards",
                "At our residence — Gurah Jattan, Ghagwal, Samba, J&K",
            ),
        ),
        (
            "06-mehndi-sangeet.jpg",
            lambda: page_event(
                "rose",
                "Thursday, 21st January 2027",
                "Mehndi & Sangeet",
                "12:00 pm – 4:00 pm",
                "Shivam RK Resort — Ghagwal, Samba, J&K",
                "art-mehndi.jpg",
            ),
        ),
        (
            "07-saanth.jpg",
            lambda: page_event(
                "jade",
                "Saturday, 23rd January 2027",
                "Saanth",
                "5:00 pm",
                "At our residence — Gurah Jattan, Ghagwal, Samba, J&K",
            ),
        ),
        (
            "08-baraat.jpg",
            lambda: page_event(
                "night",
                "Saturday, 23rd January 2027",
                "Baraat",
                "8:00 pm onwards",
                "Ramada Plaza by Wyndham — Vijaypur, Samba, Jammu & Kashmir",
                "art-baraat.jpg",
            ),
        ),
        ("09-rsvp.jpg", page_rsvp),
        ("10-closing.jpg", page_closing),
    ]

    paths: list[str] = []
    for name, fn in builders:
        path = os.path.join(tmp_dir, name)
        img = fn()
        img.save(path, "JPEG", quality=94, dpi=(DPI, DPI), optimize=True)
        paths.append(path)
        print("page", name, img.size, os.path.getsize(path) // 1024, "KB")

    out = os.path.join(PRINT_DIR, "wedding-invitation-by-function.pdf")
    layout = img2pdf.get_layout_fun(pagesize=(W / DPI * 72, H / DPI * 72))
    with open(out, "wb") as f:
        f.write(img2pdf.convert(paths, layout_fun=layout))

    print("PDF", out, os.path.getsize(out) // 1024, "KB", len(paths), "pages")
    print("JPEGs", tmp_dir)


if __name__ == "__main__":
    main()