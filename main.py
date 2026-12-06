#!/usr/bin/env python3
"""Today's News in One Image — Monday 7 December 2026.

Draws a newspaper-style front page (1024x1024 PNG) summing up the world
news of Monday 7 December 2026. All stories are real, reported on 7 Dec 2026,
each with its source named on the page. Drawn with Pillow only; no network.
Writes /output/entry.png (falls back to ./entry.png when /output is absent).

Gate (checked after saving): the PNG must be a whole PNG, at most
1024x1024 px and at most 1,048,576 bytes, else the program exits non-zero.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"
MAX_BYTES = 1_048_576

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text(draw, x, y, text, fnt, width, fill, leading=None):
    """Draw wrapped text; returns y after the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)
INK = (20, 20, 20)
BODY = (40, 40, 40)
RED = (178, 34, 34)
RULE = (60, 60, 60)
MUTED = (90, 85, 75)
SKY = (176, 208, 232)
SEA = (46, 98, 140)


def lead_illustration(draw, x, y, w, h):
    """Strait of Hormuz scene: sky, sun, coast, sea, jet, drone boat."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY, outline=RULE, width=2)
    draw.ellipse([x + w - 74, y + 12, x + w - 18, y + 68], fill=(250, 214, 120),
                 outline=(220, 170, 60), width=2)
    # distant coast
    draw.polygon([(x, y + int(h * 0.50)), (x + int(w * 0.35), y + int(h * 0.40)),
                  (x + int(w * 0.62), y + int(h * 0.50)), (x + w, y + int(h * 0.44)),
                  (x + w, y + int(h * 0.60)), (x, y + int(h * 0.60))],
                 fill=(122, 140, 120))
    # sea
    draw.rectangle([x, y + int(h * 0.60), x + w, y + h], fill=SEA)
    for i in range(4):
        yy = y + int(h * 0.64) + i * 13
        draw.line([x + 12 + i * 9, yy, x + w - 12 - i * 7, yy],
                  fill=(140, 190, 220), width=2)
    # jet silhouette, flying right
    jx, jy = x + 22, y + 34
    draw.polygon([(jx, jy + 14), (jx + 96, jy), (jx + 132, jy + 8),
                  (jx + 100, jy + 14), (jx + 82, jy + 30), (jx + 66, jy + 30),
                  (jx + 52, jy + 40), (jx + 40, jy + 24), (jx + 8, jy + 22),
                  (jx + 24, jy + 16)], fill=(40, 40, 48))
    # drone boat with mast + red beacon
    bx, by = x + w - 140, y + h - 46
    draw.polygon([(bx, by), (bx + 104, by), (bx + 90, by + 20),
                  (bx + 14, by + 20)], fill=(235, 235, 235))
    draw.rectangle([bx + 50, by - 24, bx + 55, by], fill=(60, 60, 60))
    draw.ellipse([bx + 48, by - 32, bx + 57, by - 23], fill=RED)
    # caption strip inside the picture, bottom-left
    draw.rectangle([x + 2, y + h - 24, x + 168, y + h - 2], fill=(20, 40, 60))
    draw.text((x + 8, y + h - 22), "STRAIT OF HORMUZ", font=font(SANS_B, 12),
              fill=(255, 255, 255))


def icon(draw, x, y, kind):
    """Small 48x48 scene per card, drawn with simple shapes."""
    if kind == "globe":  # MI6 / world
        draw.ellipse([x, y, x + 48, y + 48], fill=(70, 120, 180),
                     outline=RULE, width=2)
        draw.ellipse([x + 9, y + 5, x + 39, y + 43], outline=(255, 255, 255), width=2)
        draw.line([x, y + 24, x + 48, y + 24], fill=(255, 255, 255), width=2)
        draw.line([x + 24, y, x + 24, y + 48], fill=(255, 255, 255), width=2)
    elif kind == "satellite":  # space weapon
        draw.rectangle([x + 4, y + 17, x + 15, y + 31], fill=(90, 90, 110))
        draw.rectangle([x + 33, y + 17, x + 44, y + 31], fill=(90, 90, 110))
        draw.rectangle([x + 18, y + 20, x + 30, y + 28], fill=(200, 200, 210),
                       outline=RULE, width=2)
        draw.line([x + 24, y + 28, x + 30, y + 39], fill=RED, width=3)
        draw.ellipse([x + 27, y + 37, x + 35, y + 45], fill=RED)
    elif kind == "flame":  # tunnel fire
        draw.polygon([(x + 24, y + 2), (x + 39, y + 23), (x + 44, y + 39),
                      (x + 24, y + 47), (x + 4, y + 39), (x + 9, y + 23)],
                     fill=(230, 120, 30))
        draw.polygon([(x + 24, y + 17), (x + 33, y + 30), (x + 24, y + 42),
                      (x + 15, y + 30)], fill=(250, 210, 60))
    elif kind == "trophy":  # sport
        draw.polygon([(x + 14, y + 4), (x + 34, y + 4), (x + 31, y + 26),
                      (x + 17, y + 26)], fill=(220, 180, 40), outline=RULE, width=2)
        draw.arc([x + 3, y + 4, x + 17, y + 23], 90, 270, fill=RULE, width=3)
        draw.arc([x + 31, y + 4, x + 45, y + 23], -90, 90, fill=RULE, width=3)
        draw.rectangle([x + 21, y + 26, x + 27, y + 35], fill=(220, 180, 40))
        draw.rectangle([x + 14, y + 35, x + 34, y + 40], fill=(220, 180, 40))
    elif kind == "bank":  # rates
        draw.polygon([(x + 3, y + 17), (x + 24, y + 3), (x + 45, y + 17)],
                     fill=(120, 110, 90))
        for cx in (9, 19, 29, 39):
            draw.rectangle([x + cx, y + 20, x + cx + 4, y + 40], fill=(120, 110, 90))
        draw.rectangle([x + 3, y + 42, x + 45, y + 47], fill=(120, 110, 90))
    elif kind == "alert":  # Nigeria
        draw.polygon([(x + 24, y + 2), (x + 47, y + 44), (x + 1, y + 44)],
                     fill=(220, 180, 40), outline=RULE, width=2)
        draw.rectangle([x + 22, y + 15, x + 26, y + 32], fill=INK)
        draw.ellipse([x + 22, y + 35, x + 26, y + 39], fill=INK)


STORIES = [
    ("WORLD", "MI6 chief warns of AI peril",
     "Britain's spy chief warned that AI could supercharge conflict, and said "
     "more than 600,000 Russian troops have been killed in Ukraine — but war "
     "with Russia is \"not inexorable\".",
     "Source: MI6 chief's speech, reported 7 Dec 2026", "globe"),
    ("SPACE", "China tests space weapon, U.S. admiral warns",
     "China has reportedly tested a satellite-based system able to intercept "
     "missiles launched from Earth, raising fresh fears over the "
     "militarisation of space.",
     "Source: reports, 7 Dec 2026", "satellite"),
    ("AFRICA", "54 killed in Nigeria village attacks",
     "At least 54 people were killed in armed attacks across five villages "
     "in Nigeria, reports said on Monday, in the latest deadly violence "
     "in the region.",
     "Source: reports, 7 Dec 2026", "alert"),
    ("CHINA", "Tunnel truck fire kills 22 in Fujian",
     "A fire that began on a lorry inside a tunnel in Fujian province "
     "killed at least 22 people, Chinese state media reported.",
     "Source: South China Morning Post, 7 Dec 2026", "flame"),
    ("SPORT", "Verstappen takes Abu Dhabi finale",
     "Max Verstappen pipped Oscar Piastri with a late overtake to win the "
     "final Formula One race of the year. New Zealand's women beat Australia "
     "41–10 to win the Cape Town Sevens.",
     "Source: Newstalk ZB / reports, 7 Dec 2026", "trophy"),
    ("BUSINESS", "India raises rates to 6%",
     "The Reserve Bank of India raised its repo rate by 50 basis points to "
     "6% in its latest monetary policy decision, acting to tame inflation.",
     "Source: reports, 7 Dec 2026", "bank"),
]

IN_BRIEF = [
    "Bondi: man arrested at Bondi Beach ahead of an event marking the shooting anniversary. (7 Dec 2026)",
    "Sri Lanka: 120 arrested in a crackdown on a Chinese-backed scam network. (7 Dec 2026)",
    "MH370: the search for the missing plane resumes, families say. (7 Dec 2026)",
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = 36  # margin

    # ---- masthead ----
    d.line([m, 18, W - m, 18], fill=INK, width=3)
    d.text((W // 2, 30), "THE MONDAY EDITION", font=font(SERIF_B, 58),
           fill=INK, anchor="mt")
    d.text((W // 2, 100), "WORLD NEWS IN ONE PAGE", font=font(SANS_B, 17),
           fill=RED, anchor="mt")
    d.line([m, 128, W - m, 128], fill=INK, width=2)
    d.text((m, 136), "MONDAY 7 DECEMBER 2026", font=font(SANS_B, 15), fill=INK)
    d.text((W - m, 136), "ALL STORIES DATED TODAY", font=font(SANS_B, 15),
           fill=INK, anchor="rt")
    d.line([m, 160, W - m, 160], fill=INK, width=1)

    # ---- lead story (layout flows from content, divider placed after it) ----
    ly = 172
    d.text((m, ly), "LEAD STORY  •  MIDDLE EAST", font=font(SANS_B, 15), fill=RED)
    lead_w = 600
    y = draw_text(d, m, ly + 26,
                  "U.S. probes friendly-fire theory in F-16 loss",
                  font(SERIF_B, 36), lead_w, INK, leading=42)
    y = draw_text(d, m, y + 8,
                  "Washington is investigating whether friendly fire brought "
                  "down the F-16 that crashed near the Strait of Hormuz on "
                  "Friday, U.S. officials said. Iran's Revolutionary Guard "
                  "claims it seized the drone boat that rescued the pilot.",
                  font(SERIF, 18), lead_w, INK, leading=24)
    src_y = y + 8
    d.text((m, src_y), "Source: The Wall Street Journal, Mon 7 Dec 2026",
           font=font(MONO, 13), fill=MUTED)
    lead_bottom = src_y + 16
    ill_h = lead_bottom - (ly + 26)
    lead_illustration(d, m + lead_w + 16, ly + 26, 300, ill_h)
    div_y = lead_bottom + 12
    d.line([m, div_y, W - m, div_y], fill=INK, width=2)

    # ---- story grid: 2 cols x 3 rows ----
    gy = div_y + 14
    cw, ch = (W - 2 * m - 24) // 2, 144
    for i, (kicker, head, body, src, kind) in enumerate(STORIES):
        cx = m + (i % 2) * (cw + 24)
        cy = gy + (i // 2) * (ch + 10)
        d.rectangle([cx, cy, cx + cw, cy + ch], outline=RULE, width=1)
        d.text((cx + 12, cy + 8), kicker, font=font(SANS_B, 12), fill=RED)
        icon(d, cx + cw - 60, cy + 8, kind)
        y = draw_text(d, cx + 12, cy + 28, head, font(SERIF_B, 19),
                      cw - 76, INK, leading=23)
        # body starts below the icon row so it never collides with the icon
        y = max(y, cy + 64)
        draw_text(d, cx + 12, y, body, font(SANS, 13),
                  cw - 24, BODY, leading=17)
        d.text((cx + 12, cy + ch - 20), src, font=font(MONO, 10), fill=MUTED)

    # ---- in brief strip ----
    by = gy + 3 * ch + 2 * 10 + 12
    d.line([m, by, W - m, by], fill=INK, width=2)
    d.text((m, by + 8), "IN BRIEF", font=font(SANS_B, 14), fill=RED)
    y = by + 30
    for item in IN_BRIEF:
        y = draw_text(d, m, y, "•  " + item, font(SANS, 13),
                      W - 2 * m, BODY, leading=16)
    # layout guard: the brief must end clear of the footer rule
    assert y <= H - 40, f"layout overflow: brief ends at y={y}"
    d.line([m, H - 34, W - m, H - 34], fill=INK, width=1)
    d.text((W // 2, H - 28),
           "All stories dated Monday 7 December 2026  •  Sources named on each story",
           font=font(MONO, 11), fill=MUTED, anchor="mt")

    # ---- save + gate ----
    try:
        os.makedirs("/output", exist_ok=True)
        path = OUT
    except OSError:
        path = "entry.png"
    img.save(path, "PNG", optimize=True)
    size = os.path.getsize(path)
    with Image.open(path) as check:
        check.verify()
        dims = Image.open(path).size
    ok = dims == (W, H) and dims[0] <= 1024 and dims[1] <= 1024 \
        and size <= MAX_BYTES
    print(f"wrote {path} {dims} {size} bytes — gate: "
          f"{'PASS' if ok else 'FAIL'}")
    if not ok:
        print(f"GATE FAIL: dims={dims} size={size} (max 1024x1024, "
              f"{MAX_BYTES} bytes)", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
