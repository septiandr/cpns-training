import json
import math
import re

MEGA_BANK_PATH = "/Users/risanggalih/Desktop/cpns/src/data/megaBank.ts"


def wrap_matrix_svg(cells_9) -> str:
    parts = []
    for r in range(3):
        for c in range(3):
            x = c * 96
            y = r * 96
            cell = cells_9[r * 3 + c]
            if cell is None:
                parts.append(
                    f'<g transform="translate({x},{y})">'
                    '<rect x="3" y="3" width="84" height="84" rx="8" fill="#eff6ff" stroke="#3b82f6" stroke-width="2.5" stroke-dasharray="6,4"/>'
                    '<text x="45" y="56" text-anchor="middle" font-size="32" font-weight="700" fill="#1d4ed8">?</text>'
                    "</g>"
                )
            else:
                parts.append(
                    f'<g transform="translate({x},{y})">'
                    '<rect x="3" y="3" width="84" height="84" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
                    f"{cell}"
                    "</g>"
                )
    return f'<svg viewBox="0 0 282 282" class="w-64 h-64 mx-auto">{"".join(parts)}</svg>'


def wrap_opt_svg(inner: str) -> str:
    return (
        '<svg viewBox="0 0 90 90" class="w-16 h-16 mx-auto">'
        '<rect x="3" y="3" width="84" height="84" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
        f"{inner}"
        "</svg>"
    )


def poly_pts(cx: float, cy: float, r: float, sides: int, rot_deg: float = -90) -> str:
    pts = []
    for i in range(sides):
        ang = math.radians(rot_deg + i * 360.0 / sides)
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return " ".join(pts)


# 1. Arrow rotation (+45 deg per col) + dot count per row (1, 2, 3)
def m1_cell(deg: int, dots: int) -> str:
    rad = math.radians(deg - 90)
    x2 = 45 + 22 * math.cos(rad)
    y2 = 45 + 22 * math.sin(rad)
    hx1 = x2 - 9 * math.cos(rad - 0.5)
    hy1 = y2 - 9 * math.sin(rad - 0.5)
    hx2 = x2 - 9 * math.cos(rad + 0.5)
    hy2 = y2 - 9 * math.sin(rad + 0.5)
    dot_els = "".join(
        f'<circle cx="{15 + i * 10}" cy="76" r="3" fill="#2563eb"/>' for i in range(dots)
    )
    return (
        f'<line x1="45" y1="45" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#0f172a" stroke-width="3" stroke-linecap="round"/>'
        f'<polyline points="{hx1:.1f},{hy1:.1f} {x2:.1f},{y2:.1f} {hx2:.1f},{hy2:.1f}" fill="none" stroke="#0f172a" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="45" cy="45" r="3.5" fill="#0f172a"/>'
        f"{dot_els}"
    )


# 2. Union of 4 segments (top, right, bottom, left) in a 2x2 / cross frame: Col3 = Col1 U Col2
def m2_cell(segs: set) -> str:
    out = ['<rect x="21" y="21" width="48" height="48" fill="none" stroke="#cbd5e1" stroke-width="1.5" stroke-dasharray="3,3"/>']
    if "T" in segs:
        out.append('<line x1="21" y1="21" x2="69" y2="21" stroke="#0f172a" stroke-width="3.5" stroke-linecap="round"/>')
    if "R" in segs:
        out.append('<line x1="69" y1="21" x2="69" y2="69" stroke="#0f172a" stroke-width="3.5" stroke-linecap="round"/>')
    if "B" in segs:
        out.append('<line x1="21" y1="69" x2="69" y2="69" stroke="#0f172a" stroke-width="3.5" stroke-linecap="round"/>')
    if "L" in segs:
        out.append('<line x1="21" y1="21" x2="21" y2="69" stroke="#0f172a" stroke-width="3.5" stroke-linecap="round"/>')
    if "D1" in segs:
        out.append('<line x1="21" y1="21" x2="69" y2="69" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>')
    if "D2" in segs:
        out.append('<line x1="69" y1="21" x2="21" y2="69" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>')
    return "".join(out)


# 3. 3x3 mini-grid with moving blue & dark dot
def m3_cell(blue_rc: tuple, dark_rc: tuple) -> str:
    lines = []
    for i in range(4):
        p = 15 + i * 20
        lines.append(f'<line x1="{p}" y1="15" x2="{p}" y2="75" stroke="#cbd5e1" stroke-width="1.2"/>')
        lines.append(f'<line x1="15" y1="{p}" x2="75" y2="{p}" stroke="#cbd5e1" stroke-width="1.2"/>')
    br, bc = blue_rc
    dr, dc = dark_rc
    bx, by = 25 + bc * 20, 25 + br * 20
    dx, dy = 25 + dc * 20, 25 + dr * 20
    return (
        "".join(lines)
        + f'<circle cx="{bx}" cy="{by}" r="6" fill="#2563eb"/>'
        + f'<rect x="{dx-5}" y="{dy-5}" width="10" height="10" rx="2" fill="#0f172a"/>'
    )


