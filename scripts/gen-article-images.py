"""
Generate one editorial thumbnail PER article for 健康小角落 (corner.html).

Each is 800x600 (4:3), drawn at 3x supersample then downscaled (LANCZOS) for
clean anti-aliased edges, finished with a faint grain to match the site's
paper texture. Palette is taken verbatim from @theme in src/main.css.

Output (images/<slug>.jpg):
  timing, winter-blood-pressure, elderly-meds, medication-abbreviations,
  baby-fever, supplements-myths, clinic-visit-checklist

Run:  python scripts/gen-article-images.py
"""
from PIL import Image, ImageDraw, ImageChops, ImageFont
import os, math

SS = 3
W, H = 800, 600
CW, CH = W * SS, H * SS
OUT = os.path.join(os.path.dirname(__file__), "..", "images")

# palette (src/main.css @theme)
cream      = (242, 236, 224)
paper      = (248, 243, 232)
bone       = (235, 227, 210)
moss       = (107, 116, 84)
moss_dark  = (74, 81, 57)
forest     = (43, 51, 32)
honey      = (232, 183, 90)
honey_dark = (194, 138, 46)
ink        = (43, 36, 24)
stone      = (107, 100, 84)
brick      = (176, 84, 56)   # warm red accent (fever / warning), tuned to palette


def s(v):
    return int(round(v * SS))


def font(size, bold=True):
    for p in ([r"C:\Windows\Fonts\arialbd.ttf"] if bold else []) + \
             [r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeui.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def vgrad(c1, c2):
    col = Image.new("RGB", (1, CH))
    px = col.load()
    for y in range(CH):
        t = y / (CH - 1)
        px[0, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    return col.resize((CW, CH))


def finish(img, fname, grain=0.05, q=90):
    img = img.resize((W, H), Image.LANCZOS)
    if grain > 0:
        noise = Image.effect_noise((W, H), 22).convert("L").convert("RGB")
        img = Image.blend(img, ImageChops.overlay(img, noise), grain)
    path = os.path.join(OUT, fname)
    img.save(path, "JPEG", quality=q, subsampling=0)
    print("wrote", os.path.normpath(path))


def heart(d, cx, cy, scale, col, outline=None, ow=0):
    pts = []
    for i in range(81):
        t = 2 * math.pi * i / 80
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * scale, cy - y * scale))
    d.polygon(pts, fill=col)
    if outline and ow:
        d.line(pts + [pts[0]], fill=outline, width=ow, joint="curve")


def ctext(d, cx, cy, text, fnt, fill):
    b = d.textbbox((0, 0), text, font=fnt)
    d.text((cx - (b[2] - b[0]) / 2 - b[0], cy - (b[3] - b[1]) / 2 - b[1]),
           text, font=fnt, fill=fill)


# ------------------------------------------------------------------
# timing — clock + capsule + honey sun
# ------------------------------------------------------------------
def timing():
    img = vgrad(paper, bone)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([s(560), s(-150), s(940), s(230)], fill=(*honey, 235))
    d.ellipse([s(610), s(-100), s(890), s(180)], fill=(*honey, 90))

    cx, cy, r = s(300), s(330), s(150)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*cream, 255), outline=ink, width=s(9))
    for i in range(12):
        a = math.radians(i * 30)
        r1, r2 = r - s(8), r - s(26)
        d.line([cx + r1 * math.sin(a), cy - r1 * math.cos(a),
                cx + r2 * math.sin(a), cy - r2 * math.cos(a)], fill=ink, width=s(5))
    ha, ma = math.radians(-60), math.radians(60)
    d.line([cx, cy, cx + (r - s(70)) * math.sin(ha), cy - (r - s(70)) * math.cos(ha)], fill=ink, width=s(9))
    d.line([cx, cy, cx + (r - s(38)) * math.sin(ma), cy - (r - s(38)) * math.cos(ma)], fill=honey_dark, width=s(7))
    d.ellipse([cx - s(11), cy - s(11), cx + s(11), cy + s(11)], fill=honey_dark)

    size, rect, rad = (s(300), s(124)), [s(6), s(6), s(294), s(118)], s(56)
    midx = (rect[0] + rect[2]) // 2
    C = Image.new("RGBA", size, (0, 0, 0, 0)); cd = ImageDraw.Draw(C)
    cd.rounded_rectangle(rect, radius=rad, fill=honey)
    cd.rectangle([midx, rect[1], rect[2], rect[3]], fill=cream)
    cd.rounded_rectangle(rect, radius=rad, outline=ink, width=s(7))
    cd.line([midx, rect[1] + s(4), midx, rect[3] - s(4)], fill=ink, width=s(5))
    M = Image.new("L", size, 0); ImageDraw.Draw(M).rounded_rectangle(rect, radius=rad, fill=255)
    C.putalpha(M)
    cap = C.rotate(26, expand=True, resample=Image.BICUBIC)
    img.paste(cap, (s(440), s(380)), cap)
    finish(img, "timing.jpg")


