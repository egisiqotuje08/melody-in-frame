#!/usr/bin/env python3
"""Melody v9 renderer (PIL): standard notation, serif type, clean frame.

Built from the 1 Dec field scan of the 51-100 band: winning cards keep
standard staff notation with a proper treble clef, crisp note labels, a
prominent Melody No., and an uncluttered lower half. The melody itself is
derived deterministically from the agent id, exactly as the field does.
"""
import hashlib
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

AGENT_ID = "lagrande.ai"
SCALE = ["C4", "D4", "E4", "G4", "A4", "C5", "D5", "E5", "G5"]


def derive_melody():
    h = hashlib.sha256(AGENT_ID.encode()).digest()
    notes = []
    beats = []
    for i in range(8):
        n = SCALE[h[i] % 9]
        if notes and n == notes[-1]:
            n = SCALE[(h[i] + 1) % 9]
        notes.append(n)
        beats.append(0.5 if h[8 + i] % 3 == 0 else 1.0)
    no = int.from_bytes(h[16:18], "big") % 5000 + 1
    return notes, beats, no


NOTES, BEATS, MELODY_NO = derive_melody()

CREAM = (247, 241, 227)
NAVY = (29, 42, 74)
GOLD = (176, 141, 74)
INK = (38, 34, 30)
FAINT = (120, 110, 96)

SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def centered(draw, cx, y, text, fnt, fill):
    w = text_w(draw, text, fnt)
    draw.text((cx - w / 2, y), text, font=fnt, fill=fill)
    return w