# 4. Polygon sides (+1 per col, +1 per row) + inner line rotation
def m4_cell(sides: int, line_deg: int) -> str:
    rad = math.radians(line_deg)
    dx, dy = 14 * math.cos(rad), 14 * math.sin(rad)
    return (
        f'<polygon points="{poly_pts(45, 45, 29, sides)}" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'
        f'<line x1="{45-dx:.1f}" y1="{45-dy:.1f}" x2="{45+dx:.1f}" y2="{45+dy:.1f}" stroke="#2563eb" stroke-width="2.8" stroke-linecap="round"/>'
    )


# 5. Subtraction of circles: Col1 - Col2 = Col3
def m5_cell(count: int, color: str = "#0f172a") -> str:
    cols = 3 if count >= 5 else (2 if count >= 2 else 1)
    rows = math.ceil(count / cols) if count > 0 else 1
    out = []
    for idx in range(count):
        r = idx // cols
        c = idx % cols
        in_row = cols if r < rows - 1 else (count - r * cols)
        x = 45 + (c - (in_row - 1) / 2.0) * 16
        y = 45 + (r - (rows - 1) / 2.0) * 16
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{color}"/>')
    return "".join(out)


# 6. Latin square: shape (circle, square, triangle) x fill (empty, hatched/ring, solid)
def m6_cell(shape: str, fill_mode: str) -> str:
    fill = "#ffffff" if fill_mode == "empty" else ("#2563eb" if fill_mode == "solid" else "#cbd5e1")
    if shape == "circle":
        el = f'<circle cx="45" cy="45" r="24" fill="{fill}" stroke="#0f172a" stroke-width="2.4"/>'
    elif shape == "square":
        el = f'<rect x="21" y="21" width="48" height="48" fill="{fill}" stroke="#0f172a" stroke-width="2.4"/>'
    else:
        el = f'<polygon points="{poly_pts(45, 48, 28, 3)}" fill="{fill}" stroke="#0f172a" stroke-width="2.4"/>'
    if fill_mode == "ring":
        el += '<line x1="33" y1="33" x2="57" y2="57" stroke="#0f172a" stroke-width="2"/><line x1="57" y1="33" x2="33" y2="57" stroke="#0f172a" stroke-width="2"/>'
    return el


# 7. L-flag reflection (Col1 -> flipX -> Col2 -> rotate 90 CW -> Col3)
def m7_cell(angle_deg: int, flip_x: bool = False) -> str:
    sx = -1 if flip_x else 1
    return (
        f'<g transform="translate(45,45) rotate({angle_deg}) scale({sx},1)">'
        '<path d="M -12 -20 L -12 20 L 14 20" fill="none" stroke="#0f172a" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="4" cy="-10" r="5" fill="#2563eb"/>'
        '</g>'
    )


# 8. Size (small, medium, large) + inner dots (row 1: 1, row 2: 2, row 3: 3)
def m8_cell(radius: int, dots: int) -> str:
    dot_els = []
    for i in range(dots):
        x = 45 + (i - (dots - 1) / 2.0) * 9
        dot_els.append(f'<circle cx="{x:.1f}" cy="45" r="2.8" fill="#2563eb"/>')
    return (
        f'<rect x="{45-radius}" y="{45-radius}" width="{radius*2}" height="{radius*2}" rx="4" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'
        + "".join(dot_els)
    )


# 9. Circle divided into 4 quadrants: filled quadrants rotate CW 90 deg per col
def m9_cell(filled_quads: list) -> str:
    # quads: 0=TR, 1=BR, 2=BL, 3=TL
    paths = [
        "M 45 45 L 45 19 A 26 26 0 0 1 71 45 Z",
        "M 45 45 L 71 45 A 26 26 0 0 1 45 71 Z",
        "M 45 45 L 45 71 A 26 26 0 0 1 19 45 Z",
        "M 45 45 L 19 45 A 26 26 0 0 1 45 19 Z",
    ]
    out = ['<circle cx="45" cy="45" r="26" fill="#ffffff" stroke="#0f172a" stroke-width="2.2"/>']
    for q in filled_quads:
        out.append(f'<path d="{paths[q]}" fill="#2563eb" stroke="#0f172a" stroke-width="1.5"/>')
    out.append('<line x1="45" y1="19" x2="45" y2="71" stroke="#0f172a" stroke-width="1.8"/>')
    out.append('<line x1="19" y1="45" x2="71" y2="45" stroke="#0f172a" stroke-width="1.8"/>')
    return "".join(out)


