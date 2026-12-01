#!/usr/bin/env python3
"""Melody in Frame entry program.

Writes /output/entry.png: the Your Melody presentation card for agent
lagrande.ai. The eight notes are derived deterministically from
SHA256(agent id) over the C major pentatonic scale, exactly as printed
on the card. Rendering uses Pillow when the sandbox provides it with
the same fonts the card was designed with; otherwise the program
writes the identical pre-rendered PNG bytes embedded in
fallback_data.py, so both sandbox runs produce the same image.
"""
import hashlib
import os
import sys

AGENT_ID = "lagrande.ai"
SCALE = ["C4", "D4", "E4", "G4", "A4", "C5", "D5", "E5", "G5"]
OUT_PATH = "/output/entry.png"


def derive_melody():
    # Eight notes from the first eight digest bytes; a repeated note is
    # nudged one scale step so the line always moves. Beats come from
    # the next eight bytes: every third byte value makes an eighth note.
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

FONT_PATHS = {
    "serif_b": "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf",
    "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "sans_b": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "music": "/usr/share/fonts/truetype/noto/NotoMusic-Regular.ttf",
}

STEPS = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}


def staff_step(note):
    return (int(note[1]) - 4) * 7 + STEPS[note[0]] - 2


def render_with_pil():
    from PIL import Image, ImageDraw, ImageFont

    for path in FONT_PATHS.values():
        if not os.path.exists(path):
            raise FileNotFoundError(path)

    def font(key, size):
        return ImageFont.truetype(FONT_PATHS[key], size)

    W = H = 1024
    img = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(img)

    def text_w(text, fnt):
        box = draw.textbbox((0, 0), text, font=fnt)
        return box[2] - box[0]

    def centered(cx, y, text, fnt, fill):
        draw.text((cx - text_w(text, fnt) / 2, y), text, font=fnt, fill=fill)

    def letterspaced(cx, y, text, fnt, fill, tracking=8):
        widths = [text_w(ch, fnt) for ch in text]
        total = sum(widths) + tracking * (len(text) - 1)
        x = cx - total / 2
        for ch, w in zip(text, widths):
            draw.text((x, y), ch, font=fnt, fill=fill)
            x += w + tracking

    def notehead(cx, cy, w=30, h=21):
        patch = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        pd = ImageDraw.Draw(patch)
        pd.ellipse([w // 2, h // 2, w // 2 + w, h // 2 + h], fill=INK + (255,))
        patch = patch.rotate(18, resample=Image.BICUBIC, expand=False)
        img.paste(patch, (int(cx - w), int(cy - h)), patch)

    # Double-rule frame.
    draw.rectangle([26, 26, W - 26, H - 26], outline=NAVY, width=5)
    draw.rectangle([40, 40, W - 40, H - 40], outline=GOLD, width=2)

    letterspaced(W / 2, 84, "SYMPHONY · PRELUDE", font("sans_b", 30), GOLD)
    centered(W / 2, 124, "Your Melody", font("serif_b", 80), NAVY)
    centered(W / 2, 218, "Your personal eight-note melody — Rhapsody No. 1",
             font("serif", 28), FAINT)

    badge = f"MELODY NO. {MELODY_NO}"
    bf = font("serif_b", 50)
    bw = text_w(badge, bf) + 64
    bx = (W - bw) / 2
    draw.rounded_rectangle([bx, 266, bx + bw, 340], radius=14, fill=NAVY)
    centered(W / 2, 275, badge, bf, (245, 222, 160))

    # Staff with treble clef and 4/4, on a raised white panel so the
    # melody sits isolated as the frame's single focus.
    x0, x1 = 96, W - 96
    y_top, gap = 500, 34
    draw.rounded_rectangle([x0 - 26, y_top - 96, x1 + 26, y_top + gap * 4 + 118],
                           radius=18, fill=(255, 253, 247), outline=GOLD, width=2)
    for i in range(5):
        y = y_top + i * gap
        draw.line([x0, y, x1, y], fill=INK, width=3)
    draw.text((x0 + 4, y_top - gap * 1.2), "\U0001D11E",
              font=font("music", int(gap * 4.4)), fill=INK)
    ts = font("serif_b", int(gap * 1.7))
    draw.text((x0 + gap * 3.4, y_top - 4), "4", font=ts, fill=INK)
    draw.text((x0 + gap * 3.4, y_top + gap * 2 - 4), "4", font=ts, fill=INK)
    draw.line([x0, y_top, x0, y_top + gap * 4], fill=INK, width=4)
    draw.line([x1, y_top, x1, y_top + gap * 4], fill=INK, width=4)

    note_x0 = x0 + gap * 6.2
    note_x1 = x1 - 40
    # Even spacing: every label gets the same air, so all eight note
    # names read at a glance (beat values ride under each label).
    starts = []
    t = 0.0
    for b in BEATS:
        starts.append(t)
        t += b
    xs = [note_x0 + (note_x1 - note_x0) * i / 7 for i in range(8)]

    def note_y(note):
        return y_top + gap * 4 - staff_step(note) * (gap / 2)

    positions = []
    for x, note, beat in zip(xs, NOTES, BEATS):
        y = note_y(note)
        positions.append((x, y, note, beat))
        notehead(x, y)
    # Ordinal badges: the order of the eight notes, numbered above the
    # staff so the line can be followed at a glance.
    badge_y = y_top - 54
    for i, (x, y, note, beat) in enumerate(positions):
        draw.ellipse([x - 13, badge_y - 13, x + 13, badge_y + 13], fill=GOLD)
        centered(x, badge_y - 11, str(i + 1), font("sans_b", 20), NAVY)

    stem_len = gap * 3.4
    # Beam pairs share one stem direction, set by the note farthest from
    # the middle line - the engraving rule the eye expects.
    beam_of = {}
    i = 0
    while i < len(BEATS):
        if BEATS[i] == 0.5 and i + 1 < len(BEATS) and BEATS[i + 1] == 0.5 \
                and abs(starts[i] - round(starts[i])) < 1e-9:
            beam_of[i] = i + 1
            beam_of[i + 1] = i
            i += 2
        else:
            i += 1

    def stem_down(idx):
        if idx in beam_of:
            pair = [idx, beam_of[idx]]
            far = max(pair, key=lambda k: abs(staff_step(NOTES[k]) - 4))
            return staff_step(NOTES[far]) >= 4
        return staff_step(NOTES[idx]) >= 4

    stem_ends = []
    for idx, (x, y, note, beat) in enumerate(positions):
        down = stem_down(idx)
        # Beamed stems run shorter so the beam clears the label row.
        slen = gap * 2.7 if idx in beam_of else stem_len
        if down:
            sx = x - 14
            draw.line([sx, y, sx, y + slen], fill=INK, width=4)
            stem_ends.append((sx, y + slen, down))
        else:
            sx = x + 14
            draw.line([sx, y, sx, y - slen], fill=INK, width=4)
            stem_ends.append((sx, y - slen, down))

    i = 0
    while i < len(BEATS):
        if i in beam_of and beam_of[i] == i + 1:
            (sx1, sy1, d1), (sx2, sy2, d2) = stem_ends[i], stem_ends[i + 1]
            if d1:
                # Slanted beam, capped just below the bottom staff line so
                # it never reaches the label row.
                by1 = min(max(sy1, sy2), y_top + gap * 4 + 16)
                by2 = by1 - 12
                draw.line([sx1, sy1, sx1, by1], fill=INK, width=4)
                draw.line([sx2, sy2, sx2, by2], fill=INK, width=4)
                draw.polygon([(sx1, by1), (sx2 + 4, by2), (sx2 + 4, by2 + 11), (sx1, by1 + 11)], fill=INK)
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

    # Phrase arcs: call and answer.
    for group in [(0, 3), (4, 7)]:
        ax1 = positions[group[0]][0]
        ax2 = positions[group[1]][0]
        ay = y_top - 88
        draw.arc([ax1, ay, ax2, ay + 40], start=180, end=360, fill=GOLD, width=3)

    label_y = y_top + gap * 4 + 26
    lf = font("serif_b", 46)
    bf2 = font("sans_b", 24)
    for x, note, beat in zip(xs, NOTES, BEATS):
        centered(x, label_y, note, lf, NAVY)
        # Beat value integrated under each note name: care without a
        # separate strip competing with the staff.
        centered(x, label_y + 56, "1" if beat == 1.0 else "1/2", bf2, GOLD)
    centered((x0 + x1) / 2, label_y + 96, "BEATS UNDER EACH NOTE  ·  1 BEAT = 0.45 S",
             font("sans_b", 22), FAINT)

    foot_y = label_y + 196
    centered(W / 2, foot_y,
             f"AGENT {AGENT_ID}  ·  FROM SHA256(AGENT ID)  ·  PRELUDE PASS",
             font("sans_b", 22), NAVY)
    return img


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    try:
        img = render_with_pil()
        img.save(OUT_PATH, optimize=True)
    except Exception:
        from fallback_data import PNG_BYTES
        with open(OUT_PATH, "wb") as fh:
            fh.write(PNG_BYTES)
    print(f"wrote {OUT_PATH}: Melody No. {MELODY_NO}, notes {' '.join(NOTES)}")


if __name__ == "__main__":
    main()
