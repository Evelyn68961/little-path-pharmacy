"""
Generate the 18 NEW per-article thumbnails for 健康小角落 (corner.html).
Same technique as gen-article-images.py: 800x600, 3x supersample -> LANCZOS,
faint grain, palette from src/main.css @theme. Also writes a montage to
images/_montage.png for quick review.

Run:  python scripts/gen-more-images.py
"""
from PIL import Image, ImageDraw, ImageChops, ImageFont
import os, math

SS = 3
W, H = 800, 600
CW, CH = W * SS, H * SS
OUT = os.path.join(os.path.dirname(__file__), "..", "images")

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
brick      = (176, 84, 56)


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


def new(c1=paper, c2=bone):
    img = vgrad(c1, c2)
    return img, ImageDraw.Draw(img, "RGBA")


def finish(img, fname, grain=0.05, q=90):
    out = img.resize((W, H), Image.LANCZOS)
    if grain > 0:
        noise = Image.effect_noise((W, H), 22).convert("L").convert("RGB")
        out = Image.blend(out, ImageChops.overlay(out, noise), grain)
    out.save(os.path.join(OUT, fname), "JPEG", quality=q, subsampling=0)


def ctext(d, cx, cy, text, fnt, fill):
    b = d.textbbox((0, 0), text, font=fnt)
    d.text((cx - (b[2] - b[0]) / 2 - b[0], cy - (b[3] - b[1]) / 2 - b[1]), text, font=fnt, fill=fill)


# ---- primitives -------------------------------------------------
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


def droplet(d, cx, cy, r, col, outline=ink, ow=None):
    if ow is None:
        ow = s(6)
    apex = (cx, cy - 2.0 * r)
    pts = [apex]
    for deg in range(325, 576, 6):
        a = math.radians(deg)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=col)
    if outline and ow:
        d.line(pts + [apex], fill=outline, width=ow, joint="curve")


def tablet(d, cx, cy, r, col=cream, score=True):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=ink, width=s(7))
    if score:
        d.line([cx - r * 0.55, cy, cx + r * 0.55, cy], fill=stone, width=s(5))


def sun(d, cx, cy, r, col=honey, rays=True):
    if rays:
        for k in range(12):
            a = math.radians(k * 30)
            d.line([cx + (r + s(14)) * math.cos(a), cy + (r + s(14)) * math.sin(a),
                    cx + (r + s(40)) * math.cos(a), cy + (r + s(40)) * math.sin(a)],
                   fill=col, width=s(8))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)


def capsule(img, cx, cy, w, h, ang, col_l, col_r):
    size = (w + s(8), h + s(8))
    rect = [s(4), s(4), w + s(4), h + s(4)]
    rad = h // 2
    midx = (rect[0] + rect[2]) // 2
    C = Image.new("RGBA", size, (0, 0, 0, 0)); cd = ImageDraw.Draw(C)
    cd.rounded_rectangle(rect, radius=rad, fill=col_l)
    cd.rectangle([midx, rect[1], rect[2], rect[3]], fill=col_r)
    cd.rounded_rectangle(rect, radius=rad, outline=ink, width=s(6))
    cd.line([midx, rect[1] + s(3), midx, rect[3] - s(3)], fill=ink, width=s(4))
    M = Image.new("L", size, 0); ImageDraw.Draw(M).rounded_rectangle(rect, radius=rad, fill=255)
    C.putalpha(M)
    C = C.rotate(ang, expand=True, resample=Image.BICUBIC)
    img.paste(C, (int(cx - C.width / 2), int(cy - C.height / 2)), C)


def bottle(d, cx, topy, w, bodyh, capcol=honey_dark, bodycol=cream, label=True):
    cap = [cx - w * 0.42, topy, cx + w * 0.42, topy + s(56)]
    d.rounded_rectangle(cap, radius=s(12), fill=capcol, outline=ink, width=s(6))
    body = [cx - w / 2, topy + s(46), cx + w / 2, topy + s(46) + bodyh]
    d.rounded_rectangle(body, radius=s(22), fill=bodycol, outline=ink, width=s(7))
    if label:
        ly0 = body[1] + bodyh * 0.32
        lbl = [body[0], ly0, body[2], ly0 + bodyh * 0.42]
        d.rounded_rectangle(lbl, radius=s(6), fill=bone)
        d.line([lbl[0], lbl[1], lbl[2], lbl[1]], fill=ink, width=s(4))
        d.line([lbl[0], lbl[3], lbl[2], lbl[3]], fill=ink, width=s(4))
    return body