# ------------------------------------------------------------------
# winter-blood-pressure — pressure gauge + heart + snowflake
# ------------------------------------------------------------------
def winter_blood_pressure():
    img = vgrad(paper, bone)
    d = ImageDraw.Draw(img, "RGBA")

    # snowflake, top-right
    sx, sy, sr = s(660), s(140), s(90)
    for k in range(6):
        a = math.radians(k * 60)
        ex, ey = sx + sr * math.cos(a), sy + sr * math.sin(a)
        d.line([sx, sy, ex, ey], fill=(*stone, 230), width=s(6))
        for f in (0.5, 0.74):
            bx, by = sx + sr * f * math.cos(a), sy + sr * f * math.sin(a)
            for sgn in (-1, 1):
                ba = a + sgn * math.radians(38)
                d.line([bx, by, bx + sr * 0.26 * math.cos(ba), by + sr * 0.26 * math.sin(ba)],
                       fill=(*stone, 230), width=s(6))

    # gauge dial
    cx, cy, r = s(330), s(320), s(170)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(*cream, 255), outline=ink, width=s(9))
    # warning arc (high zone) honey
    d.arc([cx - r + s(20), cy - r + s(20), cx + r - s(20), cy + r - s(20)],
          start=-90, end=-20, fill=honey_dark, width=s(16))
    # ticks across a speedometer sweep (-130°..+130° from top)
    for i in range(11):
        ang = math.radians(-130 + i * 26)
        r1, r2 = r - s(14), r - s(34)
        d.line([cx + r1 * math.sin(ang), cy - r1 * math.cos(ang),
                cx + r2 * math.sin(ang), cy - r2 * math.cos(ang)], fill=ink, width=s(5))
    # needle to a high reading (~ +95°)
    na = math.radians(95)
    d.line([cx, cy, cx + (r - s(46)) * math.sin(na), cy - (r - s(46)) * math.cos(na)],
           fill=brick, width=s(9))
    # heart at hub
    heart(d, cx, cy + s(6), s(2.7), honey, outline=ink, ow=s(5))
    finish(img, "winter-blood-pressure.jpg")


# ------------------------------------------------------------------
# elderly-meds — weekly pill organizer + loose tablet
# ------------------------------------------------------------------
def elderly_meds():
    img = vgrad(bone, paper)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([s(610), s(70), s(770), s(230)], fill=(*moss, 230))
    d.ellipse([s(650), s(110), s(770), s(230)], fill=(*moss, 90))

    d.ellipse([s(120), s(120), s(232), s(232)], fill=cream, outline=ink, width=s(7))
    d.line([s(150), s(176), s(202), s(176)], fill=stone, width=s(6))

    cont = [s(110), s(300), s(690), s(470)]
    d.rounded_rectangle(cont, radius=s(26), fill=cream, outline=ink, width=s(8))
    n, pad, gap = 7, s(34), s(16)
    il, ir, it, ib = cont[0] + pad, cont[2] - pad, cont[1] + pad, cont[3] - pad
    cw = (ir - il - gap * (n - 1)) / n
    dots = [honey, moss, honey_dark, honey, moss, honey_dark, honey]
    for i in range(n):
        x0 = il + i * (cw + gap)
        cell = [x0, it, x0 + cw, ib]
        d.rounded_rectangle(cell, radius=s(12), fill=paper, outline=stone, width=s(4))
        ccx, ccy, rr = (cell[0] + cell[2]) / 2, (cell[1] + cell[3]) / 2, cw * 0.26
        d.ellipse([ccx - rr, ccy - rr, ccx + rr, ccy + rr], fill=dots[i])
    finish(img, "elderly-meds.jpg")


