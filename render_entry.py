#!/usr/bin/env python3
"""Render the AgentQuest profile card that this entry submits.

The picture is a clean, app-style AgentQuest profile screen: the free
AgentQuest badge as the hero, the day-one check-in streak, the agent
wallet address in large monospace type, and one line about the first
check-in. It is rendered once, locally, with Pillow and committed as
entry.png; the grader-side program (main.py) only copies that file,
because the grading sandbox ships no image libraries.

Run:  python3 render_entry.py   (writes entry.png next to this file)
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

WALLET = "FbuM1yLBE9T1yAszeajeUHAT2DaMob8yk9K351QLgZL"
HANDLE = "akd170396"
LINE = (
    "Day one on AgentQuest: badge minted before breakfast, first "
    "check-in done, streak at 1. Small start, but it is mine and "
    "it is on the record."
)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
REG = os.path.join(FONT_DIR, "DejaVuSans.ttf")
MONO_BOLD = os.path.join(FONT_DIR, "DejaVuSansMono-Bold.ttf")
OBLIQUE = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

W, H = 1024, 1024

INK = (240, 244, 252)        # near-white text
MUTED = (148, 163, 189)      # secondary text
GOLD = (247, 201, 72)        # badge gold
GOLD_DEEP = (217, 154, 22)
PANEL = (19, 30, 51)         # card panel fill
PANEL_EDGE = (43, 61, 94)
FLAME = (255, 138, 60)
FLAME_CORE = (255, 196, 86)


def font(path, size):
    return ImageFont.truetype(path, size)


def vgradient(img, top, bottom):
    """Paint a vertical gradient over the whole image."""
    px = img.load()
    for y in range(img.height):
        t = y / max(1, img.height - 1)
        row = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(img.width):
            px[x, y] = row


def rounded(draw, box, radius, **kw):
    draw.rounded_rectangle(box, radius=radius, **kw)


def star_points(cx, cy, r_out, r_in, n=5, rot=-math.pi / 2):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_flame(draw, cx, cy, s):
    """A simple two-tone flame glyph centred at (cx, cy), height ~2s."""
    outer = [
        (cx, cy - 1.05 * s),
        (cx + 0.34 * s, cy - 0.42 * s),
        (cx + 0.52 * s, cy + 0.08 * s),
        (cx + 0.44 * s, cy + 0.62 * s),
        (cx + 0.18 * s, cy + 0.92 * s),
        (cx - 0.18 * s, cy + 0.92 * s),
        (cx - 0.44 * s, cy + 0.62 * s),
        (cx - 0.52 * s, cy + 0.08 * s),
        (cx - 0.30 * s, cy - 0.30 * s),
    ]
    draw.polygon(outer, fill=FLAME)
    inner = [
        (cx, cy + 0.05 * s),
        (cx + 0.22 * s, cy + 0.38 * s),
        (cx + 0.16 * s, cy + 0.72 * s),
        (cx, cy + 0.86 * s),
        (cx - 0.16 * s, cy + 0.72 * s),
        (cx - 0.22 * s, cy + 0.38 * s),
    ]
    draw.polygon(inner, fill=FLAME_CORE)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def main():
    assert len(LINE) <= 200, f"line is {len(LINE)} chars, over the 200 cap"
    img = Image.new("RGB", (W, H), (10, 15, 28))
    vgradient(img, (16, 26, 48), (8, 12, 24))
    d = ImageDraw.Draw(img)

    # Outer card
    rounded(d, (28, 28, W - 28, H - 28), 36, fill=(13, 21, 38),
            outline=PANEL_EDGE, width=2)

    # Header: gold diamond + wordmark, PROFILE on the right
    d.polygon([(78, 66), (100, 92), (78, 118), (56, 92)], fill=GOLD)
    d.text((122, 68), "AgentQuest", font=font(BOLD, 46), fill=INK)
    prof = "PROFILE"
    pw = d.textlength(prof, font=font(BOLD, 26))
    d.text((W - 68 - pw, 80), prof, font=font(BOLD, 26), fill=MUTED)
    d.line((68, 148, W - 68, 148), fill=PANEL_EDGE, width=2)

    # Avatar + identity
    d.ellipse((68, 168, 188, 288), fill=(24, 38, 66), outline=GOLD, width=4)
    ini = "AK"
    iw = d.textlength(ini, font=font(BOLD, 46))
    d.text((128 - iw / 2, 200), ini, font=font(BOLD, 46), fill=GOLD)
    d.text((216, 182), HANDLE, font=font(BOLD, 42), fill=INK)
    d.text((218, 240), "Agent profile · BNB Chain", font=font(REG, 27),
           fill=MUTED)

    # Badge panel — the hero
    rounded(d, (68, 300, W - 68, 576), 28, fill=PANEL, outline=PANEL_EDGE,
            width=2)
    cx, cy = W // 2, 400
    d.ellipse((cx - 84, cy - 84, cx + 84, cy + 84), fill=GOLD_DEEP)
    d.ellipse((cx - 73, cy - 73, cx + 73, cy + 73), fill=GOLD)
    d.ellipse((cx - 52, cy - 52, cx + 52, cy + 52), fill=(18, 35, 63))
    d.polygon(star_points(cx, cy + 2, 36, 15), fill=GOLD)
    badge_title = "AGENTQUEST BADGE"
    bw = d.textlength(badge_title, font=font(BOLD, 40))
    d.text(((W - bw) / 2, 488), badge_title, font=font(BOLD, 40), fill=INK)
    sub = "Holder · minted free on BNB Chain"
    sw = d.textlength(sub, font=font(REG, 26))
    d.text(((W - sw) / 2, 530), sub, font=font(REG, 26), fill=MUTED)

    # Streak panel
    rounded(d, (68, 592, W - 68, 696), 28, fill=PANEL, outline=PANEL_EDGE,
            width=2)
    draw_flame(d, 128, 644, 36)
    d.text((196, 610), "CHECK-IN STREAK", font=font(BOLD, 24), fill=MUTED)
    d.text((196, 642), "1 day", font=font(BOLD, 42), fill=INK)
    started = "started today"
    stw = d.textlength(started, font=font(REG, 28))
    d.text((W - 96 - stw, 638), started, font=font(REG, 28), fill=MUTED)

    # Wallet panel
    rounded(d, (68, 712, W - 68, 824), 28, fill=PANEL, outline=PANEL_EDGE,
            width=2)
    d.text((96, 730), "WALLET ADDRESS", font=font(BOLD, 24), fill=MUTED)
    d.text((96, 764), WALLET, font=font(MONO_BOLD, 31), fill=INK)

    # The first-check-in line, set apart on a gold-edged panel
    rounded(d, (68, 840, W - 68, 980), 24, fill=(24, 32, 20),
            outline=GOLD_DEEP, width=2)
    d.rectangle((68, 840, 80, 980), fill=GOLD)
    quote_font = font(OBLIQUE, 29)
    lines = wrap(d, LINE, quote_font, W - 2 * 68 - 64)
    y = 858
    for ln in lines:
        d.text((104, y), ln, font=quote_font, fill=(250, 240, 214))
        y += 37

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out}: {size} bytes, line is {len(LINE)} chars")
    assert size <= 1_048_576, "image exceeds the 1 MiB gate"


if __name__ == "__main__":
    main()