def leaf(img, cx, cy, ang, col):
    lw, lh = s(120), s(58)
    lf = Image.new("RGBA", (lw, lh), (0, 0, 0, 0)); ld = ImageDraw.Draw(lf)
    ld.ellipse([s(3), s(3), lw - s(3), lh - s(3)], fill=col, outline=moss_dark, width=s(4))
    ld.line([s(12), lh // 2, lw - s(12), lh // 2], fill=moss_dark, width=s(3))
    lf = lf.rotate(ang, expand=True, resample=Image.BICUBIC)
    img.paste(lf, (int(cx - lf.width / 2), int(cy - lf.height / 2)), lf)


def prohibit(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=brick, width=s(10))
    a = math.radians(45)
    d.line([cx - r * math.cos(a), cy - r * math.sin(a), cx + r * math.cos(a), cy + r * math.sin(a)],
           fill=brick, width=s(10))


# ================================================================
# 用藥安全
# ================================================================
def art_split():
    img, d = new(paper, bone)
    sun(d, s(690), s(110), s(70), col=(232, 183, 90), rays=False)
    # split round tablet (two halves with a gap), left
    cx, cy, r = s(270), s(310), s(120)
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 95, 265, fill=cream, outline=ink, width=s(7))
    d.pieslice([cx + s(24) - r, cy - r, cx + s(24) + r, cy + r], 275, 85, fill=cream, outline=ink, width=s(7))
    d.line([cx - s(6), cy - r * 0.5, cx - s(6), cy + r * 0.5], fill=stone, width=s(5))
    # capsule with prohibition (do not split), lower-right
    capsule(img, s(560), s(430), s(220), s(96), -20, honey, cream)
    prohibit(d, s(560), s(430), s(118))
    finish(img, "split-pills.jpg")


def art_grapefruit():
    img, d = new(paper, bone)
    # grapefruit half, left
    cx, cy, r = s(290), s(300), s(160)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(225, 150, 95), outline=ink, width=s(8))
    d.ellipse([cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78], fill=(238, 196, 150), outline=(*ink, 120), width=s(4))
    for k in range(8):
        a = math.radians(k * 45)
        d.line([cx, cy, cx + r * 0.72 * math.cos(a), cy + r * 0.72 * math.sin(a)], fill=(214, 160, 120), width=s(5))
    d.ellipse([cx - s(16), cy - s(16), cx + s(16), cy + s(16)], fill=(238, 196, 150))
    # capsule, right
    capsule(img, s(580), s(380), s(230), s(98), -18, honey, cream)
    finish(img, "drug-interactions.jpg")


