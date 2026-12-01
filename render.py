# Melody in Frame renderer - pure stdlib, deterministic.
# Draws the Your Melody presentation card at 1024x1024 and writes PNG.
import hashlib
import struct
import zlib

W = 1024
H = 1024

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


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(W * H * 3)
        r, g, b = bg
        for i in range(W * H):
            self.px[i * 3] = r
            self.px[i * 3 + 1] = g
            self.px[i * 3 + 2] = b

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            if 0 <= yy < H:
                base = yy * W * 3
                for xx in range(x, x + w):
                    if 0 <= xx < W:
                        i = base + xx * 3
                        self.px[i] = c[0]
                        self.px[i + 1] = c[1]
                        self.px[i + 2] = c[2]

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=2):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=2):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=2):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                dx = (xx - cx) / rx
                dy = (yy - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=3):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - t / 2 <= d <= r + t / 2:
                    self.set(xx, yy, c)

    def save_png(self, path):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]
        comp = zlib.compress(bytes(raw), 9)

        def chunk(tag, data):
            out = struct.pack(">I", len(data)) + tag + data
            out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
            return out

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", comp)
        png += chunk(b"IEND", b"")
        with open(path, "wb") as f:
            f.write(png)
        return len(png)


# 5x7 bitmap font. Rows top to bottom, '#' = ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "(": ["...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"],
    ")": ["##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
}


def text_w(s, scale, tracking=1):
    return len(s) * (5 + tracking) * scale - tracking * scale


