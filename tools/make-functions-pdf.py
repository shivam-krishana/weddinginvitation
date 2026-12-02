"""One designed PDF page per celebration — site jewel tones, print polish.

Output: print/wedding-invitation-by-function.pdf

Run: python3 tools/make-functions-pdf.py
"""

from __future__ import annotations

import os
import random

import img2pdf
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(TOOLS, "fonts")
PRINT_DIR = os.path.join(ROOT, "print")

DPI = 300
W, H = 2480, 3508
FRAME = 88

BANDS = {
    "night": ((13, 23, 51), (18, 31, 64), (29, 51, 96)),
    "saffron": ((224, 154, 58), (201, 118, 29), (88, 41, 10)),
    "jade": ((31, 122, 102), (20, 87, 75), (247, 236, 215)),
    "plum": ((133, 48, 90), (94, 31, 60), (247, 236, 215)),
    "rose": ((201, 85, 127), (169, 58, 98), (247, 236, 215)),
    "ochre": ((212, 171, 44), (176, 136, 21), (74, 55, 5)),
}

CREAM = (247, 236, 215)
GOLD = (227, 194, 120)
GOLD_DEEP = (185, 143, 46)
GOLD_BRIGHT = (255, 241, 205)

INNER_TOP = FRAME + 28
INNER_BOT = H - FRAME - 28
INNER_H = INNER_BOT - INNER_TOP


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def _devanagari(size: int) -> ImageFont.FreeTypeFont:
    path = os.path.join(FONTS, "NotoSansDevanagari-Regular.ttf")
    if os.path.isfile(path):
        return ImageFont.truetype(path, size)
    return _font("Cinzel-SemiBold.ttf", size)


def _gradient(band: str) -> Image.Image:
    top, mid, _ = BANDS[band]
    img = Image.new("RGB", (W, H))
    px = img.load()
    cx, cy = W / 2, H * 0.38
    for y in range(0, H, 2):
        t = y / (H - 1)
        for x in range(0, W, 2):
            r = int(top[0] + (mid[0] - top[0]) * t)
            g = int(top[1] + (mid[1] - top[1]) * t)
            b = int(top[2] + (mid[2] - top[2]) * t)
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            lift = max(0.0, 1.0 - d / (W * 0.55)) * 0.14
            edge = min(1.0, d / (W * 0.78)) * 0.2
            r = int(r * (1 + lift - edge))
            g = int(g * (1 + lift - edge))
            b = int(b * (1 + lift - edge))
            px[x, y] = (r, g, b)
            if x + 1 < W:
                px[x + 1, y] = (r, g, b)
            if y + 1 < H:
                px[x, y + 1] = (r, g, b)
                px[x + 1, y + 1] = (r, g, b)
    return img


def _damask(base: Image.Image, strength: int = 26) -> Image.Image:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    tile = 118
    stroke = (255, 255, 255, strength)
    dot = (255, 255, 255, strength + 8)
    for ty in range(-tile, H + tile, tile):
        for tx in range(-tile, W + tile, tile):
            cx, cy = tx + tile // 2, ty + tile // 2
            draw.ellipse([cx - 12, cy - 28, cx + 12, cy - 4], outline=stroke, width=2)
            draw.line([(cx, cy - 4), (cx, cy + 22)], fill=stroke, width=2)
            draw.ellipse([cx - 4, cy + 18, cx + 4, cy + 26], fill=dot)
    return Image.alpha_composite(base.convert("RGBA"), layer).convert("RGB")


def _grain(base: Image.Image) -> Image.Image:
    rnd = random.Random(7)
    noise = Image.new("RGB", (W, H))
    npx = noise.load()
    for y in range(H):
        for x in range(W):
            n = rnd.randint(-10, 10)
            npx[x, y] = (128 + n, 128 + n, 128 + n)
    noise = noise.filter(ImageFilter.GaussianBlur(radius=1))
    return ImageChops.blend(base, noise, 0.045)


