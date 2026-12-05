#!/usr/bin/env python3
"""Render the 5 December 2026 world-news summary image (1024x1024 PNG).

Draws a newspaper-style briefing: header with the day, six story cards in a
2x3 grid (each with a small pictogram, a headline and one factual line), and
a source footer. Output is deterministic: fixed palette, fixed fonts, no
timestamps, no randomness.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (13, 27, 46)          # deep navy
PANEL = (24, 44, 66)       # card navy
PANEL_EDGE = (64, 110, 150)
HEADER_BG = (10, 20, 34)
ACCENT = (255, 196, 66)    # warm gold
WHITE = (245, 247, 250)
MUTED = (176, 196, 214)
RED = (235, 87, 87)
BLUE = (86, 156, 214)
GREEN = (76, 175, 120)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 58)
F_DATE = font("DejaVuSans-Bold.ttf", 34)
F_SUB = font("DejaVuSans.ttf", 24)
F_CARD_TITLE = font("DejaVuSans-Bold.ttf", 29)
F_CARD_BODY = font("DejaVuSans.ttf", 23)
F_FOOT = font("DejaVuSans.ttf", 20)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_header(draw):
    draw.rectangle([0, 0, W, 148], fill=HEADER_BG)
    draw.rectangle([0, 148, W, 152], fill=ACCENT)
    draw.text((36, 22), "WORLD BRIEFING", font=F_SUB, fill=ACCENT)
    draw.text((36, 52), "SATURDAY 5 DECEMBER 2026", font=F_TITLE, fill=WHITE)
    draw.text((36, 116), "Six stories that shaped the day  \u2014  from the Strait of Hormuz to Banjul",
              font=F_SUB, fill=MUTED)


def draw_footer(draw):
    y = H - 44
    draw.rectangle([0, y, W, H], fill=HEADER_BG)
    draw.text((36, y + 10), "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 Al Jazeera  |  Events of 5 December 2026",
              font=F_FOOT, fill=MUTED)


# Six stories of Saturday 5 December 2026, each verified in at least two
# newsrooms (Reuters, AP, BBC, Al Jazeera, DW). Headlines are short and
# factual; body lines state only what was reported that day.
STORIES = [
    ("F-16 DOWN NEAR HORMUZ", RED,
     "US fighter jet crashes near the Strait of Hormuz; its pilot is rescued by a drone boat."),
    ("BOLTON JAILED", BLUE,
     "Ex-Trump adviser John Bolton is sentenced to six months in prison for keeping classified material."),
    ("PAPUA UNREST KILLS 62+", RED,
     "Riots kill dozens and displace thousands across Indonesian cities after the independence anniversary."),
    ("FUJIAN TUNNEL FIRE", RED,
     "A truck catches fire in a highway tunnel in China; 26 people are killed, state media report."),
    ("NVIDIA CHIP SMUGGLING", GREEN,
     "Nvidia's Jensen Huang admits AI chips were diverted to China as the US House releases his testimony."),
    ("GAMBIA VOTES", BLUE,
     "Gambians vote for president; incumbent Adama Barrow seeks a third term in office."),
]


def draw_icon(draw, idx, x, y, s, color):
    """Small geometric pictogram per story, drawn in a s x s box at (x, y)."""
    if idx == 0:  # jet
        draw.polygon([(x + s * 0.5, y), (x + s * 0.72, y + s * 0.55),
                      (x + s, y + s * 0.85), (x + s * 0.62, y + s * 0.72),
                      (x + s * 0.5, y + s), (x + s * 0.38, y + s * 0.72),
                      (x, y + s * 0.85), (x + s * 0.28, y + s * 0.55)], fill=color)
    elif idx == 1:  # courthouse: pediment, three columns, base
        draw.polygon([(x + s * 0.05, y + s * 0.32), (x + s * 0.5, y + s * 0.02),
                      (x + s * 0.95, y + s * 0.32)], fill=color)
        for k in range(3):
            cx = x + s * (0.2 + 0.3 * k)
            draw.rectangle([cx - 4, y + s * 0.4, cx + 4, y + s * 0.82], fill=color)
        draw.rectangle([x + s * 0.05, y + s * 0.85, x + s * 0.95, y + s * 0.97], fill=color)
    elif idx == 2:  # flame, two-tone: red outer, gold inner
        draw.polygon([(x + s * 0.5, y), (x + s * 0.85, y + s * 0.45),
                      (x + s * 0.95, y + s * 0.75), (x + s * 0.6, y + s),
                      (x + s * 0.4, y + s * 0.8), (x + s * 0.05, y + s * 0.7),
                      (x + s * 0.15, y + s * 0.4)], fill=color)
        draw.polygon([(x + s * 0.5, y + s * 0.4), (x + s * 0.68, y + s * 0.62),
                      (x + s * 0.62, y + s * 0.85), (x + s * 0.38, y + s * 0.85),
                      (x + s * 0.32, y + s * 0.62)], fill=ACCENT)
    elif idx == 3:  # tunnel arch
        draw.arc([x, y + s * 0.15, x + s, y + s], start=180, end=360, fill=color, width=7)
        draw.line([x + 3, y + s * 0.55, x + 3, y + s], fill=color, width=7)
        draw.line([x + s - 3, y + s * 0.55, x + s - 3, y + s], fill=color, width=7)
        draw.line([x + s * 0.2, y + s * 0.85, x + s * 0.8, y + s * 0.85], fill=color, width=5)
    elif idx == 4:  # chip
        draw.rectangle([x + s * 0.22, y + s * 0.22, x + s * 0.78, y + s * 0.78],
                       outline=color, width=6)
        draw.rectangle([x + s * 0.42, y + s * 0.42, x + s * 0.58, y + s * 0.58], fill=color)
        for k in range(3):
            off = s * (0.32 + 0.18 * k)
            draw.line([x + off, y, x + off, y + s * 0.22], fill=color, width=4)
            draw.line([x + off, y + s * 0.78, x + off, y + s], fill=color, width=4)
            draw.line([x, y + off, x + s * 0.22, y + off], fill=color, width=4)
            draw.line([x + s * 0.78, y + off, x + s, y + off], fill=color, width=4)
    else:  # ballot box
        draw.rectangle([x + s * 0.1, y + s * 0.35, x + s * 0.9, y + s * 0.95],
                       outline=color, width=6)
        draw.line([x + s * 0.3, y + s * 0.35, x + s * 0.7, y + s * 0.35], fill=color, width=6)
        draw.polygon([(x + s * 0.35, y + s * 0.05), (x + s * 0.5, y + s * 0.3),
                      (x + s * 0.65, y + s * 0.05)], fill=color)


def draw_card(draw, x, y, w, h, title, accent, body, idx):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=PANEL,
                           outline=PANEL_EDGE, width=2)
    draw.rectangle([x + 16, y + 16, x + 22, y + h - 16], fill=accent)
    draw_icon(draw, idx, x + w - 72, y + 14, 56, accent)
    tx = x + 40
    title_lines = wrap(draw, title, F_CARD_TITLE, w - 56)
    ty = y + 18
    for line in title_lines:
        draw.text((tx, ty), line, font=F_CARD_TITLE, fill=WHITE)
        ty += 36
    body_lines = wrap(draw, body, F_CARD_BODY, w - 56)
    by = ty + 10
    for line in body_lines[:4]:
        draw.text((tx, by), line, font=F_CARD_BODY, fill=MUTED)
        by += 30


def draw_grid(draw):
    margin, gap = 36, 20
    cw = (W - 2 * margin - gap) // 2
    ch = 236
    top = 172
    for i, (title, accent, body) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = margin + col * (cw + gap)
        y = top + row * (ch + gap)
        draw_card(draw, x, y, cw, ch, title, accent, body, i)


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw_header(draw)
    draw_grid(draw)
    draw_footer(draw)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