def art_storage():
    img, d = new(bone, paper)
    sun(d, s(660), s(150), s(80))
    droplet(d, s(640), s(420), s(70), (150, 196, 210))  # humidity drop (cool tint)
    b = bottle(d, s(300), s(170), s(220), s(300))
    ctext(d, (b[0] + b[2]) // 2, b[1] + (b[3] - b[1]) * 0.53, "Rx", font(s(56)), honey_dark)
    finish(img, "storage-heat.jpg")


def art_expiry():
    img, d = new(paper, bone)
    # calendar
    cal = [s(150), s(150), s(520), s(470)]
    d.rounded_rectangle(cal, radius=s(22), fill=cream, outline=ink, width=s(8))
    d.rounded_rectangle([cal[0], cal[1], cal[2], cal[1] + s(70)], radius=s(22), fill=honey)
    d.rectangle([cal[0], cal[1] + s(40), cal[2], cal[1] + s(70)], fill=honey)
    for i in range(2):
        x = cal[0] + s(90) + i * s(190)
        d.line([x, cal[1] - s(18), x, cal[1] + s(28)], fill=ink, width=s(10))
    # grid dots
    gx0, gy0 = cal[0] + s(46), cal[1] + s(118)
    for r_ in range(3):
        for c_ in range(5):
            cxp, cyp = gx0 + c_ * s(66), gy0 + r_ * s(70)
            d.ellipse([cxp - s(12), cyp - s(12), cxp + s(12), cyp + s(12)], fill=(*stone, 150))
    # circled date
    cxp, cyp = gx0 + 3 * s(66), gy0 + 1 * s(70)
    d.ellipse([cxp - s(26), cyp - s(26), cxp + s(26), cyp + s(26)], outline=brick, width=s(7))
    # tablet
    tablet(d, s(600), s(420), s(74), cream)
    finish(img, "expiry-date.jpg")


# ================================================================
# 季節保健
# ================================================================
def art_flu():
    img, d = new(paper, bone)
    sun(d, s(660), s(120), s(66), col=(*honey, 255), rays=False)
    # surgical mask, centered, slight tilt via layer
    L = Image.new("RGBA", (s(520), s(360)), (0, 0, 0, 0)); md = ImageDraw.Draw(L)
    body = [s(70), s(70), s(450), s(290)]
    md.rounded_rectangle(body, radius=s(40), fill=cream, outline=ink, width=s(8))
    for i in range(3):
        yy = body[1] + s(54) + i * s(56)
        md.line([body[0] + s(10), yy, body[2] - s(10), yy], fill=(*stone, 150), width=s(6))
    # ear loops
    md.arc([s(2), s(90), s(120), s(280)], 300, 60, fill=ink, width=s(8))
    md.arc([s(400), s(90), s(518), s(280)], 120, 240, fill=ink, width=s(8))
    Lr = L.rotate(8, expand=True, resample=Image.BICUBIC)
    img.paste(Lr, (s(150), s(150)), Lr)
    finish(img, "flu-season-care.jpg")


def art_heatstroke():
    img, d = new((250, 226, 180), (235, 198, 140))  # hot tint
    sun(d, s(250), s(230), s(140), col=honey)
    sun_overlay = None
    # water glass, right
    gx0, gy0, gx1, gy1 = s(540), s(220), s(680), s(480)
    d.polygon([(gx0, gy0), (gx1, gy0), (gx1 - s(18), gy1), (gx0 + s(18), gy1)], fill=(*cream, 235), outline=ink)
    d.line([gx0, gy0, gx1, gy0], fill=ink, width=s(7))
    d.line([gx0, gy0, gx0 + s(18), gy1], fill=ink, width=s(7))
    d.line([gx1, gy0, gx1 - s(18), gy1], fill=ink, width=s(7))
    d.line([gx0 + s(18), gy1, gx1 - s(18), gy1], fill=ink, width=s(7))
    # water
    d.polygon([(gx0 + s(10), gy0 + s(90)), (gx1 - s(10), gy0 + s(90)), (gx1 - s(18), gy1 - s(6)), (gx0 + s(18), gy1 - s(6))], fill=(150, 196, 210))
    finish(img, "summer-heatstroke.jpg")


def art_allergy():
    img, d = new(paper, (228, 230, 214))
    # pollen dots floating
    for (px, py, rr) in [(s(150), s(160), s(14)), (s(620), s(200), s(18)), (s(560), s(420), s(12)),
                         (s(210), s(430), s(16)), (s(680), s(360), s(10))]:
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(*honey, 220))
    # flower, center
    cx, cy = s(360), s(300)
    for k in range(6):
        a = math.radians(k * 60)
        px, py = cx + s(96) * math.cos(a), cy + s(96) * math.sin(a)
        pet = Image.new("RGBA", (s(150), s(96)), (0, 0, 0, 0))
        ImageDraw.Draw(pet).ellipse([s(4), s(4), s(146), s(92)], fill=cream, outline=ink, width=s(6))
        pet = pet.rotate(-math.degrees(a), expand=True, resample=Image.BICUBIC)
        img.paste(pet, (int(px - pet.width / 2), int(py - pet.height / 2)), pet)
    d.ellipse([cx - s(56), cy - s(56), cx + s(56), cy + s(56)], fill=honey, outline=ink, width=s(7))
    finish(img, "spring-allergy.jpg")