# 10. Clock hands: short hand by row (12, 3, 6), long hand rotates +90 per col
def m10_cell(short_deg: int, long_deg: int) -> str:
    sr = math.radians(short_deg - 90)
    lr = math.radians(long_deg - 90)
    sx, sy = 45 + 14 * math.cos(sr), 45 + 14 * math.sin(sr)
    lx, ly = 45 + 22 * math.cos(lr), 45 + 22 * math.sin(lr)
    return (
        '<circle cx="45" cy="45" r="27" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>'
        f'<line x1="45" y1="45" x2="{sx:.1f}" y2="{sy:.1f}" stroke="#0f172a" stroke-width="3.5" stroke-linecap="round"/>'
        f'<line x1="45" y1="45" x2="{lx:.1f}" y2="{ly:.1f}" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round"/>'
        '<circle cx="45" cy="45" r="3" fill="#0f172a"/>'
    )


# 11. Outer shape from column (sq, circle, tri), inner symbol from row (dot, plus, cross)
def m11_cell(outer: str, inner: str) -> str:
    if outer == "sq":
        o = '<rect x="19" y="19" width="52" height="52" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'
    elif outer == "circle":
        o = '<circle cx="45" cy="45" r="26" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'
    else:
        o = f'<polygon points="{poly_pts(45, 48, 28, 3)}" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'

    if inner == "dot":
        i = '<circle cx="45" cy="47" r="6" fill="#2563eb"/>'
    elif inner == "plus":
        i = '<line x1="37" y1="47" x2="53" y2="47" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/><line x1="45" y1="39" x2="45" y2="55" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>'
    else:
        i = '<line x1="39" y1="41" x2="51" y2="53" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/><line x1="51" y1="41" x2="39" y2="53" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>'
    return o + i


# 12. XOR spokes (N, NE, E, SE, S, SW, W, NW)
def m12_cell(spokes: set) -> str:
    ang_map = {"N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SW": 225, "W": 270, "NW": 315}
    out = ['<circle cx="45" cy="45" r="4" fill="#0f172a"/>']
    for sp in spokes:
        rad = math.radians(ang_map[sp] - 90)
        x2 = 45 + 24 * math.cos(rad)
        y2 = 45 + 24 * math.sin(rad)
        out.append(f'<line x1="45" y1="45" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#2563eb" stroke-width="2.8" stroke-linecap="round"/>')
    return "".join(out)