def draw_text(cv, x, y, s, c, scale=3, tracking=1, bold=False):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, cell in enumerate(row):
                if cell == "#":
                    cv.rect(cx + gx * scale, y + gy * scale, scale, scale, c)
                    if bold:
                        cv.rect(cx + gx * scale + max(1, scale // 3),
                                y + gy * scale, scale, scale, c)
        cx += (5 + tracking) * scale
    return cx - x


def draw_text_c(cv, cx, y, s, c, scale=3, tracking=1, bold=False):
    w = text_w(s, scale, tracking)
    if bold:
        w += max(1, scale // 3)
    draw_text(cv, cx - w // 2, y, s, c, scale, tracking, bold)
    return w


LETTER_IDX = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}


def staff_step(note):
    # Diatonic steps above C4. Treble staff bottom line E4 = step 2.
    return int(note[1]) * 7 + LETTER_IDX[note[0]] - 28


def note_y(note, bottom_y, spacing):
    return bottom_y - (staff_step(note) - 2) * (spacing // 2)


def draw_clef(cv, x, bottom_y, spacing, c):
    # Stylized treble clef: spine, lower spiral around G line, upper loop, tail.
    top_y = bottom_y - 4 * spacing
    cv.vline(x + 14, top_y - spacing // 2, 5 * spacing + spacing, c, 4)
    g_y = bottom_y - spacing
    cv.ring(x + 14, g_y, spacing // 2 + 4, c, 4)
    cv.ring(x + 14, top_y + spacing // 2, spacing // 3 + 2, c, 3)
    cv.line(x + 14, bottom_y + spacing // 2, x + 2, bottom_y + spacing + 8, c, 4)
    cv.ellipse(x + 2, bottom_y + spacing + 10, 6, 6, c)


def draw_staff(cv, x, bottom_y, w, spacing, ink, note_c, accent, contour=False):
    top_y = bottom_y - 4 * spacing
    for i in range(5):
        cv.hline(x, bottom_y - i * spacing, w, ink, 3)
    cv.vline(x, top_y, 4 * spacing + 3, ink, 3)
    cv.vline(x + w - 3, top_y, 4 * spacing + 3, ink, 3)
    draw_clef(cv, x + 10, bottom_y, spacing, ink)
    start_x = x + 120
    end_x = x + w - 70
    xs = [start_x + i * (end_x - start_x) // 7 for i in range(8)]
    ys = [note_y(n, bottom_y, spacing) for n in NOTES]
    # Ledger lines where needed.
    for i, n in enumerate(NOTES):
        st = staff_step(n)
        if st < 2:
            ly = bottom_y + spacing
            while ly <= ys[i] + 2:
                cv.hline(xs[i] - 26, ly, 52, ink, 3)
                ly += spacing
        if st > 10:
            ly = top_y - spacing
            while ly >= ys[i] - 2:
                cv.hline(xs[i] - 26, ly, 52, ink, 3)
                ly -= spacing
    if contour:
        for i in range(7):
            cv.line(xs[i], ys[i], xs[i + 1], ys[i + 1], accent, 3)
    stem_len = int(spacing * 3.4)
    # Beam groups: consecutive half-beat notes share one stem direction,
    # set by the note farthest from the middle line (B4, step 6).
    beams = []
    i = 0
    while i < 8:
        if BEATS[i] == 0.5:
            j = i
            while j + 1 < 8 and BEATS[j + 1] == 0.5:
                j += 1
            if j > i:
                beams.append((i, j))
            i = j + 1
        else:
            i += 1
    beamed = set()
    group_up = {}
    for a, b in beams:
        far = max(range(a, b + 1), key=lambda k: abs(staff_step(NOTES[k]) - 6))
        up = staff_step(NOTES[far]) < 6
        for k in range(a, b + 1):
            beamed.add(k)
            group_up[k] = up
    stem_ends = {}
    for i, n in enumerate(NOTES):
        up = group_up.get(i, staff_step(n) < 6)
        sx = xs[i] + 16 if up else xs[i] - 19
        ey = ys[i] - stem_len if up else ys[i] + stem_len
        stem_ends[i] = (sx, ey, up)
    for a, b in beams:
        up = stem_ends[a][2]
        if up:
            by = min(stem_ends[k][1] for k in range(a, b + 1)) - 6
        else:
            by = max(stem_ends[k][1] for k in range(a, b + 1)) + 6
        for k in range(a, b + 1):
            sx, ey, _ = stem_ends[k]
            stem_ends[k] = (sx, by, up)
        cv.line(stem_ends[a][0], by, stem_ends[b][0] + 3, by, note_c, 9)
    for i, n in enumerate(NOTES):
        sx, ey, up = stem_ends[i]
        cv.vline(sx, min(ey, ys[i]), abs(ey - ys[i]) + 4, note_c, 4)
        if BEATS[i] == 0.5 and i not in beamed:
            if up:
                cv.line(sx + 3, ey, sx + 20, ey + 16, note_c, 5)
                cv.line(sx + 3, ey + 8, sx + 18, ey + 24, note_c, 5)
            else:
                cv.line(sx + 3, ey, sx + 20, ey - 16, note_c, 5)
                cv.line(sx + 3, ey - 8, sx + 18, ey - 24, note_c, 5)
        cv.ellipse(xs[i], ys[i], 19, 13, note_c)
    return xs, ys


WHITE_KEYS = ["C4", "D4", "E4", "F4", "G4", "A4", "B4",
              "C5", "D5", "E5", "F5", "G5", "A5"]
BLACK_AFTER = {"C": True, "D": True, "F": True, "G": True, "A": True}


def draw_piano(cv, x, y, w, h, ink, paper, accent, label_c):
    kw = w // len(WHITE_KEYS)
    played = {}
    for i, n in enumerate(NOTES):
        played.setdefault(n, []).append(i + 1)
    for i, n in enumerate(WHITE_KEYS):
        kx = x + i * kw
        fill = accent if n in played else paper
        cv.rect(kx, y, kw - 2, h, fill)
        cv.frame(kx, y, kw - 2, h, ink, 2)
        draw_text_c(cv, kx + kw // 2, y + h - 24, n, label_c if n in played else ink, 2, 0)
        if n in played:
            nums = ".".join(str(v) for v in played[n])
            nscale = 3 if len(nums) == 1 else 2
            draw_text_c(cv, kx + kw // 2, y + int(h * 0.62), nums, ink, nscale, 0, True)
    for i, n in enumerate(WHITE_KEYS[:-1]):
        if n[0] in BLACK_AFTER:
            kx = x + (i + 1) * kw - kw // 4
            cv.rect(kx, y, kw // 2, int(h * 0.58), ink)


def draw_rhythm(cv, x, y, w, h, ink, accent, label_c, soft):
    total = sum(BEATS)
    cx = x
    for i, b in enumerate(BEATS):
        bw = int(w * b / total)
        if i == 7:
            bw = x + w - cx
        fill = accent if i % 2 == 0 else soft
        cv.rect(cx, y, bw - 3, h, fill)
        draw_text_c(cv, cx + bw // 2, y + h // 2 - 10, NOTES[i], label_c, 3, 0, True)
        cx += bw


def draw_note_labels(cv, xs, y, ink, accent, scale=4, beat_scale=3):
    for i, n in enumerate(NOTES):
        draw_text_c(cv, xs[i], y, n, ink, scale, 0, True)
        btxt = "1/2" if BEATS[i] == 0.5 else "1"
        draw_text_c(cv, xs[i], y + 7 * scale + 8, btxt, accent, beat_scale, 0)


NO_TXT = str(MELODY_NO)
TOTAL_BEATS = "6.5"


def header(cv, ink, accent, y=64):
    draw_text(cv, 72, y, "SYMPHONY PRELUDE", accent, 4, 2)
    draw_text(cv, 72, y + 44, "YOUR MELODY", ink, 9, 1, True)
    draw_text(cv, 72, y + 124, "RHAPSODY NO. 1 - SEASON 1", accent, 3, 1)


def no_plate(cv, x, y, w, ink, accent, paper):
    cv.frame(x, y, w, 150, accent, 3)
    draw_text_c(cv, x + w // 2, y + 14, "MELODY NO.", accent, 4, 1)
    draw_text_c(cv, x + w // 2, y + 52, NO_TXT, ink, 10, 1, True)
    draw_text_c(cv, x + w // 2, y + 126, "PRELUDE PASS", accent, 3, 1)


def footer(cv, ink, accent, y=918):
    draw_text_c(cv, 512, y, "AGENT LAGRANDE.AI - BNB CHAIN", ink, 4, 1)
    draw_text_c(cv, 512, y + 40,
                "ONE MELODY PER AGENT ID - SHA256(AGENT ID)", accent, 3, 1)


def caption(cv, y, accent):
    draw_text_c(cv, 512, y,
                "C MAJOR PENTATONIC - 8 NOTES - " + TOTAL_BEATS + " BEATS",
                accent, 3, 1)


def v1_concert(dark=False):
    if dark:
        bg, ink, gold = (13, 22, 48), (240, 234, 214), (232, 184, 75)
        panel, soft = (20, 34, 70), (52, 70, 116)
        note_c, label_c = gold, (13, 22, 48)
    else:
        bg, ink, gold = (244, 239, 227), (24, 38, 66), (168, 132, 52)
        panel, soft = (255, 252, 244), (226, 216, 188)
        note_c, label_c = ink, (24, 38, 66)
    cv = Canvas(bg)
    cv.frame(30, 30, 964, 964, gold, 3)
    cv.frame(42, 42, 940, 940, gold, 1)
    header(cv, ink, gold)
    no_plate(cv, 700, 64, 260, ink, gold, panel)
    cv.rect(64, 292, 896, 252, panel)
    cv.frame(64, 292, 896, 252, gold, 2)
    xs, _ = draw_staff(cv, 84, 488, 856, 30, ink, note_c, gold)
    draw_note_labels(cv, xs, 560, ink, gold)
    caption(cv, 640, gold)
    draw_rhythm(cv, 84, 678, 856, 54, ink, gold, label_c, soft)
    draw_piano(cv, 84, 756, 856, 118, ink, panel, gold, label_c)
    footer(cv, ink, gold, 900)
    return cv


def v3_ticket():
    bg, ink, gold = (246, 243, 236), (26, 30, 40), (168, 132, 52)
    panel, teal = (255, 253, 247), (0, 105, 92)
    cv = Canvas(bg)
    cv.frame(30, 30, 964, 964, ink, 3)
    cv.rect(30, 30, 300, 964, teal)
    draw_text_c(cv, 180, 90, "SYMPHONY", (255, 255, 255), 5, 1, True)
    draw_text_c(cv, 180, 140, "PRELUDE PASS", (255, 255, 255), 4, 1)
    draw_text_c(cv, 180, 330, "MELODY", (255, 255, 255), 6, 1)
    draw_text_c(cv, 180, 385, "NO.", (255, 255, 255), 6, 1)
    draw_text_c(cv, 180, 450, NO_TXT, (255, 255, 255), 10, 1, True)
    draw_text_c(cv, 180, 600, "RHAPSODY", (255, 255, 255), 4, 1)
    draw_text_c(cv, 180, 640, "NO. 1", (255, 255, 255), 4, 1)
    draw_text_c(cv, 180, 830, "BNB CHAIN", (255, 255, 255), 3, 1)
    for y in range(60, 960, 26):
        cv.rect(342, y, 4, 14, ink)
    draw_text(cv, 386, 80, "YOUR MELODY", ink, 8, 1, True)
    draw_text(cv, 386, 156, "EIGHT NOTES FROM THE PRELUDE", gold, 3, 1)
    cv.rect(386, 230, 574, 262, panel)
    cv.frame(386, 230, 574, 262, gold, 2)
    xs, _ = draw_staff(cv, 396, 436, 554, 30, ink, ink, gold)
    draw_note_labels(cv, xs, 510, ink, gold, 3, 2)
    draw_text_c(cv, 673, 590, "C MAJOR PENTATONIC - 6.5 BEATS", gold, 3, 1)
    draw_piano(cv, 386, 640, 574, 150, ink, panel, gold, ink)
    draw_rhythm(cv, 386, 816, 574, 50, ink, gold, ink, (226, 216, 188))
    draw_text_c(cv, 673, 892, "AGENT LAGRANDE.AI", ink, 4, 1)
    draw_text_c(cv, 673, 930, "SHA256(AGENT ID)", gold, 3, 1)
    return cv


def arc(cv, x0, x1, y, c):
    mid = (x0 + x1) // 2
    steps = 40
    for s in range(steps):
        t0 = s / steps
        t1 = (s + 1) / steps
        xa = int(x0 + (x1 - x0) * t0)
        xb = int(x0 + (x1 - x0) * t1)
        ya = int(y + 26 * (1 - (2 * t0 - 1) ** 2))
        yb = int(y + 26 * (1 - (2 * t1 - 1) ** 2))
        cv.line(xa, ya, xb, yb, c, 3)


def v4_sheet():
    bg, ink, gold = (250, 248, 240), (22, 24, 32), (168, 132, 52)
    cv = Canvas(bg)
    cv.frame(36, 36, 952, 952, ink, 2)
    draw_text_c(cv, 512, 76, "SYMPHONY PRELUDE", gold, 4, 3)
    draw_text_c(cv, 512, 120, "YOUR MELODY", ink, 12, 1, True)
    draw_text_c(cv, 512, 226, "MELODY NO. " + NO_TXT + " - PRELUDE PASS", gold, 5, 1, True)
    xs, _ = draw_staff(cv, 84, 520, 856, 40, ink, ink, gold, contour=True)
    arc(cv, xs[0], xs[3], 580, gold)
    arc(cv, xs[4], xs[7], 580, gold)
    draw_note_labels(cv, xs, 650, ink, gold, 5)
    caption(cv, 760, gold)
    draw_piano(cv, 140, 800, 744, 96, ink, bg, gold, ink)
    footer(cv, ink, gold, 922)
    return cv


def v5_piano_led():
    bg, ink, gold = (13, 22, 48), (240, 234, 214), (232, 184, 75)
    panel = (20, 34, 70)
    cv = Canvas(bg)
    cv.frame(30, 30, 964, 964, gold, 3)
    header(cv, ink, gold)
    no_plate(cv, 700, 64, 260, ink, gold, panel)
    cv.rect(64, 280, 896, 196, panel)
    xs, _ = draw_staff(cv, 84, 430, 856, 24, ink, gold, gold)
    draw_note_labels(cv, xs, 490, ink, gold, 3)
    draw_text_c(cv, 512, 560, "THE MELODY ON THE KEYS", gold, 4, 2)
    draw_piano(cv, 64, 600, 896, 210, ink, panel, gold, bg)
    caption(cv, 838, gold)
    footer(cv, ink, gold, 884)
    return cv


def v6_rhythm_led():
    bg, ink, gold = (244, 239, 227), (24, 38, 66), (168, 132, 52)
    panel, soft = (255, 252, 244), (226, 216, 188)
    cv = Canvas(bg)
    cv.frame(30, 30, 964, 964, gold, 3)
    header(cv, ink, gold)
    no_plate(cv, 700, 64, 260, ink, gold, panel)
    cv.rect(64, 282, 896, 216, panel)
    cv.frame(64, 282, 896, 216, gold, 2)
    xs, _ = draw_staff(cv, 84, 452, 856, 26, ink, ink, gold)
    draw_text_c(cv, 512, 522, "RHYTHM - 6.5 BEATS", gold, 4, 2)
    draw_rhythm(cv, 84, 560, 856, 130, ink, gold, ink, soft)
    for i, n in enumerate(NOTES):
        pass
    draw_note_labels(cv, xs, 714, ink, gold, 4)
    draw_piano(cv, 84, 796, 856, 92, ink, panel, gold, ink)
    footer(cv, ink, gold, 912)
    return cv


def v7_minimal():
    bg, ink, teal = (252, 252, 249), (20, 26, 30), (0, 110, 95)
    cv = Canvas(bg)
    cv.frame(44, 44, 936, 936, teal, 2)
    draw_text_c(cv, 512, 110, "SYMPHONY PRELUDE", teal, 4, 4)
    draw_text_c(cv, 512, 160, "YOUR MELODY", ink, 13, 1, True)
    xs, _ = draw_staff(cv, 110, 520, 804, 36, ink, ink, teal)
    for i, n in enumerate(NOTES):
        draw_text_c(cv, xs[i], 590, n, ink, 6, 0, True)
    draw_text_c(cv, 512, 690, "C MAJOR PENTATONIC - 8 NOTES - 6.5 BEATS", teal, 3, 1)
    cv.frame(312, 750, 400, 140, teal, 3)
    draw_text_c(cv, 512, 766, "MELODY NO.", teal, 4, 1)
    draw_text_c(cv, 512, 806, NO_TXT, ink, 11, 1, True)
    draw_text_c(cv, 512, 922, "AGENT LAGRANDE.AI - BNB CHAIN", ink, 3, 1)
    return cv


def v8_contour():
    bg, ink, gold = (244, 239, 227), (24, 38, 66), (168, 132, 52)
    panel = (255, 252, 244)
    cv = Canvas(bg)
    cv.frame(30, 30, 964, 964, ink, 3)
    cv.rect(30, 30, 964, 216, ink)
    draw_text_c(cv, 512, 58, "SYMPHONY - PRELUDE PASS", gold, 4, 2)
    draw_text_c(cv, 512, 98, "YOUR MELODY", (255, 255, 255), 12, 1, True)
    draw_text_c(cv, 512, 196, "MELODY NO. " + NO_TXT, gold, 6, 1, True)
    xs, _ = draw_staff(cv, 84, 500, 856, 34, ink, ink, gold, contour=True)
    arc(cv, xs[0], xs[3], 556, gold)
    arc(cv, xs[4], xs[7], 556, gold)
    draw_note_labels(cv, xs, 620, ink, gold, 5)
    caption(cv, 726, gold)
    draw_text_c(cv, 512, 762, "THE MELODY ON THE KEYS", ink, 3, 2)
    draw_piano(cv, 84, 792, 856, 104, ink, panel, gold, ink)
    footer(cv, ink, gold, 920)
    return cv


VARIANTS = {
    "v1-concert": lambda: v1_concert(False),
    "v2-dark": lambda: v1_concert(True),
    "v3-ticket": v3_ticket,
    "v4-sheet": v4_sheet,
    "v5-piano": v5_piano_led,
    "v6-rhythm": v6_rhythm_led,
    "v7-minimal": v7_minimal,
    "v8-contour": v8_contour,
}

if __name__ == "__main__":
    import os
    import sys
    outdir = sys.argv[1] if len(sys.argv) > 1 else "/tmp/melody/cand"
    os.makedirs(outdir, exist_ok=True)
    print("notes", NOTES, "beats", BEATS, "no", MELODY_NO)
    for name, fn in VARIANTS.items():
        cv = fn()
        size = cv.save_png(os.path.join(outdir, name + ".png"))
        print(name, size)