def _text_palette(band: str) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
    if band in ("saffron", "ochre"):
        return ((88, 41, 10), (255, 250, 240), (255, 248, 238))
    return (GOLD, CREAM, CREAM)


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
    draw.line([(cx - half, y), (cx - 40, y)], fill=color, width=4)
    draw.line([(cx + 40, y), (cx + half, y)], fill=color, width=4)
    draw.polygon(
        [(cx, y - 14), (cx + 16, y + 2), (cx, y + 18), (cx - 16, y + 2)],
        outline=color,
        fill=color,
    )


def _weds_line(draw: ImageDraw.ImageDraw, y: int, cx: int, color: tuple[int, int, int]) -> None:
    fw = 180
    draw.line([(cx - fw - 50, y), (cx - 50, y)], fill=color, width=2)
    draw.line([(cx + 50, y), (cx + fw + 50, y)], fill=color, width=2)
    draw.text((cx, y), "weds", font=_font("Cinzel-SemiBold.ttf", 36), fill=color, anchor="mm")


def _frame_page(page: Image.Image) -> Image.Image:
    draw = ImageDraw.Draw(page)
    m = FRAME
    draw.rectangle([m, m, W - m, H - m], outline=GOLD, width=5)
    draw.rectangle([m + 14, m + 14, W - m - 14, H - m - 14], outline=GOLD_DEEP, width=2)
    return page


def _paste_garland(page: Image.Image) -> None:
    path = os.path.join(ROOT, "garland.png")
    if not os.path.isfile(path):
        return
    gar = Image.open(path).convert("RGBA")
    gw = W - FRAME * 2
    gh = int(gar.size[1] * (gw / gar.size[0]))
    gar = gar.resize((gw, gh), Image.LANCZOS)
    layer = page.convert("RGBA")
    layer.paste(gar, (FRAME, FRAME - int(gh * 0.12)), gar)
    page.paste(layer.convert("RGB"))


def _stars(page: Image.Image, n: int = 48) -> None:
    rnd = random.Random(19)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for _ in range(n):
        x = rnd.randint(FRAME + 40, W - FRAME - 40)
        y = rnd.randint(FRAME + 30, int(H * 0.55))
        r = rnd.choice((2, 2, 3))
        alpha = rnd.randint(120, 220)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(*GOLD_BRIGHT, alpha))
    merged = Image.alpha_composite(page.convert("RGBA"), layer)
    page.paste(merged.convert("RGB"))


def _arch_mask(w: int, h: int) -> Image.Image:
    mask = Image.new("L", (w, h), 0)
    m = ImageDraw.Draw(mask)
    m.rectangle([0, int(h * 0.44), w, h], fill=255)
    m.pieslice([0, 0, w, int(h * 0.92)], 180, 0, fill=255)
    return mask


def _paste_arch(canvas: Image.Image, img_path: str, cx: int, top: int, width: int) -> int:
    height = int(width * 1.22)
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
    shadow = Image.new("RGBA", (width + 40, height + 40), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sm = _arch_mask(width, height)
    shadow.paste((0, 0, 0, 90), (20, 24), sm)
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=14))

    layer = canvas.convert("RGBA")
    layer.paste(shadow, (x - 10, top - 6), shadow)
    layer.paste(framed, (x, top), framed)
    canvas.paste(layer.convert("RGB"))

    draw = ImageDraw.Draw(canvas)
    box = (x - 18, top - 18, x + width + 18, top + height + 18)
    for inset, col, bw in ((0, GOLD, 6), (12, GOLD_DEEP, 2)):
        draw.rounded_rectangle(
            [box[0] + inset, box[1] + inset, box[2] - inset, box[3] - inset],
            radius=32,
            outline=col,
            width=bw,
        )
    return top + height


