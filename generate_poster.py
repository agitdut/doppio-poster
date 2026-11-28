#!/usr/bin/env python3
"""Render the Doppio poster (1600x900) deterministically with Pillow only.

Everything is drawn in code from the facts in the bounty brief: no downloaded
fonts, images or assets. The official Doppio logo is rendered from the exact
SVG geometry in the brief (same circles, same positions, same colours); on
this dark background every #3B2C56 becomes #F3EEE9, as the brief instructs.
Outfit 700 is not installed on this machine and may not be fetched, so the
wordmark is set in Liberation Sans Bold, the closest local grotesque.

Layout (1600x900):
  left  - logo, eyebrow pill, headline, subhead, three fact rows, footer
  right - "After every meeting" card: summary, action items, Ask Doppio,
          plus a Bangla + English mid-sentence pill
Deterministic: fixed sizes, fixed colours, no timestamps, no randomness.
PNG output is byte-identical across runs.
"""

import hashlib
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1600, 900
SS = 2  # supersample factor; the canvas is drawn at 2x and downscaled

BG_TOP = (23, 16, 38)      # #171026
BG_BOTTOM = (33, 25, 52)   # #211934
CARD = (38, 29, 62)        # #261D3E
CARD_EDGE = (74, 58, 112)  # #4A3A70
CREAM = (243, 238, 233)    # #F3EEE9
CORAL = (240, 102, 74)     # #F0664A
PEACH = (244, 164, 126)    # #F4A47E
MUTED = (185, 174, 212)    # #B9AED4
FAINT = (139, 126, 171)    # #8B7EAB

BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
REGULAR = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

OUT = Path(__file__).resolve().parent / "poster.png"