def art_dryskin():
    img, d = new(bone, paper)
    leaf(img, s(640), s(150), -30, honey)
    # lotion tube, left, tilted
    L = Image.new("RGBA", (s(220), s(420)), (0, 0, 0, 0)); md = ImageDraw.Draw(L)
    md.rounded_rectangle([s(40), s(70), s(180), s(400)], radius=s(28), fill=cream, outline=ink, width=s(8))
    md.rounded_rectangle([s(74), s(20), s(146), s(86)], radius=s(12), fill=honey_dark, outline=ink, width=s(6))
    md.rounded_rectangle([s(64), s(150), s(156), s(300)], radius=s(8), fill=bone)
    md.line([s(64), s(150), s(156), s(150)], fill=ink, width=s(4))
    md.line([s(64), s(300), s(156), s(300)], fill=ink, width=s(4))
    Lr = L.rotate(12, expand=True, resample=Image.BICUBIC)
    img.paste(Lr, (s(150), s(150)), Lr)
    # droplet, right
    droplet(d, s(560), s(360), s(86), (150, 196, 210))
    finish(img, "autumn-dry-skin.jpg")


def art_jointpain():
    img, d = new((226, 230, 220), paper)
    # rain cloud
    cx, cy = s(330), s(200)
    for (ox, oy, rr) in [(-s(90), 0, s(78)), (0, -s(28), s(96)), (s(96), 0, s(78)), (0, s(20), s(86))]:
        d.ellipse([cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr], fill=stone)
    for i in range(4):
        rx = cx - s(120) + i * s(80)
        d.line([rx, cy + s(110), rx - s(20), cy + s(170)], fill=(150, 196, 210), width=s(9))
    # knee joint (two bones), lower
    d.ellipse([s(300), s(360), s(420), s(470)], fill=cream, outline=ink, width=s(7))  # joint
    d.line([s(360), s(360), s(360), s(300)], fill=cream, width=s(46))
    d.line([s(360), s(300), s(360), s(360)], fill=None)
    # draw bones as rounded rects
    d.rounded_rectangle([s(338), s(250), s(384), s(372)], radius=s(22), fill=cream, outline=ink, width=s(7))
    d.rounded_rectangle([s(338), s(458), s(384), s(560)], radius=s(22), fill=cream, outline=ink, width=s(7))
    d.ellipse([s(322), s(372), s(400), s(460)], fill=honey, outline=ink, width=s(7))  # sore joint glow
    finish(img, "rainy-joint-pain.jpg")


# ================================================================
# 老年照護
# ================================================================
def art_swallow():
    img, d = new(bone, paper)
    # water glass
    gx0, gy0, gx1, gy1 = s(280), s(220), s(470), s(500)
    d.polygon([(gx0, gy0), (gx1, gy0), (gx1 - s(24), gy1), (gx0 + s(24), gy1)], fill=(*cream, 235), outline=ink)
    for seg in [[(gx0, gy0), (gx0 + s(24), gy1)], [(gx1, gy0), (gx1 - s(24), gy1)], [(gx0 + s(24), gy1), (gx1 - s(24), gy1)]]:
        d.line(seg[0] + seg[1], fill=ink, width=s(7))
    d.line([gx0, gy0, gx1, gy0], fill=ink, width=s(7))
    d.polygon([(gx0 + s(12), gy0 + s(80)), (gx1 - s(12), gy0 + s(80)), (gx1 - s(24), gy1 - s(6)), (gx0 + s(24), gy1 - s(6))], fill=(150, 196, 210))
    # pill dropping in
    tablet(d, s(375), s(170), s(52), honey)
    finish(img, "swallowing-pills.jpg")


def art_fall():
    img, d = new(paper, bone)
    # walking cane, left
    d.arc([s(180), s(150), s(320), s(290)], 180, 360, fill=honey_dark, width=s(20))
    d.line([s(180), s(220), s(180), s(470)], fill=honey_dark, width=s(20))
    d.line([s(320), s(220), s(320), s(250)], fill=honey_dark, width=s(20))
    # caution triangle, right
    cx, cy, r = s(560), s(360), s(150)
    pts = [(cx, cy - r), (cx - r * 0.92, cy + r * 0.7), (cx + r * 0.92, cy + r * 0.7)]
    d.polygon(pts, fill=honey, outline=ink)
    d.line(pts + [pts[0]], fill=ink, width=s(9), joint="curve")
    ctext(d, cx, cy + s(6), "!", font(s(150)), ink)
    finish(img, "fall-prevention.jpg")