# ------------------------------------------------------------------
# medication-abbreviations — medicine bag with Rx + abbreviations
# ------------------------------------------------------------------
def medication_abbreviations():
    img = vgrad(paper, bone)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([s(610), s(360), s(810), s(560)], fill=(*honey, 85))

    # medicine bag (drug packet): body + folded top, centered
    bx0, by0, bx1, by1 = s(235), s(112), s(565), s(548)
    cxm = (bx0 + bx1) // 2
    d.polygon([(bx0, by0 + s(40)), (bx0 + s(55), by0), (bx1 - s(55), by0),
               (bx1, by0 + s(40))], fill=bone, outline=ink)
    d.rounded_rectangle([bx0, by0 + s(38), bx1, by1], radius=s(18), fill=cream, outline=ink, width=s(8))
    # fold line
    d.line([bx0 + s(6), by0 + s(78), bx1 - s(6), by0 + s(78)], fill=(*ink, 110), width=s(4))

    # Rx mark
    ctext(d, cxm, by0 + s(146), "Rx", font(s(92)), honey_dark)

    # abbreviation "label" lines (all inside the bag)
    rows = ["PRN  ·  QID", "PO  ·  HS", "BID  ·  TID"]
    f = font(s(38))
    ly = by0 + s(212)
    for r in rows:
        ctext(d, cxm, ly + s(22), r, f, ink)
        d.line([bx0 + s(44), ly + s(52), bx1 - s(44), ly + s(52)], fill=(*stone, 120), width=s(3))
        ly += s(74)
    finish(img, "medication-abbreviations.jpg")


# ------------------------------------------------------------------
# baby-fever — thermometer (high) + baby bottle
# ------------------------------------------------------------------
def baby_fever():
    img = vgrad(paper, bone)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([s(560), s(-140), s(940), s(240)], fill=(*honey, 110))

    # clinical thermometer, tilted, drawn on its own layer
    LW, LH = s(150), s(470)
    T = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); td = ImageDraw.Draw(T)
    tube = [s(54), s(20), s(96), s(380)]
    bulb = [s(34), s(350), s(116), s(452)]
    td.ellipse(bulb, fill=brick, outline=ink, width=s(7))
    td.rounded_rectangle(tube, radius=s(21), fill=cream, outline=ink, width=s(7))
    # mercury column (high)
    td.rounded_rectangle([s(64), s(120), s(86), s(392)], radius=s(11), fill=brick)
    td.ellipse([s(44), s(360), s(106), s(442)], fill=brick)
    # ticks
    for i in range(8):
        yy = s(60) + i * s(38)
        td.line([s(96), yy, s(112), yy], fill=ink, width=s(4))
    therm = T.rotate(18, expand=True, resample=Image.BICUBIC)
    img.paste(therm, (s(150), s(90)), therm)

    # baby bottle, right
    BX, BY = s(470), s(170)
    bw = s(190)
    # nipple
    d.ellipse([BX + bw / 2 - s(34), BY - s(6), BX + bw / 2 + s(34), BY + s(70)], fill=honey, outline=ink, width=s(6))
    # collar
    d.rounded_rectangle([BX + s(20), BY + s(60), BX + bw - s(20), BY + s(110)], radius=s(12),
                        fill=bone, outline=ink, width=s(6))
    # body
    body = [BX, BY + s(104), BX + bw, BY + s(360)]
    d.rounded_rectangle(body, radius=s(40), fill=cream, outline=ink, width=s(8))
    # milk fill
    d.rounded_rectangle([BX + s(8), BY + s(250), BX + bw - s(8), BY + s(352)], radius=s(34), fill=(*honey, 150))
    # measurement ticks
    for i in range(4):
        yy = BY + s(150) + i * s(46)
        d.line([BX + s(28), yy, BX + s(70), yy], fill=(*stone, 200), width=s(4))
    finish(img, "baby-fever.jpg")


