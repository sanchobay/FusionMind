"""Make the QR code of kit v4 and read it back.

Usage: python make_qr.py <link> <out folder>
Writes fusionmind-qr.svg and fusionmind-qr.png (2000 x 2000 px, black on white): error correction
level H (about 30 % of the symbol can be damaged), byte mode, a quiet zone of at least 4 modules.
Then it reads the PNG back from its pixels (finders, format and version bits, unmasking, every
Reed-Solomon block, the byte segment) and stops with exit code 1 unless it gives exactly the link.
Standard library and Pillow only: no QR package is installed on this PC. Versions 1 to 10 (links up
to 119 bytes). Layout and tables follow ISO/IEC 18004.
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw

# ------------------------------------------------------------------ GF(256) and Reed-Solomon
EXP = [0] * 512
LOG = [0] * 256
_x = 1
for _i in range(255):
    EXP[_i], LOG[_x] = _x, _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    EXP[_i] = EXP[_i - 255]


def mul(a: int, b: int) -> int:
    return 0 if a == 0 or b == 0 else EXP[LOG[a] + LOG[b]]


def rs_remainder(data: list[int], n: int) -> list[int]:
    """The n error-correction codewords of one block: data * x^n mod prod(x - a^i), i = 0..n-1."""
    gen = [1]
    for i in range(n):
        nxt = [0] * (len(gen) + 1)
        for j, g in enumerate(gen):
            nxt[j] ^= g
            nxt[j + 1] ^= mul(g, EXP[i])
        gen = nxt
    msg = list(data) + [0] * n
    for i in range(len(data)):
        coef = msg[i]
        if coef:
            for j in range(1, n + 1):
                msg[i + j] ^= mul(gen[j], coef)
    return msg[len(data):]


# ------------------------------------------------------------------ tables (level H, versions 1-10)
# version: (error-correction codewords per block, ((blocks, data codewords per block), ...))
H_BLOCKS = {
    1: (17, ((1, 9),)), 2: (28, ((1, 16),)), 3: (22, ((2, 13),)), 4: (16, ((4, 9),)),
    5: (22, ((2, 11), (2, 12))), 6: (28, ((4, 15),)), 7: (26, ((4, 13), (1, 14))),
    8: (26, ((4, 14), (2, 15))), 9: (24, ((4, 12), (4, 13))), 10: (28, ((6, 15), (2, 16))),
}
ALIGN = {
    1: (), 2: (6, 18), 3: (6, 22), 4: (6, 26), 5: (6, 30), 6: (6, 34),
    7: (6, 22, 38), 8: (6, 24, 42), 9: (6, 26, 46), 10: (6, 28, 50),
}
LEVEL_H = 0b10
MASKS = (
    lambda r, c: (r + c) % 2 == 0,
    lambda r, c: r % 2 == 0,
    lambda r, c: c % 3 == 0,
    lambda r, c: (r + c) % 3 == 0,
    lambda r, c: (r // 2 + c // 3) % 2 == 0,
    lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
    lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
    lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
)


def raw_bits(v: int) -> int:
    """Modules left for data and error correction after the function patterns."""
    bits = (16 * v + 128) * v + 64
    if v >= 2:
        k = v // 7 + 2
        bits -= (25 * k - 10) * k - 55
        if v >= 7:
            bits -= 36
    return bits


for _v, (_ec, _groups) in H_BLOCKS.items():  # the block table must fill each version exactly
    assert sum(b * (d + _ec) for b, d in _groups) == raw_bits(_v) // 8, _v


def bch_format(data5: int) -> int:
    rem = data5
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    return ((data5 << 10) | rem) ^ 0x5412


def bch_version(v: int) -> int:
    rem = v
    for _ in range(12):
        rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
    return (v << 12) | rem


def format_cells(n: int) -> tuple[list[tuple[int, int]], list[tuple[int, int]]]:
    """(row, column) of format bits 0..14, first copy (around the top-left finder) and second copy."""
    first = [(r, 8) for r in range(6)] + [(7, 8), (8, 8), (8, 7)] + [(8, c) for c in (5, 4, 3, 2, 1, 0)]
    second = [(8, n - 1 - i) for i in range(8)] + [(n - 15 + i, 8) for i in range(8, 15)]
    return first, second


def version_cells(n: int) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    """For version bits 0..17: the cell above the bottom-left finder and the cell left of the top-right one."""
    return [((n - 11 + i % 3, i // 3), (i // 3, n - 11 + i % 3)) for i in range(18)]


# ------------------------------------------------------------------ encoder
def choose_version(nbytes: int) -> int:
    for v, (_, groups) in H_BLOCKS.items():
        if sum(b * d for b, d in groups) * 8 >= 4 + (8 if v <= 9 else 16) + 8 * nbytes:
            return v
    raise SystemExit("the link is too long for versions 1 to 10")


def data_codewords(payload: bytes, v: int) -> list[int]:
    capacity = sum(b * d for b, d in H_BLOCKS[v][1])
    bits = "0100" + format(len(payload), "08b" if v <= 9 else "016b") + "".join(format(x, "08b") for x in payload)
    bits += "0" * min(4, capacity * 8 - len(bits))
    bits += "0" * (-len(bits) % 8)
    words = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    pad = 0
    while len(words) < capacity:
        words.append((0xEC, 0x11)[pad % 2])
        pad += 1
    return words


def interleave(words: list[int], v: int) -> list[int]:
    ec, groups = H_BLOCKS[v]
    blocks, k = [], 0
    for count, size in groups:
        for _ in range(count):
            blocks.append((words[k:k + size], rs_remainder(words[k:k + size], ec)))
            k += size
    out = [d[i] for i in range(max(len(d) for d, _ in blocks)) for d, _ in blocks if i < len(d)]
    out += [e[i] for i in range(ec) for _, e in blocks]
    return out


def zigzag(n: int, func: list[list[bool]]):
    """Data cells in reading order: column pairs from the right, up and down in turn, column 6 skipped."""
    right = n - 1
    while right >= 1:
        if right == 6:
            right = 5
        upward = ((right + 1) & 2) == 0
        for vert in range(n):
            r = n - 1 - vert if upward else vert
            for c in (right, right - 1):
                if not func[r][c]:
                    yield r, c
        right -= 2


def function_map(v: int) -> tuple[list[list[bool]], list[list[bool]]]:
    """(dark, is_function) with finders, separators, timing, alignment, the dark module and version bits."""
    n = 17 + 4 * v
    dark = [[False] * n for _ in range(n)]
    func = [[False] * n for _ in range(n)]

    def put(r: int, c: int, value: bool) -> None:
        dark[r][c], func[r][c] = value, True

    for i in range(n):
        put(6, i, i % 2 == 0)
        put(i, 6, i % 2 == 0)
    for cr, cc in ((3, 3), (3, n - 4), (n - 4, 3)):
        for dr in range(-4, 5):
            for dc in range(-4, 5):
                if 0 <= cr + dr < n and 0 <= cc + dc < n:
                    put(cr + dr, cc + dc, max(abs(dr), abs(dc)) not in (2, 4))
    pos = ALIGN[v]
    last = len(pos) - 1
    for i, ar in enumerate(pos):
        for j, ac in enumerate(pos):
            if (i, j) in ((0, 0), (0, last), (last, 0)):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    put(ar + dr, ac + dc, max(abs(dr), abs(dc)) != 1)
    first, second = format_cells(n)
    for r, c in first + second:
        put(r, c, False)
    put(n - 8, 8, True)  # the dark module
    if v >= 7:
        bits = bch_version(v)
        for i, (a, b) in enumerate(version_cells(n)):
            put(*a, (bits >> i) & 1 == 1)
            put(*b, (bits >> i) & 1 == 1)
    return dark, func


def penalty(m: list[list[bool]]) -> int:
    n = len(m)
    score = 0
    lines = [list(row) for row in m] + [[m[r][c] for r in range(n)] for c in range(n)]
    finder = ([1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1])
    for line in lines:
        run = 1
        for i in range(1, n + 1):
            if i < n and line[i] == line[i - 1]:
                run += 1
            else:
                score += run - 2 if run >= 5 else 0
                run = 1
        padded = [0] * 4 + [int(b) for b in line] + [0] * 4
        score += 40 * sum(padded[i:i + 11] in finder for i in range(len(padded) - 10))
    score += 3 * sum(m[r][c] == m[r][c + 1] == m[r + 1][c] == m[r + 1][c + 1] for r in range(n - 1) for c in range(n - 1))
    darkn = sum(map(sum, m))
    score += 10 * (abs(darkn * 20 - n * n * 10) // (n * n))
    return score


def encode(link: str) -> list[list[bool]]:
    payload = link.encode("utf-8")
    v = choose_version(len(payload))
    n = 17 + 4 * v
    base, func = function_map(v)
    bits = "".join(format(w, "08b") for w in interleave(data_codewords(payload, v), v))
    cells = list(zigzag(n, func))
    assert len(cells) == raw_bits(v)
    for k, (r, c) in enumerate(cells):
        base[r][c] = k < len(bits) and bits[k] == "1"  # the last few remainder cells stay light
    best = None
    first, second = format_cells(n)
    for mask in range(8):
        m = [row[:] for row in base]
        for r, c in cells:
            if MASKS[mask](r, c):
                m[r][c] = not m[r][c]
        word = bch_format((LEVEL_H << 3) | mask)
        for i in range(15):
            m[first[i][0]][first[i][1]] = m[second[i][0]][second[i][1]] = (word >> i) & 1 == 1
        score = penalty(m)
        if best is None or score < best[0]:
            best = (score, m)
    return best[1]


def write_png(m: list[list[bool]], path: Path, size: int = 2000, quiet: int = 4) -> int:
    n = len(m)
    module = size // (n + 2 * quiet)
    img = Image.new("L", (size, size), 255)
    offset = (size - module * n) // 2  # quiet zone: at least `quiet` modules on every side
    draw = ImageDraw.Draw(img)
    for r in range(n):
        for c in range(n):
            if m[r][c]:
                x, y = offset + c * module, offset + r * module
                draw.rectangle((x, y, x + module - 1, y + module - 1), fill=0)
    img.save(path, optimize=True)
    return module


def write_svg(m: list[list[bool]], path: Path, quiet: int = 4) -> None:
    n = len(m)
    full = n + 2 * quiet
    cells = "".join(f"M{c + quiet} {r + quiet}h1v1h-1z" for r in range(n) for c in range(n) if m[r][c])
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {full} {full}" width="{full * 10}" height="{full * 10}" '
        f'shape-rendering="crispEdges"><rect width="{full}" height="{full}" fill="#FFFFFF"/>'
        f'<path fill="#000000" d="{cells}"/></svg>\n',
        encoding="utf-8",
    )


# ------------------------------------------------------------------ reader
def read_png(path: Path) -> tuple[str, int, int]:
    """Decode the picture: returns (text, version, smallest quiet zone in modules)."""
    img = Image.open(path).convert("L").point(lambda p: 255 if p < 128 else 0)  # dark becomes 255
    left, top, right, bottom = img.getbbox()
    px = img.load()
    run = 0
    while px[left + run, top] == 255:
        run += 1
    module = run / 7  # the top edge of the top-left finder is 7 modules long
    n = round((right - left) / module)
    if (n - 17) % 4 or round((bottom - top) / module) != n:
        raise ValueError("the symbol is not a square QR grid")
    v = (n - 17) // 4
    m = [[px[int(left + (c + 0.5) * module), int(top + (r + 0.5) * module)] == 255 for c in range(n)] for r in range(n)]
    for cr, cc in ((3, 3), (3, n - 4), (n - 4, 3)):
        for dr in range(-3, 4):
            for dc in range(-3, 4):
                if m[cr + dr][cc + dc] != (max(abs(dr), abs(dc)) != 2):
                    raise ValueError("a finder pattern is wrong")
    first, second = format_cells(n)
    words = [sum(m[r][c] << i for i, (r, c) in enumerate(cells)) for cells in (first, second)]
    valid = {bch_format(d): d for d in range(32)}
    if words[0] != words[1] or words[0] not in valid or not m[n - 8][8]:
        raise ValueError("format bits are not valid")
    info = valid[words[0]]
    if info >> 3 != LEVEL_H:
        raise ValueError("error correction is not level H")
    mask = info & 7
    if v >= 7:
        for side in (0, 1):
            got = sum(m[cell[side][0]][cell[side][1]] << i for i, cell in enumerate(version_cells(n)))
            if got != bch_version(v):
                raise ValueError("version bits are not valid")
    _, func = function_map(v)
    bits = [int(m[r][c] ^ MASKS[mask](r, c)) for r, c in zigzag(n, func)]
    ec, groups = H_BLOCKS[v]
    sizes = [d for count, d in groups for _ in range(count)]
    total = sum(sizes) + ec * len(sizes)
    stream = [int("".join(map(str, bits[i * 8:i * 8 + 8])), 2) for i in range(total)]
    blocks = [[] for _ in sizes]
    k = 0
    for i in range(max(sizes)):
        for b, size in enumerate(sizes):
            if i < size:
                blocks[b].append(stream[k])
                k += 1
    for _ in range(ec):
        for b in range(len(sizes)):
            blocks[b].append(stream[k])
            k += 1
    for block in blocks:  # every syndrome must be zero: no codeword was misread
        for j in range(ec):
            s = 0
            for word in block:
                s = mul(s, EXP[j]) ^ word
            if s:
                raise ValueError("a Reed-Solomon block does not check")
    data = "".join(format(w, "08b") for b, block in enumerate(blocks) for w in block[:sizes[b]])
    if data[:4] != "0100":
        raise ValueError("not a byte segment")
    count_len = 8 if v <= 9 else 16
    length = int(data[4:4 + count_len], 2)
    start = 4 + count_len
    text = bytes(int(data[start + 8 * i:start + 8 * i + 8], 2) for i in range(length)).decode("utf-8")
    quiet = min(left, top, img.width - right, img.height - bottom) / module
    return text, v, int(quiet)


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    link, out = argv[0].strip(), Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    m = encode(link)
    png, svg = out / "fusionmind-qr.png", out / "fusionmind-qr.svg"
    module = write_png(m, png)
    write_svg(m, svg)
    text, v, quiet = read_png(png)
    ok = text == link and quiet >= 4
    print(f"QR: {link} · version {v}, {len(m)}x{len(m)} modules, level H · png {module} px per module, "
          f"quiet zone {quiet} modules · read back: {text!r} · {'OK' if ok else 'MISMATCH'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