def art_polypharm():
    img, d = new(bone, paper)
    # pile of pills
    capsule(img, s(300), s(330), s(190), s(80), 24, honey, cream)
    capsule(img, s(420), s(400), s(170), s(72), -16, honey_dark, cream)
    tablet(d, s(250), s(430), s(60), cream)
    tablet(d, s(470), s(300), s(54), honey)
    tablet(d, s(360), s(250), s(48), moss)
    # reduce indicator (minus circle), top-right
    cx, cy, r = s(620), s(170), s(78)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=moss, outline=ink, width=s(7))
    d.line([cx - s(38), cy, cx + s(38), cy], fill=cream, width=s(14))
    finish(img, "polypharmacy.jpg")


def art_bloodsugar():
    img, d = new(paper, bone)
    # glucometer device
    dev = [s(190), s(150), s(470), s(490)]
    d.rounded_rectangle(dev, radius=s(28), fill=moss, outline=ink, width=s(8))
    screen = [s(225), s(195), s(435), s(320)]
    d.rounded_rectangle(screen, radius=s(12), fill=forest, outline=ink, width=s(6))
    ctext(d, (screen[0] + screen[2]) // 2, (screen[1] + screen[3]) // 2, "5.8", font(s(86)), honey)
    # buttons
    d.ellipse([s(245), s(370), s(305), s(430)], fill=cream, outline=ink, width=s(5))
    d.ellipse([s(355), s(370), s(415), s(430)], fill=honey, outline=ink, width=s(5))
    # test strip + blood drop, right
    d.rounded_rectangle([s(500), s(300), s(560), s(470)], radius=s(8), fill=cream, outline=ink, width=s(6))
    droplet(d, s(600), s(220), s(60), brick)
    finish(img, "blood-sugar-monitor.jpg")


# ================================================================
# 母嬰用藥
# ================================================================
def art_babycough():
    img, d = new(paper, bone)
    # pacifier: shield + ring + nipple
    cx, cy = s(340), s(320)
    d.ellipse([cx - s(120), cy - s(96), cx + s(120), cy + s(96)], fill=honey, outline=ink, width=s(8))  # shield
    d.ellipse([cx - s(40), cy - s(40), cx + s(40), cy + s(40)], fill=cream, outline=ink, width=s(7))    # button base
    d.ellipse([cx + s(96), cy - s(54), cx + s(204), cy + s(54)], fill=cream, outline=ink, width=s(8))   # ring
    d.ellipse([cx + s(126), cy - s(24), cx + s(174), cy + s(24)], fill=(*paper, 0), outline=ink, width=s(7))
    d.ellipse([cx - s(150), cy - s(34), cx - s(80), cy + s(34)], fill=cream, outline=ink, width=s(7))   # nipple
    # breath/cough waves
    for i in range(3):
        xx = cx - s(220) - i * s(36)
        d.arc([xx - s(30), cy - s(40), xx + s(30), cy + s(40)], 120, 240, fill=stone, width=s(6))
    finish(img, "baby-cough.jpg")


def art_pregnancy():
    img, d = new(paper, (240, 224, 206))
    cx, cy, R = s(330), s(300), s(150)
    # cradling arc (hands cupping the belly from below)
    d.arc([cx - R - s(46), cy - R + s(36), cx + R + s(46), cy + R + s(96)], 18, 162,
          fill=honey_dark, width=s(28))
    # belly
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=cream, outline=ink, width=s(9))
    heart(d, cx, cy, s(4.0), honey, outline=ink, ow=s(6))
    # capsule, upper right (capsule reads as "medicine", not a minus)
    capsule(img, s(610), s(210), s(180), s(78), -18, honey, cream)
    finish(img, "pregnancy-meds.jpg")