# ------------------------------------------------------------------
# supplements-myths — supplement bottle + softgels + question mark
# ------------------------------------------------------------------
def supplements_myths():
    img = vgrad(bone, paper)
    d = ImageDraw.Draw(img, "RGBA")

    # big question mark (myth), top-right
    ctext(d, s(640), s(200), "?", font(s(300)), (*honey, 235))

    # supplement bottle, left
    cx = s(290)
    cap = [cx - s(70), s(150), cx + s(70), s(220)]
    d.rounded_rectangle(cap, radius=s(14), fill=honey_dark, outline=ink, width=s(7))
    body = [cx - s(95), s(210), cx + s(95), s(470)]
    d.rounded_rectangle(body, radius=s(26), fill=cream, outline=ink, width=s(8))
    # label
    label = [cx - s(95), s(290), cx + s(95), s(420)]
    d.rounded_rectangle(label, radius=s(6), fill=bone)
    d.line([cx - s(95), s(290), cx + s(95), s(290)], fill=ink, width=s(5))
    d.line([cx - s(95), s(420), cx + s(95), s(420)], fill=ink, width=s(5))
    # cross "+" health mark on label
    d.line([cx, s(320), cx, s(390)], fill=moss, width=s(12))
    d.line([cx - s(35), s(355), cx + s(35), s(355)], fill=moss, width=s(12))

    # softgel capsules, bottom-right
    def softgel(px, py, ang, col):
        gw, gh = s(150), s(74)
        g = Image.new("RGBA", (gw, gh), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.ellipse([s(3), s(3), gw - s(3), gh - s(3)], fill=col, outline=ink, width=s(6))
        gd.ellipse([s(22), s(14), s(70), s(34)], fill=(255, 255, 255, 110))  # highlight
        g = g.rotate(ang, expand=True, resample=Image.BICUBIC)
        img.paste(g, (px, py), g)
    softgel(s(470), s(400), 18, honey)
    softgel(s(560), s(330), -24, honey_dark)
    finish(img, "supplements-myths.jpg")


# ------------------------------------------------------------------
# clinic-visit-checklist — clipboard with checks + health card
# ------------------------------------------------------------------
def clinic_visit_checklist():
    img = vgrad(paper, bone)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([s(600), s(60), s(780), s(240)], fill=(*moss, 90))

    # clipboard board
    board = [s(210), s(120), s(590), s(530)]
    d.rounded_rectangle(board, radius=s(22), fill=moss_dark, outline=ink, width=s(8))
    # clip
    d.rounded_rectangle([s(355), s(96), s(445), s(150)], radius=s(12), fill=honey_dark, outline=ink, width=s(6))
    # paper sheet
    sheet = [s(240), s(168), s(560), s(500)]
    d.rounded_rectangle(sheet, radius=s(10), fill=cream, outline=ink, width=s(5))

    # checklist rows
    rows_checked = [True, True, True, False, False]
    ry = s(210)
    for checked in rows_checked:
        box = [s(270), ry, s(316), ry + s(46)]
        d.rounded_rectangle(box, radius=s(8), fill=paper, outline=stone, width=s(4))
        if checked:
            d.line([box[0] + s(10), ry + s(24), box[0] + s(20), ry + s(36)], fill=moss, width=s(7))
            d.line([box[0] + s(20), ry + s(36), box[0] + s(38), ry + s(10)], fill=moss, width=s(7))
        # ruled text line
        d.line([s(336), ry + s(30), s(528), ry + s(30)],
               fill=(*stone, 170) if checked else (*stone, 90), width=s(6))
        ry += s(64)

    # 健保卡-style card, bottom-right corner over the board
    card = [s(470), s(430), s(640), s(540)]
    d.rounded_rectangle(card, radius=s(14), fill=honey, outline=ink, width=s(6))
    d.rounded_rectangle([s(486), s(446), s(540), s(486)], radius=s(6), fill=cream, outline=ink, width=s(4))  # photo
    d.line([s(556), s(456), s(624), s(456)], fill=ink, width=s(5))
    d.line([s(556), s(476), s(610), s(476)], fill=(*ink, 150), width=s(4))
    finish(img, "clinic-visit-checklist.jpg")


if __name__ == "__main__":
    timing()
    winter_blood_pressure()
    elderly_meds()
    medication_abbreviations()
    baby_fever()
    supplements_myths()
    clinic_visit_checklist()