def _mandala_ring(page: Image.Image, cx: int, cy: int, color: tuple[int, int, int]) -> None:
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for r in (480, 400, 320, 240, 160):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*color, 55), width=3)
    for i in range(8):
        draw.arc([cx - 400, cy - 400, cx + 400, cy + 400], i * 45, i * 45 + 22, fill=(*color, 40), width=4)
    merged = Image.alpha_composite(page.convert("RGBA"), layer)
    page.paste(merged.convert("RGB"))


def _dark_band(page: Image.Image, band: str, y0: int, y1: int) -> None:
    _, mid, _ = BANDS[band]
    dark = tuple(max(0, int(c * 0.48)) for c in mid)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.rectangle([FRAME + 2, y0, W - FRAME - 2, y1], fill=(*dark, 215))
    draw.line([(FRAME + 2, y0), (W - FRAME - 2, y0)], fill=GOLD, width=4)
    merged = Image.alpha_composite(page.convert("RGBA"), layer)
    page.paste(merged.convert("RGB"))


def _measure_stack(
    draw: ImageDraw.ImageDraw,
    items: list[tuple[str, ImageFont.FreeTypeFont, int]],
) -> int:
    total = 0
    for text, font, gap in items:
        total += _line_h(draw, text, font) + gap
    return total - (items[-1][2] if items else 0)


def _draw_stack(
    draw: ImageDraw.ImageDraw,
    cx: int,
    y: int,
    items: list[tuple[str, ImageFont.FreeTypeFont, tuple[int, int, int], int]],
) -> None:
    for text, font, fill, gap in items:
        draw.text((cx, y), text, font=font, fill=fill, anchor="mt")
        y += _line_h(draw, text, font) + gap


def _canvas(band: str) -> Image.Image:
    page = _grain(_damask(_gradient(band), strength=20))
    return _frame_page(page)