def font(path, size):
    return ImageFont.truetype(path, int(size * SS))


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w."""
    words, lines, cur = text.split(), [], ""
    for word in words:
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


def draw_logo(target_width):
    """Render the official Doppio logo at target_width px.

    viewBox 0 0 330 100 from the brief:
      circle (42,46) r26, circle (62,58) r22 coral, same circle peach
      clipped to the first circle, wordmark "Doppio" at x=100 y=68,
      size 50, second 'p' coral. Dark-background variant: #3B2C56
      becomes #F3EEE9 everywhere.
    """
    s = target_width / 330.0
    w, h = int(330 * s), int(100 * s)
    sup = 4
    img = Image.new("RGBA", (w * sup, h * sup), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def xy(cx, cy):
        return (cx * s * sup, cy * s * sup)

    def r(radius):
        return radius * s * sup

    c1 = xy(42, 46)
    d.ellipse([c1[0] - r(26), c1[1] - r(26), c1[0] + r(26), c1[1] + r(26)],
              fill=CREAM + (255,))
    c2 = xy(62, 58)
    d.ellipse([c2[0] - r(22), c2[1] - r(22), c2[0] + r(22), c2[1] + r(22)],
              fill=CORAL + (255,))
    # Peach copy of the second circle, clipped to the first circle.
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.ellipse([c2[0] - r(22), c2[1] - r(22), c2[0] + r(22), c2[1] + r(22)],
               fill=PEACH + (255,))
    mask = Image.new("L", img.size, 0)
    dm = ImageDraw.Draw(mask)
    dm.ellipse([c1[0] - r(26), c1[1] - r(26), c1[0] + r(26), c1[1] + r(26)],
               fill=255)
    img.paste(layer, (0, 0), mask)

    # Wordmark: "Dop" cream + "p" coral + "io" cream, baseline y=68.
    size = 50 * s * sup
    fnt = ImageFont.truetype(BOLD, int(size))
    # Shrink until the wordmark fits the viewBox (x=100 .. 330).
    while d.textlength("Doppio", font=fnt) > (330 - 100 - 4) * s * sup:
        size = int(size * 0.97)
        fnt = ImageFont.truetype(BOLD, size)
    x = 100 * s * sup
    baseline = 68 * s * sup
    for chunk, colour in (("Dop", CREAM), ("p", CORAL), ("io", CREAM)):
        d.text((x, baseline), chunk, font=fnt, fill=colour + (255,),
               anchor="ls")
        x += d.textlength(chunk, font=fnt)
    return img.resize((w, h), Image.LANCZOS)


def soundwave(draw, x0, y0, heights, width, gap, colour):
    """A row of vertical bars, like a voice waveform."""
    x = x0
    for hgt in heights:
        draw.rounded_rectangle([x, y0 - hgt // 2, x + width, y0 + hgt // 2],
                               radius=width // 2, fill=colour)
        x += width + gap


def main():
    cw, ch = W * SS, H * SS
    img = Image.new("RGB", (cw, ch))
    d = ImageDraw.Draw(img, "RGBA")

    # Vertical background gradient.
    for y in range(ch):
        t = y / (ch - 1)
        d.line([(0, y), (cw, y)], fill=tuple(
            int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3)))

    # Soft coral glow, top right.
    glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    dg.ellipse([1180 * SS, -260 * SS, 1900 * SS, 420 * SS],
               fill=CORAL + (26,))
    glow = glow.filter(ImageFilter.GaussianBlur(90 * SS))
    img.paste(glow, (0, 0), glow)
    d = ImageDraw.Draw(img, "RGBA")

    # Faint waveform strip along the very bottom.
    bars = [10, 18, 26, 20, 30, 14, 26, 20, 30, 16, 24, 12, 28, 20, 30,
            16, 22, 26, 14, 30, 18, 24, 12, 28, 16, 22, 14, 26, 18, 30,
            12, 24, 16, 28, 20, 30, 14, 24, 12, 26, 18, 30, 16, 22, 12,
            28, 14, 24, 18, 30, 14, 22, 20, 26, 12, 28, 16, 24, 14, 22]
    soundwave(d, 80 * SS, 886 * SS, [b * SS for b in bars], 7 * SS, 9 * SS,
              PEACH + (38,))

    # ---- Logo, top left (exact SVG geometry, dark variant) ----
    logo = draw_logo(int(520 * SS) // SS)  # 520 px wide on the final poster
    img.paste(logo, (80 * SS, 58 * SS), logo)

    # ---- Eyebrow pill ----
    pill_font = font(BOLD, 25)
    pill_text = "MEETINGS  •  CLASSES  •  CALLS"
    pw = int(d.textlength(pill_text, font=pill_font)) + 44 * SS
    py0, py1 = 238 * SS, 282 * SS
    d.rounded_rectangle([80 * SS, py0, 80 * SS + pw, py1], radius=22 * SS,
                        outline=CORAL + (255,), width=2 * SS)
    d.text((80 * SS + 22 * SS, (py0 + py1) // 2), pill_text, font=pill_font,
           fill=PEACH + (255,), anchor="lm")

    # ---- Headline ----
    head_font = font(BOLD, 92)
    y = 318 * SS
    for line in ("AI note taker in", "60+ languages."):
        d.text((80 * SS, y), line, font=head_font, fill=CREAM + (255,))
        y += 104 * SS

    # ---- Subhead ----
    sub_font = font(REGULAR, 30)
    sub = ("Transcribed and summarised, even when speakers switch "
           "languages mid-sentence.")
    y += 14 * SS
    for line in wrap(d, sub, sub_font, 800 * SS):
        d.text((80 * SS, y), line, font=sub_font, fill=MUTED + (255,))
        y += 42 * SS

    # ---- Fact rows ----
    rows = [
        ("No bot joins", "Nothing extra joins your call."),
        ("Audio never stored", "Transcribed live as it streams."),
        ("Free: 2 hours a month", "No card required."),
    ]
    dot_r = 7 * SS
    y = 640 * SS
    lead_font = font(BOLD, 29)
    rest_font = font(REGULAR, 29)
    for lead, rest in rows:
        cy = y + 16 * SS
        d.ellipse([80 * SS, cy - dot_r, 80 * SS + 2 * dot_r, cy + dot_r],
                  fill=CORAL + (255,))
        tx = 112 * SS
        d.text((tx, y), lead, font=lead_font, fill=CREAM + (255,))
        tx += int(d.textlength(lead, font=lead_font)) + 14 * SS
        d.text((tx, y), rest, font=rest_font, fill=MUTED + (255,))
        y += 54 * SS

    # ---- Footer, left ----
    foot_font = font(BOLD, 30)
    d.text((80 * SS, 838 * SS), "heydoppio.com", font=foot_font,
           fill=CORAL + (255,))

    # ---- Right card: "After every meeting" ----
    cx0, cy0, cx1, cy1 = 940 * SS, 238 * SS, 1520 * SS, 800 * SS
    d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=28 * SS,
                        fill=CARD + (255,), outline=CARD_EDGE + (255,),
                        width=2 * SS)
    pad = 44 * SS
    tx = cx0 + pad
    ty = cy0 + 32 * SS
    title_font = font(BOLD, 36)
    d.text((tx, ty), "After every meeting", font=title_font,
           fill=CREAM + (255,))
    ty += 56 * SS
    d.line([(tx, ty), (cx1 - pad, ty)], fill=CARD_EDGE + (255,), width=2 * SS)
    ty += 24 * SS

    card_rows = [
        ("Summary", "Ready right after the meeting."),
        ("Action items", "Owners and next steps, listed."),
        ("Ask Doppio", "Answers with timestamps."),
    ]
    k_font = font(BOLD, 30)
    v_font = font(REGULAR, 27)
    for key, val in card_rows:
        d.text((tx, ty), key, font=k_font, fill=PEACH + (255,))
        ty += 40 * SS
        for line in wrap(d, val, v_font, (cx1 - pad) - tx):
            d.text((tx, ty), line, font=v_font, fill=CREAM + (255,))
            ty += 36 * SS
        ty += 16 * SS

    # Speaker-label strip: labels plus bars, no invented dialogue.
    ty += 6 * SS
    d.line([(tx, ty), (cx1 - pad, ty)], fill=CARD_EDGE + (255,), width=2 * SS)
    ty += 20 * SS
    lab_font = font(BOLD, 24)
    for label, blen in (("Speaker 1", 300), ("Speaker 2", 230)):
        d.text((tx, ty), label, font=lab_font, fill=MUTED + (255,))
        bx = tx + 150 * SS
        for i, bh in enumerate((10, 16, 12, 18, 9, 14)):
            bw = (blen // 6) * SS
            x = bx + i * (bw + 6 * SS)
            d.rounded_rectangle([x, ty + 2 * SS, x + bw, ty + 2 * SS + bh * SS],
                                radius=3 * SS, fill=CORAL + (170,))
        ty += 40 * SS

    # Language pill inside the card.
    ty += 4 * SS
    pill2_font = font(BOLD, 24)
    pill2 = "Bangla + English — even mid-sentence"
    pw2 = int(d.textlength(pill2, font=pill2_font)) + 40 * SS
    d.rounded_rectangle([tx, ty, tx + pw2, ty + 46 * SS], radius=23 * SS,
                        fill=CORAL + (255,))
    d.text((tx + 20 * SS, ty + 23 * SS), pill2, font=pill2_font,
           fill=(255, 255, 255, 255), anchor="lm")

    # ---- MCP note, bottom right ----
    mcp_font = font(REGULAR, 23)
    mcp = "MCP access for Claude, ChatGPT & Gemini on Pro and up."
    mw = int(d.textlength(mcp, font=mcp_font))
    d.text((1520 * SS - mw, 838 * SS), mcp, font=mcp_font,
           fill=FAINT + (255,))

    img = img.resize((W, H), Image.LANCZOS)
    img.save(OUT, format="PNG")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    print(f"wrote {OUT} {W}x{H} sha256={digest}")


if __name__ == "__main__":
    sys.exit(main())