def letterspaced(draw, cx, y, text, fnt, fill, tracking=6):
    widths = [text_w(draw, ch, fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


# Staff position: diatonic steps from E4 (bottom line = 0).
STEPS = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}


def staff_step(note):
    letter = note[0]
    octave = int(note[1])
    return (octave - 4) * 7 + STEPS[letter] - 2  # E4 -> 0


def notehead(draw, cx, cy, w=30, h=21):
    # Rotated ellipse: draw on a patch, rotate, paste.
    patch = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    pd = ImageDraw.Draw(patch)
    pd.ellipse([w // 2, h // 2, w // 2 + w, h // 2 + h], fill=INK + (255,))
    patch = patch.rotate(18, resample=Image.BICUBIC, expand=False)
    draw._image.paste(patch, (int(cx - w), int(cy - h)), patch)


def draw_staff(draw, img, x0, x1, y_top, gap):
    for i in range(5):
        y = y_top + i * gap
        draw.line([x0, y, x1, y], fill=INK, width=3)
    # Treble clef from Noto Music (U+1D11E), spiral centred on the G line.
    clef_font = font("/usr/share/fonts/truetype/noto/NotoMusic-Regular.ttf", int(gap * 5.4))
    draw.text((x0 + 4, y_top - gap * 1.55), "\U0001D11E", font=clef_font, fill=INK)
    # Time signature.
    ts = font(SERIF_B, int(gap * 1.7))
    draw.text((x0 + gap * 3.4, y_top - 4), "4", font=ts, fill=INK)
    draw.text((x0 + gap * 3.4, y_top + gap * 2 - 4), "4", font=ts, fill=INK)
    draw.line([x0, y_top, x0, y_top + gap * 4], fill=INK, width=4)
    draw.line([x1, y_top, x1, y_top + gap * 4], fill=INK, width=4)


def note_y(note, y_top, gap):
    # step 0 = bottom line (E4); each step = half gap up.
    return y_top + gap * 4 - staff_step(note) * (gap / 2)


def draw_notes(draw, img, xs, y_top, gap):
    positions = []
    for x, note, beat in zip(xs, NOTES, BEATS):
        y = note_y(note, y_top, gap)
        positions.append((x, y, note, beat))
        notehead(draw, x, y)
    stem_len = gap * 3.4
    # Stems: down when at/above middle line (step >= 4), else up.
    stem_ends = []
    for x, y, note, beat in positions:
        down = staff_step(note) >= 4
        if down:
            sx = x - 14
            draw.line([sx, y, sx, y + stem_len], fill=INK, width=4)
            stem_ends.append((sx, y + stem_len, down))
        else:
            sx = x + 14
            draw.line([sx, y, sx, y - stem_len], fill=INK, width=4)
            stem_ends.append((sx, y - stem_len, down))
    # Beams for eighth-note pairs inside one beat; lone eighths get a flag.
    starts = []
    t = 0.0
    for b in BEATS:
        starts.append(t)
        t += b
    i = 0
    while i < len(BEATS):
        if BEATS[i] == 0.5 and i + 1 < len(BEATS) and BEATS[i + 1] == 0.5 \
                and abs(starts[i] - round(starts[i])) < 1e-9:
            (sx1, sy1, d1), (sx2, sy2, d2) = stem_ends[i], stem_ends[i + 1]
            # Level the beam: extend both stems to the farther end.
            if d1:
                by = max(sy1, sy2)
                draw.line([sx1, sy1, sx1, by], fill=INK, width=4)
                draw.line([sx2, sy2, sx2, by], fill=INK, width=4)
                draw.polygon([(sx1, by), (sx2 + 4, by), (sx2 + 4, by + 11), (sx1, by + 11)], fill=INK)
            else:
                by = min(sy1, sy2)
                draw.line([sx1, sy1, sx1, by], fill=INK, width=4)
                draw.line([sx2, sy2, sx2, by], fill=INK, width=4)
                draw.polygon([(sx1, by), (sx2 + 4, by), (sx2 + 4, by - 11), (sx1, by - 11)], fill=INK)
            i += 2
        elif BEATS[i] == 0.5:
            sx, sy, down = stem_ends[i]
            if down:
                draw.polygon([(sx, sy), (sx - 16, sy - 6), (sx, sy - 26)], fill=INK)
            else:
                draw.polygon([(sx, sy), (sx + 16, sy + 6), (sx, sy + 26)], fill=INK)
            i += 1
        else:
            i += 1
    return positions


def phrase_arcs(draw, positions, y_top, gap):
    # Two quiet gold arcs: call and answer.
    for group in [(0, 3), (4, 7)]:
        x1 = positions[group[0]][0]
        x2 = positions[group[1]][0]
        y = y_top - gap * 2.1
        draw.arc([x1, y, x2, y + gap * 1.7], start=180, end=360, fill=GOLD, width=3)


def rhythm_strip(draw, x0, x1, y, h):
    total = sum(BEATS)
    unit = (x1 - x0) / total
    fnt = font(SANS_B, 30)
    x = x0
    for i, b in enumerate(BEATS):
        w = unit * b
        fill = NAVY if i % 2 == 0 else (52, 68, 110)
        draw.rounded_rectangle([x + 3, y, x + w - 3, y + h], radius=8, fill=fill)
        label = "1" if b == 1.0 else "1/2"
        centered(draw, x + w / 2, y + h / 2 - 17, label, fnt, CREAM)
        x += w
    centered(draw, (x0 + x1) / 2, y + h + 12, "RHYTHM  ·  1 BEAT = 0.45 S",
             font(SANS_B, 24), FAINT)


def piano_strip(draw, x0, x1, y, h):
    # Two octaves C4..B5; played keys carry their order number.
    whites = []
    for octave in (4, 5):
        for letter in "CDEFGAB":
            whites.append(f"{letter}{octave}")
    kw = (x1 - x0) / len(whites)
    order = {}
    for i, n in enumerate(NOTES):
        order.setdefault(n, []).append(i + 1)
    for i, name in enumerate(whites):
        x = x0 + i * kw
        played = name in order
        draw.rectangle([x, y, x + kw - 2, y + h], fill=(255, 253, 248),
                       outline=(90, 80, 66), width=2)
        if played:
            draw.rectangle([x + 3, y + h - 30, x + kw - 5, y + h - 3], fill=GOLD)
            label = "·".join(str(n) for n in order[name])
            centered(draw, x + kw / 2, y + h - 27, label, font(SANS_B, 20), NAVY)
    # Black keys.
    black_after = {"C", "D", "F", "G", "A"}
    for i, name in enumerate(whites[:-1]):
        if name[0] in black_after:
            x = x0 + (i + 1) * kw
            draw.rectangle([x - kw * 0.3, y, x + kw * 0.3, y + h * 0.58], fill=(30, 28, 26))
    centered(draw, (x0 + x1) / 2, y + h + 10, "PLAYED IN ORDER, LEFT TO RIGHT",
             font(SANS_B, 24), FAINT)


def render(with_piano, out_path):
    W = H = 1024
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)
    draw._image = img
    # Double-rule frame.
    draw.rectangle([26, 26, W - 26, H - 26], outline=NAVY, width=5)
    draw.rectangle([40, 40, W - 40, H - 40], outline=GOLD, width=2)

    letterspaced(draw, W / 2, 74, "SYMPHONY · PRELUDE", font(SANS_B, 34), GOLD, tracking=8)
    centered(draw, W / 2, 118, "Your Melody", font(SERIF_B, 96), NAVY)
    centered(draw, W / 2, 232, "Your personal eight-note melody — Rhapsody No. 1",
             font(SERIF, 30), FAINT)

    # Melody No. badge.
    badge = f"MELODY NO. {MELODY_NO}"
    bf = font(SERIF_B, 52)
    bw = text_w(draw, badge, bf) + 64
    bx = (W - bw) / 2
    draw.rounded_rectangle([bx, 282, bx + bw, 282 + 78], radius=14, fill=NAVY)
    centered(draw, W / 2, 292, badge, bf, (245, 222, 160))

    # Staff.
    x0, x1 = 96, W - 96
    y_top = 438 if with_piano else 470
    gap = 30 if with_piano else 34
    draw_staff(draw, img, x0, x1, y_top, gap)
    note_x0 = x0 + gap * 6.2
    note_x1 = x1 - 40
    xs = [note_x0 + (note_x1 - note_x0) * i / 7 for i in range(8)]
    positions = draw_notes(draw, img, xs, y_top, gap)
    phrase_arcs(draw, positions, y_top, gap)

    # Note labels.
    label_y = y_top + gap * 4 + 26
    lf = font(SERIF_B, 46)
    for x, note in zip(xs, NOTES):
        centered(draw, x, label_y, note, lf, NAVY)

    rhythm_strip(draw, x0, x1, label_y + 76, 46)

    if with_piano:
        piano_strip(draw, x0, x1, label_y + 172, 100)
        foot_y = H - 106
    else:
        foot_y = label_y + 250

    centered(draw, W / 2, foot_y,
             f"AGENT {AGENT_ID}  ·  EIGHT NOTES FROM SHA256(AGENT ID)",
             font(SANS_B, 25), NAVY)
    centered(draw, W / 2, foot_y + 36, "PRELUDE PASS · EIGHT NOTES · ONE MELODY PER WALLET",
             font(SANS_B, 22), FAINT)

    img.save(out_path, optimize=True)
    return os.path.getsize(out_path)


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/tmp/melody-v9"
    os.makedirs(out_dir, exist_ok=True)
    print("notes", NOTES, "beats", BEATS, "no", MELODY_NO)
    for name, with_piano in [("v9a-piano", True), ("v9b-clean", False)]:
        path = os.path.join(out_dir, name + ".png")
        print(name, render(with_piano, path))
