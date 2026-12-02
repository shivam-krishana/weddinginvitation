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

ROMAN = (
    "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X",
)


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


def _corner_brackets(draw: ImageDraw.ImageDraw, m: int, color: tuple[int, int, int]) -> None:
    arm = 72
    for x0, y0, dx, dy in (
        (m, m, 1, 1),
        (W - m, m, -1, 1),
        (m, H - m, 1, -1),
        (W - m, H - m, -1, -1),
    ):
        draw.line([(x0, y0), (x0 + dx * arm, y0)], fill=color, width=4)
        draw.line([(x0, y0), (x0, y0 + dy * arm)], fill=color, width=4)
        draw.ellipse([x0 - 6, y0 - 6, x0 + 6, y0 + 6], fill=color)


def _frame_page(page: Image.Image, page_no: int) -> Image.Image:
    base = page.convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    m = FRAME
    draw.rectangle([m, m, W - m, H - m], outline=(*GOLD, 220), width=4)
    draw.rectangle([m + 16, m + 16, W - m - 16, H - m - 16], outline=(*GOLD_DEEP, 160), width=2)
    _corner_brackets(draw, m + 8, GOLD)
    draw.text(
        (W // 2, H - m - 28),
        ROMAN[page_no - 1] if 0 < page_no <= len(ROMAN) else "",
        font=_font("Cinzel-SemiBold.ttf", 28),
        fill=(*GOLD_DEEP, 200),
        anchor="mm",
    )
    return Image.alpha_composite(base, layer).convert("RGB")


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


def _draw_palace_arch(draw: ImageDraw.ImageDraw, cx: int, base_y: int, accent: tuple[int, int, int]) -> None:
    w, h = int(W * 0.38), int(H * 0.2)
    left, top = cx - w, base_y - h
    right, bottom = cx + w, base_y + int(h * 0.15)
    draw.arc([left, top, right, bottom + h], 200, 340, fill=accent, width=8)
    draw.arc([left + 28, top + 30, right - 28, bottom + h - 20], 205, 335, fill=accent, width=3)


def _text_card(
    page: Image.Image,
    band: str,
    top_y: int,
    bottom_y: int,
) -> tuple[Image.Image, tuple[int, int, int, int]]:
    light = band in ("saffron", "ochre")
    alpha = 55 if light else 72
    fill = (255, 252, 245, alpha) if light else (8, 12, 28, alpha)
    margin_x = FRAME + 56
    box = (margin_x, top_y, W - margin_x, bottom_y)
    layer = page.convert("RGBA")
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(card)
    cdraw.rounded_rectangle(box, radius=36, fill=fill, outline=(*GOLD, 180), width=3)
    merged = Image.alpha_composite(layer, card)
    page.paste(merged.convert("RGB"))
    return page, box


def _canvas(band: str, page_no: int) -> Image.Image:
    page = _grain(_damask(_gradient(band)))
    page = _frame_page(page, page_no)
    return page


def page_cover(page_no: int = 1) -> Image.Image:
    page = _canvas("night", page_no)
    accent, cream, _ = _text_palette("night")
    cx = W // 2
    _stars(page, 56)
    draw = ImageDraw.Draw(page)

    skyline_path = os.path.join(ROOT, "skyline.png")
    if os.path.isfile(skyline_path):
        sky = Image.open(skyline_path).convert("RGBA")
        sw = W - FRAME * 2
        sh = int(sky.size[1] * (sw / sky.size[0]))
        sky = sky.resize((sw, sh), Image.LANCZOS)
        page.paste(sky, (FRAME, H - sh - FRAME - 20), sky)

    y = int(H * 0.14)
    draw.text((cx, y), "Wedding Invitation", font=_font("Cinzel-SemiBold.ttf", 54), fill=accent, anchor="mt")
    y += 72
    draw.text((cx, y), "॥ शुभ विवाह ॥", font=_devanagari(60), fill=cream, anchor="mt")
    y += int(H * 0.14)
    draw.text((cx, y), "Shivali", font=_font("Cinzel-SemiBold.ttf", 128), fill=cream, anchor="mt")
    y += 120
    _weds_line(draw, y, cx, accent)
    y += 56
    draw.text((cx, y), "Aastik", font=_font("Cinzel-SemiBold.ttf", 128), fill=cream, anchor="mt")
    y += 140
    _rule(draw, y, cx, 440, accent)
    y += 48
    draw.text(
        (cx, y),
        "Saturday, 23rd January 2027",
        font=_font("Cinzel-SemiBold.ttf", 50),
        fill=cream,
        anchor="mt",
    )
    y += 64
    draw.text(
        (cx, y),
        "Samba · Jammu & Kashmir",
        font=_font("CormorantGaramond-Regular.ttf", 46),
        fill=accent,
        anchor="mt",
    )
    return page


def page_invitation(page_no: int = 2) -> Image.Image:
    page = _canvas("saffron", page_no)
    _paste_garland(page)
    cx = W // 2
    accent, _, body = _text_palette("saffron")
    art_bottom = _paste_arch(page, "art-couple.jpg", cx, FRAME + int(H * 0.06), int(W * 0.5))
    card_top = art_bottom + 36
    card_bot = H - FRAME - 100
    page, box = _text_card(page, "saffron", card_top, card_bot)
    draw = ImageDraw.Draw(page)
    y = card_top + 44
    draw.text((cx, y), "Invitation", font=_font("Cinzel-SemiBold.ttf", 50), fill=accent, anchor="mt")
    y += 72
    draw.text(
        (cx, y),
        "There are moments in life too joyful to celebrate alone.",
        font=_font("CormorantGaramond-Regular.ttf", 46),
        fill=body,
        anchor="mt",
    )
    y += 68
    margin = box[2] - box[0] - 80
    para = (
        "With hearts full of happiness and gratitude, our family requests the honour "
        "of your presence and your affectionate blessings on the auspicious occasion "
        "of the marriage of"
    )
    f_body = _font("CormorantGaramond-Regular.ttf", 40)
    for line in _wrap(draw, para, f_body, margin):
        draw.text((cx, y), line, font=f_body, fill=body, anchor="mt")
        y += _line_h(draw, line, f_body) + 10
    y += 8
    draw.text((cx, y), "Shivali  &  Aastik", font=_font("GreatVibes-Regular.ttf", 100), fill=accent, anchor="mt")
    y += 108
    tail = (
        "as they begin their journey together, surrounded by the love of those "
        "dearest to them."
    )
    for line in _wrap(draw, tail, f_body, margin):
        draw.text((cx, y), line, font=f_body, fill=body, anchor="mt")
        y += _line_h(draw, line, f_body) + 10
    return page


def page_event(
    band: str,
    when: str,
    title: str,
    time: str,
    venue: str,
    page_no: int,
    art: str | None = None,
) -> Image.Image:
    page = _canvas(band, page_no)
    if band == "saffron":
        _paste_garland(page)
    cx = W // 2
    accent, cream, body = _text_palette(band)
    draw = ImageDraw.Draw(page)

    top = FRAME + int(H * 0.05)
    if art:
        art_bottom = _paste_arch(page, art, cx, top, int(W * 0.54))
        card_top = art_bottom + 28
    else:
        _draw_palace_arch(draw, cx, int(H * 0.3), accent)
        card_top = int(H * 0.34)

    card_bot = H - FRAME - 96
    page, box = _text_card(page, band, card_top, card_bot)
    draw = ImageDraw.Draw(page)
    y = card_top + 40
    draw.text((cx, y), "On the following occasion", font=_font("Cinzel-SemiBold.ttf", 34), fill=accent, anchor="mt")
    y += 58
    draw.text((cx, y), when, font=_font("Cinzel-SemiBold.ttf", 36), fill=accent, anchor="mt")
    y += 64
    draw.text((cx, y), title, font=_font("Cinzel-SemiBold.ttf", 86), fill=cream, anchor="mt")
    y += _line_h(draw, title, _font("Cinzel-SemiBold.ttf", 86)) + 20
    _rule(draw, y, cx, min(400, (box[2] - box[0]) // 2 - 20), accent)
    y += 44
    draw.text((cx, y), time, font=_font("CormorantGaramond-Regular.ttf", 50), fill=body, anchor="mt")
    y += 68
    margin = box[2] - box[0] - 72
    f_venue = _font("CormorantGaramond-Regular.ttf", 44)
    for line in _wrap(draw, venue, f_venue, margin):
        draw.text((cx, y), line, font=f_venue, fill=body, anchor="mt")
        y += _line_h(draw, line, f_venue) + 8
    return page


def page_rsvp(page_no: int = 9) -> Image.Image:
    page = _canvas("plum", page_no)
    cx = W // 2
    accent, cream, body = _text_palette("plum")
    draw = ImageDraw.Draw(page)
    _draw_palace_arch(draw, cx, int(H * 0.26), accent)
    card_top = int(H * 0.28)
    page, box = _text_card(page, "plum", card_top, H - FRAME - 90)
    draw = ImageDraw.Draw(page)
    y = card_top + 50
    draw.text((cx, y), "We would be delighted", font=_font("Cinzel-SemiBold.ttf", 42), fill=accent, anchor="mt")
    y += 52
    draw.text((cx, y), "to hear from you", font=_font("Cinzel-SemiBold.ttf", 42), fill=accent, anchor="mt")
    y += 88
    draw.text((cx, y), "Please R.S.V.P.", font=_font("Cinzel-SemiBold.ttf", 92), fill=cream, anchor="mt")
    y += 130
    _rule(draw, y, cx, 380, accent)
    y += 52
    draw.text(
        (cx, y),
        "Kindly respond via WhatsApp or phone.",
        font=_font("CormorantGaramond-Regular.ttf", 48),
        fill=body,
        anchor="mt",
    )
    y += 76
    draw.text(
        (cx, y),
        "Your blessings and company mean the world to us.",
        font=_font("CormorantGaramond-Regular.ttf", 44),
        fill=body,
        anchor="mt",
    )
    return page


def page_closing(page_no: int = 10) -> Image.Image:
    page = _canvas("night", page_no)
    cx = W // 2
    accent, cream, _ = _text_palette("night")
    _stars(page, 36)
    draw = ImageDraw.Draw(page)
    dy = int(H * 0.32)
    # Diya (from site footer, simplified)
    draw.polygon([(cx, dy - 50), (cx + 34, dy + 36), (cx - 34, dy + 36)], fill=GOLD)
    draw.polygon([(cx, dy - 28), (cx + 18, dy + 18), (cx - 18, dy + 18)], fill=(255, 220, 140))
    draw.ellipse([cx - 130, dy + 50, cx + 130, dy + 118], fill=(168, 100, 36), outline=GOLD, width=5)
    draw.rectangle([cx - 150, dy + 44, cx + 150, dy + 56], fill=(140, 85, 32), outline=GOLD, width=2)

    card_top = int(H * 0.48)
    page, _ = _text_card(page, "night", card_top, H - FRAME - 90)
    draw = ImageDraw.Draw(page)
    draw.text((cx, card_top + 48), "With compliments from", font=_font("Cinzel-SemiBold.ttf", 48), fill=accent, anchor="mt")
    draw.text(
        (cx, card_top + 120),
        "Near & Dear Ones",
        font=_font("GreatVibes-Regular.ttf", 112),
        fill=cream,
        anchor="mt",
    )
    _rule(draw, card_top + 220, cx, 360, accent)
    draw.text(
        (cx, card_top + 264),
        "Shivali  &  Aastik",
        font=_font("GreatVibes-Regular.ttf", 76),
        fill=accent,
        anchor="mt",
    )
    return page


def main() -> None:
    os.makedirs(PRINT_DIR, exist_ok=True)
    tmp_dir = os.path.join(PRINT_DIR, "_pages")
    os.makedirs(tmp_dir, exist_ok=True)

    specs = [
        ("01-cover.jpg", lambda: page_cover(1)),
        ("02-invitation.jpg", lambda: page_invitation(2)),
        (
            "03-ramayan-path.jpg",
            lambda: page_event(
                "jade",
                "Sunday, 17th January 2027",
                "Ramayan Path",
                "9:00 am onwards",
                "At our residence — Gurah Jattan, Ghagwal, Samba, J&K",
                3,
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
                4,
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
                5,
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
                6,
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
                7,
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
                8,
                "art-baraat.jpg",
            ),
        ),
        ("09-rsvp.jpg", lambda: page_rsvp(9)),
        ("10-closing.jpg", lambda: page_closing(10)),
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