import re

BASE = [
    "        ___         ",
    "       |___|        ",
    "     .-------.      ",
    "    |  o   o  |     ",
    "    |  \\___/  |     ",
    "     '-------'      ",
    "       |___|        ",
    "    .--'   '--.     ",
    "   / |  .-.  | \\    ",
    "  /  |  '-'  |  \\   ",
    " (_) |       | (_)  ",
    "     |=======|      ",
    "     |   |   |      ",
    "     |   |   |      ",
    "    [___] [___]     ",
]


def put(rows, r, c, s):
    row = rows[r]
    rows[r] = row[:c] + s + row[c + len(s):]


def wave(hand_col):
    f = list(BASE)
    # right arm (viewer's right) raised; hand sways between two columns
    put(f, 8, 13, "|_    ")
    put(f, 9, 13, "| |   ")
    put(f, 10, 13, "|      ")
    put(f, 7, 14, ".  ")
    if hand_col == 0:
        put(f, 3, 15, "  (_)")
        put(f, 4, 15, "  / /")
        put(f, 5, 15, "  / /")
        put(f, 6, 13, "   / /")
        put(f, 7, 13, "-./ / ")
        put(f, 8, 13, "|_/   ")
        put(f, 9, 13, "|     ")
    else:
        put(f, 3, 15, "   (_)")
        put(f, 4, 15, "   / /")
        put(f, 5, 15, "  / / ")
        put(f, 6, 13, "   / /")
        put(f, 7, 13, "-./ / ")
        put(f, 8, 13, "|_/   ")
        put(f, 9, 13, "|     ")
    return f


def blink(f):
    f = list(f)
    put(f, 3, 7, "-   -")
    return f


def colour(rows):
    out = []
    for r, row in enumerate(rows):
        hands = set()
        for m in re.finditer(r"\(_\)", row):
            hands.update(range(m.start(), m.end()))
        cells = []
        for c, ch in enumerate(row):
            if ch == " ":
                cells.append((" ", 0)); continue
            if c in hands or r <= 6 and not (r in (3, 4) and 6 <= c <= 12) and c <= 14:
                cls = 1                      # yellow: stud, head, neck, hands
            elif r in (3, 4) and 6 <= c <= 12:
                cls = 4                      # face
            elif r >= 11:
                cls = 3                      # legs
            else:
                cls = 2                      # torso and arms
            cells.append((ch, cls))
        out.append(cells)
    return out


def minifig_frames():
    d, w0, w1 = BASE, wave(0), wave(1)
    seq = [d, d, d, d, w0, w1, w0, w1, w0, w1, w0, d, d, blink(d), d, d]
    return [colour(f) for f in seq]