def page_cover() -> Image.Image:
    page = _canvas("night")
    accent, cream, _ = _text_palette("night")
    cx = W // 2
    _stars(page, 40)

    sky_h = 0
    skyline_path = os.path.join(ROOT, "skyline.png")
    if os.path.isfile(skyline_path):
        sky = Image.open(skyline_path).convert("RGBA")
        sw = W - FRAME * 2
        sky_h = int(sky.size[1] * (sw / sky.size[0]))
        sky = sky.resize((sw, sky_h), Image.LANCZOS)
        page.paste(sky, (FRAME, H - sky_h - FRAME - 12), sky)

    draw = ImageDraw.Draw(page)
    content_bot = H - FRAME - sky_h - 36
    f_title = _font("Cinzel-SemiBold.ttf", 52)
    f_hi = _devanagari(58)
    f_name = _font("Cinzel-SemiBold.ttf", 132)
    f_date = _font("Cinzel-SemiBold.ttf", 48)
    f_loc = _font("CormorantGaramond-Regular.ttf", 44)
    items = [
        ("Wedding Invitation", f_title, 0),
        ("॥ शुभ विवाह ॥", f_hi, 28),
        ("Shivali", f_name, 20),
        ("—", _font("Cinzel-SemiBold.ttf", 36), 8),
        ("Aastik", f_name, 36),
        ("Saturday, 23rd January 2027", f_date, 32),
        ("Samba · Jammu & Kashmir", f_loc, 0),
    ]
    block_h = _measure_stack(draw, [(t, f, g) for t, f, g in items]) + 80
    y = INNER_TOP + max(40, (content_bot - INNER_TOP - block_h) // 2)
    draw.text((cx, y), "Wedding Invitation", font=f_title, fill=accent, anchor="mt")
    y += _line_h(draw, "Wedding Invitation", f_title) + 28
    draw.text((cx, y), "॥ शुभ विवाह ॥", font=f_hi, fill=cream, anchor="mt")
    y += _line_h(draw, "॥ शुभ विवाह ॥", f_hi) + 32
    draw.text((cx, y), "Shivali", font=f_name, fill=cream, anchor="mt")
    y += _line_h(draw, "Shivali", f_name) + 12
    _weds_line(draw, y, cx, accent)
    y += 48
    draw.text((cx, y), "Aastik", font=f_name, fill=cream, anchor="mt")
    y += _line_h(draw, "Aastik", f_name) + 32
    _rule(draw, y, cx, 420, accent)
    y += 44
    draw.text((cx, y), "Saturday, 23rd January 2027", font=f_date, fill=cream, anchor="mt")
    y += _line_h(draw, "Saturday, 23rd January 2027", f_date) + 20
    draw.text((cx, y), "Samba · Jammu & Kashmir", font=f_loc, fill=accent, anchor="mt")
    return page


def page_invitation() -> Image.Image:
    page = _canvas("saffron")
    _paste_garland(page)
    cx = W // 2
    accent, _, body = _text_palette("saffron")
    art_h = int(INNER_H * 0.44)
    art_w = int(W * 0.62)
    art_bottom = _paste_arch(page, "art-couple.jpg", cx, INNER_TOP, art_w)
    band_top = art_bottom + 20
    _dark_band(page, "saffron", band_top, INNER_BOT)

    draw = ImageDraw.Draw(page)
    margin = W - 2 * FRAME - 140
    f_body = _font("CormorantGaramond-Regular.ttf", 42)
    f_names = _font("GreatVibes-Regular.ttf", 104)
    lead = "There are moments in life too joyful to celebrate alone."
    para = (
        "With hearts full of happiness and gratitude, our family requests the honour "
        "of your presence and your affectionate blessings on the auspicious occasion "
        "of the marriage of"
    )
    tail = (
        "as they begin their journey together, surrounded by the love of those "
        "dearest to them."
    )
    lines = [lead] + _wrap(draw, para, f_body, margin) + ["Shivali  &  Aastik"] + _wrap(draw, tail, f_body, margin)
    heights = [_line_h(draw, "Invitation", _font("Cinzel-SemiBold.ttf", 52)) + 36]
    heights[0] += _line_h(draw, lead, f_body) + 14
    for line in _wrap(draw, para, f_body, margin):
        heights.append(_line_h(draw, line, f_body) + 8)
    heights.append(_line_h(draw, "Shivali", f_names) + 16)
    for line in _wrap(draw, tail, f_body, margin):
        heights.append(_line_h(draw, line, f_body) + 8)
    block = sum(heights)
    y = band_top + max(36, (INNER_BOT - band_top - block) // 2)

    draw.text((cx, y), "Invitation", font=_font("Cinzel-SemiBold.ttf", 52), fill=accent, anchor="mt")
    y += 56
    draw.text((cx, y), lead, font=f_body, fill=body, anchor="mt")
    y += _line_h(draw, lead, f_body) + 16
    for line in _wrap(draw, para, f_body, margin):
        draw.text((cx, y), line, font=f_body, fill=body, anchor="mt")
        y += _line_h(draw, line, f_body) + 10
    y += 12
    draw.text((cx, y), "Shivali  &  Aastik", font=f_names, fill=accent, anchor="mt")
    y += _line_h(draw, "Shivali", f_names) + 16
    for line in _wrap(draw, tail, f_body, margin):
        draw.text((cx, y), line, font=f_body, fill=body, anchor="mt")
        y += _line_h(draw, line, f_body) + 10
    return page


def _draw_compact_event(
    draw: ImageDraw.ImageDraw,
    cx: int,
    y: int,
    when: str,
    title: str,
    time: str,
    venue: str,
    accent: tuple[int, int, int],
    cream: tuple[int, int, int],
    body: tuple[int, int, int],
    margin: int,
    title_px: int,
) -> int:
    f_when = _font("Cinzel-SemiBold.ttf", 36)
    f_title = _font("Cinzel-SemiBold.ttf", title_px)
    f_time = _font("CormorantGaramond-Regular.ttf", 44)
    f_venue = _font("CormorantGaramond-Regular.ttf", 40)
    draw.text((cx, y), when, font=f_when, fill=accent, anchor="mt")
    y += _line_h(draw, when, f_when) + 12
    draw.text((cx, y), title, font=f_title, fill=cream, anchor="mt")
    y += _line_h(draw, title, f_title) + 14
    _rule(draw, y, cx, 300, accent)
    y += 36
    draw.text((cx, y), time, font=f_time, fill=body, anchor="mt")
    y += _line_h(draw, time, f_time) + 14
    for line in _wrap(draw, venue, f_venue, margin):
        draw.text((cx, y), line, font=f_venue, fill=body, anchor="mt")
        y += _line_h(draw, line, f_venue) + 6
    return y


def page_combined(
    band: str,
    heading: str,
    events: list[tuple[str, str, str, str]],
    art: str | None = None,
    footnote: str | None = None,
) -> Image.Image:
    page = _canvas(band)
    cx = W // 2
    accent, cream, body = _text_palette(band)
    margin = W - 2 * FRAME - 140
    title_px = 76 if len(events) <= 2 else 64

    if art:
        art_w = int(W * 0.64)
        art_bottom = _paste_arch(page, art, cx, INNER_TOP, art_w)
        band_top = art_bottom + 12
        _dark_band(page, band, band_top, INNER_BOT)
        zone_top, zone_bot = band_top, INNER_BOT
    else:
        _dark_band(page, band, INNER_TOP, INNER_BOT)
        zone_top, zone_bot = INNER_TOP, INNER_BOT

    draw = ImageDraw.Draw(page)
    f_head = _font("Cinzel-SemiBold.ttf", 46)
    gap = 40

    def block_height(when: str, title: str, time: str, venue: str) -> int:
        f_when = _font("Cinzel-SemiBold.ttf", 36)
        f_title = _font("Cinzel-SemiBold.ttf", title_px)
        f_time = _font("CormorantGaramond-Regular.ttf", 44)
        f_venue = _font("CormorantGaramond-Regular.ttf", 40)
        h = _line_h(draw, when, f_when) + 12 + _line_h(draw, title, f_title) + 14 + 36
        h += _line_h(draw, time, f_time) + 14
        for line in _wrap(draw, venue, f_venue, margin):
            h += _line_h(draw, line, f_venue) + 6
        return h

    total = _line_h(draw, heading, f_head) + 28
    for i, ev in enumerate(events):
        total += block_height(*ev)
        if i < len(events) - 1:
            total += gap
    if footnote:
        total += 48 + _line_h(draw, footnote, _font("CormorantGaramond-Regular.ttf", 38))

    y = zone_top + max(36, (zone_bot - zone_top - total) // 2)
    draw.text((cx, y), heading, font=f_head, fill=accent, anchor="mt")
    y += _line_h(draw, heading, f_head) + 28
    for i, ev in enumerate(events):
        y = _draw_compact_event(draw, cx, y, *ev, accent, cream, body, margin, title_px)
        if i < len(events) - 1:
            y += gap
    if footnote:
        y += 36
        draw.text(
            (cx, zone_bot - 56),
            footnote,
            font=_font("CormorantGaramond-Regular.ttf", 38),
            fill=accent,
            anchor="mm",
        )
    return page


def page_event(
    band: str,
    when: str,
    title: str,
    time: str,
    venue: str,
    art: str | None = None,
) -> Image.Image:
    page = _canvas(band)
    cx = W // 2
    accent, cream, body = _text_palette(band)
    poster = art is None
    f_when = _font("Cinzel-SemiBold.ttf", 44 if poster else 40)
    f_title = _font("Cinzel-SemiBold.ttf", 124 if poster else 88)
    f_time = _font("CormorantGaramond-Regular.ttf", 56 if poster else 52)
    f_venue = _font("CormorantGaramond-Regular.ttf", 50 if poster else 46)
    margin = W - 2 * FRAME - 120

    if art:
        art_w = int(W * 0.66)
        art_bottom = _paste_arch(page, art, cx, INNER_TOP, art_w)
        band_top = art_bottom + 16
        _dark_band(page, band, band_top, INNER_BOT)
        zone_top, zone_bot = band_top, INNER_BOT
    else:
        _dark_band(page, band, INNER_TOP, INNER_BOT)
        _mandala_ring(page, cx, (INNER_TOP + INNER_BOT) // 2, accent)
        zone_top, zone_bot = INNER_TOP, INNER_BOT

    draw = ImageDraw.Draw(page)
    venue_lines = _wrap(draw, venue, f_venue, margin)
    block_h = (
        _line_h(draw, when, f_when)
        + 20
        + _line_h(draw, title, f_title)
        + 24
        + 56
        + _line_h(draw, time, f_time)
        + 28
    )
    for line in venue_lines:
        block_h += _line_h(draw, line, f_venue) + 10
    y = zone_top + max(48, (zone_bot - zone_top - block_h) // 2)

    draw.text((cx, y), when, font=f_when, fill=accent, anchor="mt")
    y += _line_h(draw, when, f_when) + 20
    draw.text((cx, y), title, font=f_title, fill=cream, anchor="mt")
    y += _line_h(draw, title, f_title) + 24
    _rule(draw, y, cx, 440, accent)
    y += 48
    draw.text((cx, y), time, font=f_time, fill=body, anchor="mt")
    y += _line_h(draw, time, f_time) + 28
    for line in venue_lines:
        draw.text((cx, y), line, font=f_venue, fill=body, anchor="mt")
        y += _line_h(draw, line, f_venue) + 10
    return page


HOME_VENUE = "Gurah Jattan, Ghagwal, Samba, J&K"


def main() -> None:
    os.makedirs(PRINT_DIR, exist_ok=True)
    tmp_dir = os.path.join(PRINT_DIR, "_pages")
    os.makedirs(tmp_dir, exist_ok=True)

    specs = [
        ("01-cover.jpg", page_cover),
        ("02-invitation.jpg", page_invitation),
        (
            "03-home-celebrations.jpg",
            lambda: page_combined(
                "jade",
                "At our residence",
                [
                    (
                        "Sunday, 17th January 2027",
                        "Ramayan Path",
                        "9:00 am onwards",
                        f"Gurah Jattan, Ghagwal, Samba, J&K",
                    ),
                    (
                        "Monday, 18th January 2027",
                        "Satsang",
                        "11:00 am – 3:00 pm",
                        "At our residence (same address)",
                    ),
                    (
                        "Wednesday, 20th January 2027",
                        "Lunch",
                        "2:00 pm onwards",
                        "At our residence (same address)",
                    ),
                ],
            ),
        ),
        (
            "04-mehndi-sangeet.jpg",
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
            "05-wedding-day.jpg",
            lambda: page_combined(
                "night",
                "Wedding day · 23rd January 2027",
                [
                    (
                        "Evening",
                        "Saanth",
                        "5:00 pm",
                        f"At our residence — {HOME_VENUE}",
                    ),
                    (
                        "Night",
                        "Baraat",
                        "8:00 pm onwards",
                        "Ramada Plaza by Wyndham — Vijaypur, Samba, Jammu & Kashmir",
                    ),
                ],
                art="art-baraat.jpg",
                footnote="With compliments from Near & Dear Ones",
            ),
        ),
    ]

    paths: list[str] = []
    for name, fn in specs:
        path = os.path.join(tmp_dir, name)
        img = fn()
        img.save(path, "JPEG", quality=94, dpi=(DPI, DPI), optimize=True)
        paths.append(path)
        print("page", name, os.path.getsize(path) // 1024, "KB")

    out = os.path.join(PRINT_DIR, "wedding-invitation-by-function.pdf")
    layout = img2pdf.get_layout_fun(pagesize=(W / DPI * 72, H / DPI * 72))
    with open(out, "wb") as f:
        f.write(img2pdf.convert(paths, layout_fun=layout))

    print("PDF", out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    main()