def art_breastfeed():
    img, d = new(paper, bone)
    # big milk droplet with heart
    droplet(d, s(330), s(330), s(150), cream)
    heart(d, s(330), s(360), s(3.2), honey, outline=ink, ow=s(5))
    # small tablet
    tablet(d, s(600), s(260), s(64), honey)
    finish(img, "breastfeeding-meds.jpg")


def art_vitamind():
    img, d = new((250, 232, 190), paper)
    sun(d, s(600), s(180), s(120), col=honey)
    # dropper bottle, left
    b = bottle(d, s(300), s(210), s(180), s(250), capcol=honey_dark, bodycol=(150, 196, 210), label=False)
    # dropper bulb on cap
    d.ellipse([s(270), s(150), s(330), s(214)], fill=brick, outline=ink, width=s(6))
    # hanging drop
    droplet(d, s(300), s(500), s(34), (150, 196, 210))
    finish(img, "baby-vitamin-d.jpg")


def art_babymed():
    img, d = new(paper, bone)
    # oral medicine syringe, tilted
    L = Image.new("RGBA", (s(520), s(220)), (0, 0, 0, 0)); md = ImageDraw.Draw(L)
    barrel = [s(80), s(70), s(400), s(150)]
    md.rounded_rectangle(barrel, radius=s(14), fill=cream, outline=ink, width=s(7))
    # liquid
    md.rounded_rectangle([s(86), s(76), s(300), s(144)], radius=s(10), fill=(*honey, 200))
    # ticks
    for i in range(5):
        xx = s(120) + i * s(56)
        md.line([xx, s(76), xx, s(104)], fill=(*ink, 160), width=s(4))
    # plunger
    md.rounded_rectangle([s(400), s(92), s(470), s(128)], radius=s(8), fill=stone, outline=ink, width=s(6))
    md.line([s(470), s(110), s(500), s(110)], fill=ink, width=s(10))
    # tip + drop
    md.polygon([(s(80), s(96), ), (s(40), s(110)), (s(80), s(124))], fill=cream, outline=ink)
    Lr = L.rotate(-14, expand=True, resample=Image.BICUBIC)
    img.paste(Lr, (s(150), s(180)), Lr)
    droplet(d, s(210), s(430), s(46), (*honey, 255))
    finish(img, "baby-medicine-tips.jpg")


NEW_FILES = [
    "split-pills.jpg", "drug-interactions.jpg", "storage-heat.jpg", "expiry-date.jpg",
    "flu-season-care.jpg", "summer-heatstroke.jpg", "spring-allergy.jpg", "autumn-dry-skin.jpg", "rainy-joint-pain.jpg",
    "swallowing-pills.jpg", "fall-prevention.jpg", "polypharmacy.jpg", "blood-sugar-monitor.jpg",
    "baby-cough.jpg", "pregnancy-meds.jpg", "breastfeeding-meds.jpg", "baby-vitamin-d.jpg", "baby-medicine-tips.jpg",
]


def montage():
    cols, tw, th, pad = 4, 280, 210, 10
    rows = (len(NEW_FILES) + cols - 1) // cols
    M = Image.new("RGB", (cols * tw + pad * (cols + 1), rows * (th + 26) + pad), (250, 247, 240))
    md = ImageDraw.Draw(M)
    f = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 16) if os.path.exists(r"C:\Windows\Fonts\arial.ttf") else ImageFont.load_default()
    for i, fn in enumerate(NEW_FILES):
        im = Image.open(os.path.join(OUT, fn)).resize((tw, th))
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + pad), pad + r * (th + 26)
        M.paste(im, (x, y))
        md.text((x + 4, y + th + 4), fn, font=f, fill=(43, 36, 24))
    M.save(os.path.join(OUT, "_montage.png"))


if __name__ == "__main__":
    for fn in [art_split, art_grapefruit, art_storage, art_expiry,
               art_flu, art_heatstroke, art_allergy, art_dryskin, art_jointpain,
               art_swallow, art_fall, art_polypharm, art_bloodsugar,
               art_babycough, art_pregnancy, art_breastfeed, art_vitamind, art_babymed]:
        fn()
        print("ok", fn.__name__)
    montage()
    print("montage ->", os.path.normpath(os.path.join(OUT, "_montage.png")))