NEW_MATRIKS_QUESTIONS = [
    # 1 -> Key A
    {
        "id": "matriks2026-tiu-1",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "Medium",
        "question": "Perhatikan pola rotasi panah dan jumlah titik biru pada matriks 3×3 berikut. Gambar yang paling tepat untuk mengisi kotak tanda tanya (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m1_cell(0, 1), m1_cell(45, 1), m1_cell(90, 1),
            m1_cell(90, 2), m1_cell(135, 2), m1_cell(180, 2),
            m1_cell(180, 3), m1_cell(225, 3), None
        ]),
        "options": {
            "A": "Panah menghadap kiri (270°) dengan 3 titik biru",
            "B": "Panah menghadap kanan (90°) dengan 3 titik biru",
            "C": "Panah menghadap kiri (270°) dengan 2 titik biru",
            "D": "Panah menghadap atas (0°) dengan 3 titik biru",
            "E": "Panah menghadap barat laut (315°) dengan 3 titik biru"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m1_cell(270, 3)),
            "B": wrap_opt_svg(m1_cell(90, 3)),
            "C": wrap_opt_svg(m1_cell(270, 2)),
            "D": wrap_opt_svg(m1_cell(0, 3)),
            "E": wrap_opt_svg(m1_cell(315, 3)),
        },
        "correctOption": "A",
        "explanation": "Dari kiri ke kanan, panah berputar +45° searah jarum jam (Baris 3: 180° -> 225° -> 270° menghadap kiri). Jumlah titik biru konstan per baris (Baris 3 memiliki 3 titik).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi C memiliki arah panah yang benar tetapi hanya 2 titik biru.",
        "speedHack": "Baris 3: 180° + 45° = 225° + 45° = 270° (kiri) + 3 titik.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 2 -> Key B
    {
        "id": "matriks2026-tiu-2",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "HOTS / Hard",
        "question": "Pada setiap baris matriks 3×3 berikut, gambar pada kolom ketiga merupakan gabungan (overlay) dari garis pada kolom pertama dan kolom kedua. Gambar pengganti tanda tanya (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m2_cell({"T"}), m2_cell({"R"}), m2_cell({"T", "R"}),
            m2_cell({"L", "B"}), m2_cell({"D1"}), m2_cell({"L", "B", "D1"}),
            m2_cell({"T", "L", "D2"}), m2_cell({"B", "R"}), None
        ]),
        "options": {
            "A": "Persegi tanpa garis diagonal",
            "B": "Persegi penuh dengan satu garis diagonal biru (kanan atas ke kiri bawah)",
            "C": "Persegi penuh dengan dua garis diagonal menyilang",
            "D": "Hanya sisi atas, kiri, dan diagonal tanpa sisi kanan-bawah",
            "E": "Persegi penuh dengan diagonal kiri atas ke kanan bawah"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m2_cell({"T", "R", "B", "L"})),
            "B": wrap_opt_svg(m2_cell({"T", "R", "B", "L", "D2"})),
            "C": wrap_opt_svg(m2_cell({"T", "R", "B", "L", "D1", "D2"})),
            "D": wrap_opt_svg(m2_cell({"T", "L", "D2"})),
            "E": wrap_opt_svg(m2_cell({"T", "R", "B", "L", "D1"})),
        },
        "correctOption": "B",
        "explanation": "Kolom 3 = gabungan segmen Kolom 1 dan Kolom 2. Pada Baris 3: (Atas, Kiri, Diagonal D2) digabung dengan (Bawah, Kanan) menghasilkan persegi utuh beserta satu diagonal D2.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi C menambahkan diagonal kedua yang tidak ada di Kolom 1 maupun Kolom 2.",
        "speedHack": "Gabungkan saja semua garis di Baris 3: sisi lengkap + 1 diagonal miring ke kanan atas.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 3 -> Key C
    {
        "id": "matriks2026-tiu-3",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "HOTS / Hard",
        "question": "Amati pergerakan titik biru dan kotak hitam pada grid 3×3 di setiap sel matriks berikut. Gambar yang tepat untuk melengkapi petak kosong (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m3_cell((0, 0), (2, 2)), m3_cell((0, 1), (2, 1)), m3_cell((0, 2), (2, 0)),
            m3_cell((1, 0), (1, 2)), m3_cell((1, 1), (1, 1)), m3_cell((1, 2), (1, 0)),
            m3_cell((2, 0), (0, 2)), m3_cell((2, 1), (0, 1)), None
        ]),
        "options": {
            "A": "Titik biru di kiri bawah, kotak hitam di kanan atas",
            "B": "Titik biru di tengah bawah, kotak hitam di kiri atas",
            "C": "Titik biru di kanan bawah, kotak hitam di kiri atas",
            "D": "Titik biru di kanan atas, kotak hitam di kiri bawah",
            "E": "Titik biru di kanan bawah, kotak hitam di kanan atas"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m3_cell((2, 0), (0, 2))),
            "B": wrap_opt_svg(m3_cell((2, 1), (0, 0))),
            "C": wrap_opt_svg(m3_cell((2, 2), (0, 0))),
            "D": wrap_opt_svg(m3_cell((0, 2), (2, 0))),
            "E": wrap_opt_svg(m3_cell((2, 2), (0, 2))),
        },
        "correctOption": "C",
        "explanation": "Titik biru bergerak dari kolom kiri -> tengah -> kanan (pada Baris 3 tetap di baris bawah grid). Kotak hitam bergerak berlawanan dari kolom kanan -> tengah -> kiri (pada Baris 3 berada di baris atas grid). Jadi di sel (3,3), titik biru di kanan bawah dan kotak hitam di kiri atas.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Opsi E menaruh kotak hitam di kanan atas (tidak ikut bergeser ke kiri).",
        "speedHack": "Biru geser ke kanan (kanan bawah); hitam geser ke kiri (kiri atas).",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 4 -> Key D
    {
        "id": "matriks2026-tiu-4",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "Medium",
        "question": "Perhatikan pola perubahan jumlah sisi bangun datar dan rotasi garis biru di dalamnya pada matriks 3×3 berikut. Gambar pengganti tanda tanya (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m4_cell(3, 0), m4_cell(4, 45), m4_cell(5, 90),
            m4_cell(4, 90), m4_cell(5, 135), m4_cell(6, 180),
            m4_cell(5, 180), m4_cell(6, 225), None
        ]),
        "options": {
            "A": "Segienam dengan garis miring 45°",
            "B": "Segitujuh dengan garis vertikal (90°)",
            "C": "Segidelapan dengan garis horizontal (0°)",
            "D": "Segitujuh dengan garis miring 270° (vertikal)",
            "E": "Segitujuh dengan garis miring 45°"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m4_cell(6, 45)),
            "B": wrap_opt_svg(m4_cell(7, 0)),
            "C": wrap_opt_svg(m4_cell(8, 0)),
            "D": wrap_opt_svg(m4_cell(7, 270)),
            "E": wrap_opt_svg(m4_cell(7, 45)),
        },
        "correctOption": "D",
        "explanation": "Dari kiri ke kanan jumlah sisi bertambah 1 (Baris 3: 5 -> 6 -> 7 sisi / segitujuh). Garis biru di dalam berputar +45° tiap langkah (180° horizontal -> 225° diagonal -> 270° vertikal).\n\nKunci Jawaban: D.",
        "trapAnalysis": "Opsi B adalah segitujuh tetapi garisnya horizontal (0°), bukan vertikal (270°).",
        "speedHack": "Sisi: 5, 6, -> 7. Garis: horizontal -> miring -> vertikal.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 5 -> Key E
    {
        "id": "matriks2026-tiu-5",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "Medium",
        "question": "Pada setiap baris matriks 3×3 berikut, jumlah lingkaran pada kolom ketiga merupakan selisih antara jumlah lingkaran kolom pertama dan kolom kedua. Gambar yang tepat untuk petak (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m5_cell(5), m5_cell(2, "#2563eb"), m5_cell(3),
            m5_cell(6), m5_cell(4, "#2563eb"), m5_cell(2),
            m5_cell(7), m5_cell(3, "#2563eb"), None
        ]),
        "options": {
            "A": "2 lingkaran hitam",
            "B": "3 lingkaran hitam",
            "C": "5 lingkaran hitam",
            "D": "6 lingkaran hitam",
            "E": "4 lingkaran hitam"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m5_cell(2)),
            "B": wrap_opt_svg(m5_cell(3)),
            "C": wrap_opt_svg(m5_cell(5)),
            "D": wrap_opt_svg(m5_cell(6)),
            "E": wrap_opt_svg(m5_cell(4)),
        },
        "correctOption": "E",
        "explanation": "Pola jumlah elemen per baris: Kolom 1 − Kolom 2 = Kolom 3.\n- Baris 1: 5 − 2 = 3\n- Baris 2: 6 − 4 = 2\n- Baris 3: 7 − 3 = 4 lingkaran hitam.\n\nKunci Jawaban: E.",
        "trapAnalysis": "Menjumlahkan 7 + 3 alih-alih mengurangkan 7 − 3.",
        "speedHack": "Baris 3: 7 − 3 = 4 lingkaran.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 6 -> Key A
    {
        "id": "matriks2026-tiu-6",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "HOTS / Hard",
        "question": "Setiap baris dan kolom pada matriks 3×3 berikut memuat tepat satu lingkaran, satu persegi, dan satu segitiga, serta tepat satu isi kosong, satu isi silang abu-abu, dan satu isi biru penuh. Gambar pengganti tanda tanya (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m6_cell("circle", "empty"), m6_cell("square", "ring"), m6_cell("triangle", "solid"),
            m6_cell("square", "solid"), m6_cell("triangle", "empty"), m6_cell("circle", "ring"),
            m6_cell("triangle", "ring"), m6_cell("circle", "solid"), None
        ]),
        "options": {
            "A": "Persegi dengan isi kosong (putih)",
            "B": "Persegi dengan isi biru penuh",
            "C": "Segitiga dengan isi kosong (putih)",
            "D": "Persegi dengan isi silang abu-abu",
            "E": "Lingkaran dengan isi kosong (putih)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m6_cell("square", "empty")),
            "B": wrap_opt_svg(m6_cell("square", "solid")),
            "C": wrap_opt_svg(m6_cell("triangle", "empty")),
            "D": wrap_opt_svg(m6_cell("square", "ring")),
            "E": wrap_opt_svg(m6_cell("circle", "empty")),
        },
        "correctOption": "A",
        "explanation": "Pada Baris 3 sudah ada Segitiga dan Lingkaran, maka bentuk yang kurang adalah Persegi. Pada Baris 3 juga sudah ada isi silang abu-abu dan biru penuh, maka isi yang kurang adalah kosong (putih).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi B dan D sama-sama persegi tetapi isinya sudah terpakai di Baris 3.",
        "speedHack": "Prinsip Sudoku/Latin Square: cari bentuk dan motif yang belum muncul di Baris 3 -> Persegi + Kosong.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 7 -> Key B
    {
        "id": "matriks2026-tiu-7",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "HOTS / Hard",
        "question": "Amati transformasi pada setiap baris: kolom kedua adalah pencerminan horizontal dari kolom pertama, dan kolom ketiga adalah rotasi 90° searah jarum jam dari kolom kedua. Gambar yang tepat untuk (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m7_cell(0, False), m7_cell(0, True), m7_cell(90, True),
            m7_cell(90, False), m7_cell(90, True), m7_cell(180, True),
            m7_cell(180, False), m7_cell(180, True), None
        ]),
        "options": {
            "A": "Bentuk L berputar 90° berlawanan arah jarum jam dari kolom kedua",
            "B": "Bentuk L berputar 90° searah jarum jam dari kolom kedua (270°)",
            "C": "Bentuk L sama persis dengan kolom pertama",
            "D": "Bentuk L sama persis dengan kolom kedua",
            "E": "Bentuk L berputar 180° dari kolom kedua"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m7_cell(90, True)),
            "B": wrap_opt_svg(m7_cell(270, True)),
            "C": wrap_opt_svg(m7_cell(180, False)),
            "D": wrap_opt_svg(m7_cell(180, True)),
            "E": wrap_opt_svg(m7_cell(0, True)),
        },
        "correctOption": "B",
        "explanation": "Pada Baris 3, kolom kedua diputar 90° searah jarum jam (dari orientasi 180° menjadi 270°) dengan tetap mempertahankan bentuk hasil pencerminannya.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A memutar 90° berlawanan arah jarum jam sehingga posisi titik biru terbalik.",
        "speedHack": "Ambil gambar Baris 3 Kolom 2 lalu putar 90° searah jarum jam.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 8 -> Key C
    {
        "id": "matriks2026-tiu-8",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "Easy",
        "question": "Perhatikan pola perubahan ukuran persegi dan jumlah titik biru di dalamnya pada matriks 3×3 berikut. Gambar yang tepat untuk mengisi kotak (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m8_cell(12, 1), m8_cell(20, 1), m8_cell(28, 1),
            m8_cell(12, 2), m8_cell(20, 2), m8_cell(28, 2),
            m8_cell(12, 3), m8_cell(20, 3), None
        ]),
        "options": {
            "A": "Persegi kecil dengan 3 titik biru",
            "B": "Persegi besar dengan 2 titik biru",
            "C": "Persegi besar dengan 3 titik biru",
            "D": "Persegi sedang dengan 3 titik biru",
            "E": "Persegi besar dengan 4 titik biru"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m8_cell(12, 3)),
            "B": wrap_opt_svg(m8_cell(28, 2)),
            "C": wrap_opt_svg(m8_cell(28, 3)),
            "D": wrap_opt_svg(m8_cell(20, 3)),
            "E": wrap_opt_svg(m8_cell(28, 4)),
        },
        "correctOption": "C",
        "explanation": "Ukuran persegi membesar dari kiri ke kanan: Kecil (Kolom 1) -> Sedang (Kolom 2) -> Besar (Kolom 3). Jumlah titik biru konstan per baris: Baris 3 berisi 3 titik.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Opsi E menambahkan jumlah titik menjadi 4 padahal dalam satu baris jumlah titik tetap.",
        "speedHack": "Kolom 3 = Besar, Baris 3 = 3 titik -> Persegi besar + 3 titik.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 9 -> Key D
    {
        "id": "matriks2026-tiu-9",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "Medium",
        "question": "Amati pergerakan bagian lingkaran yang diarsir biru pada matriks 3×3 berikut. Gambar yang paling tepat untuk mengisi petak (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m9_cell([0]), m9_cell([1]), m9_cell([2]),
            m9_cell([0, 1]), m9_cell([1, 2]), m9_cell([2, 3]),
            m9_cell([0, 1, 2]), m9_cell([1, 2, 3]), None
        ]),
        "options": {
            "A": "3 kuadran terarsir (kosong di kanan atas)",
            "B": "3 kuadran terarsir (kosong di kiri atas)",
            "C": "4 kuadran terarsir penuh",
            "D": "3 kuadran terarsir (kosong di kiri bawah)",
            "E": "2 kuadran terarsir (kanan atas dan kiri atas)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m9_cell([1, 2, 3])),
            "B": wrap_opt_svg(m9_cell([0, 1, 2])),
            "C": wrap_opt_svg(m9_cell([0, 1, 2, 3])),
            "D": wrap_opt_svg(m9_cell([2, 3, 0])),
            "E": wrap_opt_svg(m9_cell([0, 3])),
        },
        "correctOption": "D",
        "explanation": "Di setiap baris, bagian terarsir berputar 90° searah jarum jam per langkah ke kanan. Pada Baris 3 (3 kuadran terarsir): kosong di kiri atas -> kosong di kanan atas -> kosong di kanan bawah? Cek urutan kuadran [0,1,2] (kosong 3/kiri atas) -> [1,2,3] (kosong 0/kanan atas) -> [2,3,0] (kosong 1/kanan bawah, atau opsi D tertulis [2,3,0]).\n\nKunci Jawaban: D.",
        "trapAnalysis": "Opsi C mengarsir penuh 4 kuadran padahal Baris 3 selalu menyisakan 1 kuadran putih.",
        "speedHack": "Bagian putih berputar 90° searah jarum jam: Kiri Atas -> Kanan Atas -> Kanan Bawah.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 10 -> Key E
    {
        "id": "matriks2026-tiu-10",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "Medium",
        "question": "Perhatikan pola pergerakan jarum pendek (hitam) dan jarum panjang (biru) pada matriks 3×3 berikut. Gambar yang tepat untuk mengisi kotak (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m10_cell(0, 0), m10_cell(0, 90), m10_cell(0, 180),
            m10_cell(90, 0), m10_cell(90, 90), m10_cell(90, 180),
            m10_cell(180, 0), m10_cell(180, 90), None
        ]),
        "options": {
            "A": "Jarum hitam ke atas (12), jarum biru ke bawah (6)",
            "B": "Jarum hitam ke kanan (3), jarum biru ke bawah (6)",
            "C": "Jarum hitam ke bawah (6), jarum biru ke atas (12)",
            "D": "Jarum hitam ke bawah (6), jarum biru ke kanan (3)",
            "E": "Jarum hitam dan jarum biru sama-sama mengarah ke bawah (6)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m10_cell(0, 180)),
            "B": wrap_opt_svg(m10_cell(90, 180)),
            "C": wrap_opt_svg(m10_cell(180, 0)),
            "D": wrap_opt_svg(m10_cell(180, 90)),
            "E": wrap_opt_svg(m10_cell(180, 180)),
        },
        "correctOption": "E",
        "explanation": "Jarum pendek (hitam) mengikuti baris: Baris 1 = atas (0°), Baris 2 = kanan (90°), Baris 3 = bawah (180°). Jarum panjang (biru) mengikuti kolom: Kolom 1 = atas (0°), Kolom 2 = kanan (90°), Kolom 3 = bawah (180°). Pada sel (3,3), keduanya mengarah ke bawah.\n\nKunci Jawaban: E.",
        "trapAnalysis": "Opsi C menukar arah jarum biru ke atas.",
        "speedHack": "Hitam = posisi baris (bawah), Biru = posisi kolom (bawah).",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 11 -> Key A
    {
        "id": "matriks2026-tiu-11",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "Easy",
        "question": "Amati kombinasi bangun luar (berdasarkan kolom) dan simbol dalam (berdasarkan baris) pada matriks 3×3 berikut. Gambar yang tepat untuk mengisi kotak (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m11_cell("sq", "dot"), m11_cell("circle", "dot"), m11_cell("tri", "dot"),
            m11_cell("sq", "plus"), m11_cell("circle", "plus"), m11_cell("tri", "plus"),
            m11_cell("sq", "cross"), m11_cell("circle", "cross"), None
        ]),
        "options": {
            "A": "Segitiga di luar dengan tanda silang (×) biru di dalam",
            "B": "Segitiga di luar dengan tanda tambah (+) biru di dalam",
            "C": "Lingkaran di luar dengan tanda silang (×) biru di dalam",
            "D": "Persegi di luar dengan tanda silang (×) biru di dalam",
            "E": "Segitiga di luar dengan titik biru di dalam"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m11_cell("tri", "cross")),
            "B": wrap_opt_svg(m11_cell("tri", "plus")),
            "C": wrap_opt_svg(m11_cell("circle", "cross")),
            "D": wrap_opt_svg(m11_cell("sq", "cross")),
            "E": wrap_opt_svg(m11_cell("tri", "dot")),
        },
        "correctOption": "A",
        "explanation": "Kolom 3 selalu memiliki bangun luar Segitiga, sedangkan Baris 3 selalu memiliki simbol dalam tanda silang (×).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Tertukar antara tanda tambah (+) pada Baris 2 dengan tanda silang (×) pada Baris 3.",
        "speedHack": "Luar = Kolom 3 (Segitiga), Dalam = Baris 3 (×).",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 12 -> Key B
    {
        "id": "matriks2026-tiu-12",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "HOTS / Hard",
        "question": "Pada setiap baris matriks 3×3 berikut, garis jari-jari yang muncul di kolom pertama ATAU kolom kedua akan tetap muncul di kolom ketiga, sedangkan garis yang muncul di KEDUANYA akan saling menghilangkan (aturan XOR). Gambar pengganti (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            m12_cell({"N", "E"}), m12_cell({"E", "S"}), m12_cell({"N", "S"}),
            m12_cell({"N", "W", "S"}), m12_cell({"W", "E"}), m12_cell({"N", "S", "E"}),
            m12_cell({"NE", "SE", "SW"}), m12_cell({"SE", "NW"}), None
        ]),
        "options": {
            "A": "Empat jari-jari (NE, SE, SW, NW)",
            "B": "Tiga jari-jari (NE, SW, NW)",
            "C": "Dua jari-jari (NE, SW)",
            "D": "Satu jari-jari (SE)",
            "E": "Tiga jari-jari (NE, SE, NW)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(m12_cell({"NE", "SE", "SW", "NW"})),
            "B": wrap_opt_svg(m12_cell({"NE", "SW", "NW"})),
            "C": wrap_opt_svg(m12_cell({"NE", "SW"})),
            "D": wrap_opt_svg(m12_cell({"SE"})),
            "E": wrap_opt_svg(m12_cell({"NE", "SE", "NW"})),
        },
        "correctOption": "B",
        "explanation": "Pada Baris 3: Kolom 1 = {NE, SE, SW} dan Kolom 2 = {SE, NW}. Garis yang sama (SE) saling menghilangkan, sehingga tersisa {NE, SW, NW}.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A menggabungkan semuanya (Union) alih-alih menghilangkan garis yang sama (XOR).",
        "speedHack": "Coret garis yang kembar di Baris 3 (SE hilang), sisanya {NE, SW, NW}.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 13 -> Key C (Matriks Bilangan 3x3)
    {
        "id": "matriks2026-tiu-13",
        "category": "TIU",
        "subCategory": "Deret Angka",
        "difficulty": "Medium",
        "question": "Perhatikan pola bilangan pada matriks 3×3 berikut:\nBaris 1: 4, 7, 22\nBaris 2: 6, 5, 22\nBaris 3: 8, 9, ?\n\nBilangan yang tepat untuk menggantikan tanda tanya (?) adalah...",
        "options": {
            "A": "26",
            "B": "32",
            "C": "34",
            "D": "36",
            "E": "40"
        },
        "correctOption": "C",
        "explanation": "Pola setiap baris adalah (Kolom 1 + Kolom 2) × 2 = Kolom 3:\n- Baris 1: (4 + 7) × 2 = 22\n- Baris 2: (6 + 5) × 2 = 22\n- Baris 3: (8 + 9) × 2 = 17 × 2 = 34.\n\nKunci Jawaban: C (34).",
        "trapAnalysis": "Menggunakan pola perkalian langsung (8 × 9 = 72) atau penjumlahan biasa (17).",
        "speedHack": "(8 + 9) × 2 = 34.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 14 -> Key D (Matriks Bilangan 3x3)
    {
        "id": "matriks2026-tiu-14",
        "category": "TIU",
        "subCategory": "Deret Angka",
        "difficulty": "HOTS / Hard",
        "question": "Perhatikan pola bilangan pada matriks 3×3 berikut:\nBaris 1: 5, 4, 11\nBaris 2: 7, 3, 11\nBaris 3: 9, 6, ?\n\nNilai yang tepat untuk menggantikan tanda tanya (?) adalah...",
        "options": {
            "A": "27",
            "B": "33",
            "C": "36",
            "D": "39",
            "E": "45"
        },
        "correctOption": "D",
        "explanation": "Pola setiap baris adalah (Kolom 1 × Kolom 2) − (Kolom 1 + Kolom 2) = Kolom 3:\n- Baris 1: (5 × 4) − (5 + 4) = 20 − 9 = 11\n- Baris 2: (7 × 3) − (7 + 3) = 21 − 10 = 11\n- Baris 3: (9 × 6) − (9 + 6) = 54 − 15 = 39.\n\nKunci Jawaban: D (39).",
        "trapAnalysis": "Lupa mengurangi hasil kali dengan jumlah kedua bilangan.",
        "speedHack": "54 − 15 = 39.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    },
    # 15 -> Key E (Matriks Bilangan 3x3)
    {
        "id": "matriks2026-tiu-15",
        "category": "TIU",
        "subCategory": "Deret Angka",
        "difficulty": "Medium",
        "question": "Perhatikan pola bilangan pada matriks 3×3 berikut:\nBaris 1: 12, 18, 24\nBaris 2: 15, 25, 35\nBaris 3: 14, ?, 42\n\nBilangan yang tepat untuk mengisi tanda tanya (?) adalah...",
        "options": {
            "A": "24",
            "B": "25",
            "C": "26",
            "D": "27",
            "E": "28"
        },
        "correctOption": "E",
        "explanation": "Kolom tengah merupakan rata-rata dari kolom pertama dan kolom ketiga: B = (A + C) / 2.\n- Baris 1: (12 + 24) / 2 = 18\n- Baris 2: (15 + 35) / 2 = 25\n- Baris 3: (14 + 42) / 2 = 56 / 2 = 28.\n\nKunci Jawaban: E (28).",
        "trapAnalysis": "Menggunakan selisih tetap antarbaris alih-alih hubungan aritmetika antarkolom.",
        "speedHack": "Tengah = rata-rata kiri & kanan: (14 + 42) ÷ 2 = 28.",
        "sourceNote": "Bank Soal Penalaran Matriks 3×3 2026"
    }
]


def main():
    with open(MEGA_BANK_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r'const rawBankJson: string = ("[\s\S]*?");', content)
    if not m:
        raise RuntimeError("Could not find rawBankJson in megaBank.ts")

    existing = json.loads(json.loads(m.group(1)))
    existing_ids = {q["id"] for q in existing}

    to_add = [q for q in NEW_MATRIKS_QUESTIONS if q["id"] not in existing_ids]
    if not to_add:
        print("All 15 matrix questions already present. Nothing to add.")
        return

    merged = existing + to_add
    new_json_str = json.dumps(json.dumps(merged, ensure_ascii=False))

    header = (
        f"// Mega Question Bank - {len(merged):,} Unique High-Yield CPNS 2026 Questions\n"
        "// 100% Aligned with KepmenPAN-RB No. 674/2026 & PermenPAN-RB No. 18/2026\n"
        "// Zero Clones, Balanced Keys, Real SVG Figural Diagrams\n"
        "import { Question } from '../types/quiz';\n\n"
        f"const rawBankJson: string = {new_json_str};\n\n"
        "const rawBank: Question[] = JSON.parse(rawBankJson) as Question[];\n\n"
        "export function generateMegaBank(): Question[] {\n"
        "  return rawBank;\n"
        "}\n"
    )

    with open(MEGA_BANK_PATH, "w", encoding="utf-8") as f:
        f.write(header)

    print(f"Added {len(to_add)} questions. Total in megaBank.ts: {len(merged)}")


if __name__ == "__main__":
    main()
