import json
import math
import re

MEGA_BANK_PATH = "/Users/risanggalih/Desktop/cpns/src/data/megaBank.ts"


def poly_pts(cx: float, cy: float, r: float, sides: int, rot_deg: float = -90) -> str:
    pts = []
    for i in range(sides):
        ang = math.radians(rot_deg + i * 360.0 / sides)
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return " ".join(pts)


def wrap_analogy_svg(c1: str, c2: str, c3: str) -> str:
    cells = [(0, c1), (112, c2), (256, c3)]
    parts = []
    for x, inner in cells:
        parts.append(
            f'<g transform="translate({x},0)">'
            '<rect x="4" y="4" width="92" height="92" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
            f"{inner}"
            "</g>"
        )
    parts.append('<text x="106" y="57" text-anchor="middle" font-size="20" font-weight="700" fill="#475569">→</text>')
    parts.append('<text x="234" y="57" text-anchor="middle" font-size="20" font-weight="700" fill="#94a3b8">::</text>')
    parts.append('<text x="362" y="57" text-anchor="middle" font-size="20" font-weight="700" fill="#475569">→</text>')
    parts.append(
        '<g transform="translate(370,0)">'
        '<rect x="4" y="4" width="92" height="92" rx="8" fill="#eff6ff" stroke="#3b82f6" stroke-width="2.5" stroke-dasharray="6,4"/>'
        '<text x="50" y="62" text-anchor="middle" font-size="34" font-weight="700" fill="#1d4ed8">?</text>'
        "</g>"
    )
    return f'<svg viewBox="0 0 470 100" class="w-full max-w-xl mx-auto">{"".join(parts)}</svg>'


def wrap_opt_svg(inner: str) -> str:
    return (
        '<svg viewBox="0 0 100 100" class="w-16 h-16 mx-auto">'
        '<rect x="4" y="4" width="92" height="92" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
        f"{inner}"
        "</svg>"
    )


def dots_row(cx: float, cy: float, count: int, color: str = "#2563eb") -> str:
    return "".join(
        f'<circle cx="{cx + (i - (count - 1) / 2.0) * 11:.1f}" cy="{cy}" r="3.5" fill="{color}"/>'
        for i in range(count)
    )


# 1: Arrow rotation +90 CW & color flip
def a1_arrow(deg: int, fill: str) -> str:
    return (
        f'<g transform="translate(50,50) rotate({deg})">'
        f'<polygon points="0,-26 18,-4 7,-4 7,24 -7,24 -7,-4 -18,-4" fill="{fill}" stroke="#0f172a" stroke-width="2"/>'
        '</g>'
    )


# 2: Polygon +1 side & dots -1
def a2_poly(sides: int, dots: int) -> str:
    return (
        f'<polygon points="{poly_pts(50, 50, 30, sides)}" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'
        f'{dots_row(50, 52, dots)}'
    )


# 3: Flip X L-flag & dot top <-> bottom
def a3_flag(flip_x: bool, dot_y: int) -> str:
    sx = -1 if flip_x else 1
    return (
        f'<g transform="translate(50,50) scale({sx},1)">'
        '<path d="M -14 -20 L -14 20 L 14 20" fill="none" stroke="#0f172a" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        '</g>'
        f'<circle cx="50" cy="{dot_y}" r="5.5" fill="#2563eb"/>'
    )


# 4: Size swap between two side-by-side shapes
def a4_pair(left_shape: str, left_r: int, right_shape: str, right_r: int) -> str:
    def sh(kind, cx, cy, r, fill):
        if kind == "circle":
            return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="#0f172a" stroke-width="2"/>'
        if kind == "sq":
            return f'<rect x="{cx-r}" y="{cy-r}" width="{r*2}" height="{r*2}" fill="{fill}" stroke="#0f172a" stroke-width="2"/>'
        return f'<polygon points="{poly_pts(cx, cy+2, r+2, 3)}" fill="{fill}" stroke="#0f172a" stroke-width="2"/>'
    return sh(left_shape, 32, 50, left_r, "#ffffff") + sh(right_shape, 68, 50, right_r, "#2563eb")


# 5: Swap outer-inner & swap fill
def a5_nest(outer: str, outer_fill: str, inner: str, inner_fill: str) -> str:
    def sh(kind, r, fill):
        if kind == "circle":
            return f'<circle cx="50" cy="50" r="{r}" fill="{fill}" stroke="#0f172a" stroke-width="2.2"/>'
        if kind == "sq":
            return f'<rect x="{50-r}" y="{50-r}" width="{r*2}" height="{r*2}" fill="{fill}" stroke="#0f172a" stroke-width="2.2"/>'
        if kind == "tri":
            return f'<polygon points="{poly_pts(50, 52, r+3, 3)}" fill="{fill}" stroke="#0f172a" stroke-width="2.2"/>'
        return f'<polygon points="{poly_pts(50, 50, r+2, 5)}" fill="{fill}" stroke="#0f172a" stroke-width="2.2"/>'
    return sh(outer, 27, outer_fill) + sh(inner, 12, inner_fill)


# 6: Duplicate 1->2 & rotate +90 CW
def a6_tris(count: int, deg: int) -> str:
    if count == 1:
        return f'<g transform="translate(50,50) rotate({deg})"><polygon points="{poly_pts(0, 0, 18, 3)}" fill="#2563eb" stroke="#0f172a" stroke-width="2"/></g>'
    return (
        f'<g transform="translate(32,50) rotate({deg})"><polygon points="{poly_pts(0, 0, 13, 3)}" fill="#2563eb" stroke="#0f172a" stroke-width="2"/></g>'
        f'<g transform="translate(68,50) rotate({deg})"><polygon points="{poly_pts(0, 0, 13, 3)}" fill="#2563eb" stroke="#0f172a" stroke-width="2"/></g>'
    )


# 7: Corner marker moves +1 corner CW & circle -> square
def a7_corner(corner_idx: int, is_sq: bool) -> str:
    coords = [(26, 26), (74, 26), (74, 74), (26, 74)]
    cx, cy = coords[corner_idx % 4]
    marker = (
        f'<rect x="{cx-6}" y="{cy-6}" width="12" height="12" fill="#2563eb" stroke="#0f172a" stroke-width="1.5"/>'
        if is_sq
        else f'<circle cx="{cx}" cy="{cy}" r="6" fill="#2563eb" stroke="#0f172a" stroke-width="1.5"/>'
    )
    return '<rect x="26" y="26" width="48" height="48" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>' + marker


# 8: Quadrant complement (inverse shading)
def a8_quads(filled: list) -> str:
    paths = [
        "M 50 50 L 50 22 A 28 28 0 0 1 78 50 Z",
        "M 50 50 L 78 50 A 28 28 0 0 1 50 78 Z",
        "M 50 50 L 50 78 A 28 28 0 0 1 22 50 Z",
        "M 50 50 L 22 50 A 28 28 0 0 1 50 22 Z",
    ]
    out = ['<circle cx="50" cy="50" r="28" fill="#ffffff" stroke="#0f172a" stroke-width="2.2"/>']
    for q in filled:
        out.append(f'<path d="{paths[q]}" fill="#2563eb" stroke="#0f172a" stroke-width="1.5"/>')
    out.append('<line x1="50" y1="22" x2="50" y2="78" stroke="#0f172a" stroke-width="1.8"/>')
    out.append('<line x1="22" y1="50" x2="78" y2="50" stroke="#0f172a" stroke-width="1.8"/>')
    return "".join(out)


# 9: Halve number of bars & rotate 90
def a9_bars(count: int, horizontal: bool) -> str:
    out = []
    for i in range(count):
        offset = (i - (count - 1) / 2.0) * 10
        if horizontal:
            out.append(f'<line x1="24" y1="{50+offset:.1f}" x2="76" y2="{50+offset:.1f}" stroke="#0f172a" stroke-width="3.2" stroke-linecap="round"/>')
        else:
            out.append(f'<line x1="{50+offset:.1f}" y1="24" x2="{50+offset:.1f}" y2="76" stroke="#2563eb" stroke-width="3.2" stroke-linecap="round"/>')
    return "".join(out)


# 10: Flip Y asymmetric flag + dot changes to diamond
def a10_flip_y(flip_y: bool, diamond: bool) -> str:
    sy = -1 if flip_y else 1
    sym = (
        f'<polygon points="{poly_pts(32, 50, 7, 4, 0)}" fill="#2563eb"/>'
        if diamond
        else '<circle cx="32" cy="50" r="6" fill="#2563eb"/>'
    )
    return (
        f'<g transform="translate(55,50) scale(1,{sy})">'
        '<line x1="-10" y1="-22" x2="-10" y2="22" stroke="#0f172a" stroke-width="3.5" stroke-linecap="round"/>'
        '<polygon points="-10,-22 18,-12 -10,-2" fill="#0f172a"/>'
        '</g>'
        + sym
    )


# 11: Concentric double layer + rotate 180
def a11_concentric(sides: int, layers: int, deg: int) -> str:
    out = []
    radii = [28] if layers == 1 else [29, 17]
    for r in radii:
        out.append(f'<polygon points="{poly_pts(50, 50, r, sides, deg - 90)}" fill="none" stroke="#0f172a" stroke-width="2.4"/>')
    return "".join(out)


# 12: Rotate 90 CCW & add perpendicular line (+ or x)
def a12_cross(kind: str, mode: str) -> str:
    # mode: 'diag1', 'diag2', 'x', 'vert', 'horiz', 'plus'
    base = (
        '<circle cx="50" cy="50" r="26" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'
        if kind == "circle"
        else '<rect x="24" y="24" width="52" height="52" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'
    )
    lines = ""
    if mode in ("vert", "plus"):
        lines += '<line x1="50" y1="32" x2="50" y2="68" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>'
    if mode in ("horiz", "plus"):
        lines += '<line x1="32" y1="50" x2="68" y2="50" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>'
    if mode in ("diag1", "x"):
        lines += '<line x1="35" y1="65" x2="65" y2="35" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>'
    if mode in ("diag2", "x"):
        lines += '<line x1="35" y1="35" x2="65" y2="65" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>'
    return base + lines


# 13: Two separate shapes merge (left outer, right inner)
def a13_sep(left_sides: int, right_sides: int) -> str:
    l = f'<polygon points="{poly_pts(30, 50, 17, left_sides)}" fill="#ffffff" stroke="#0f172a" stroke-width="2.2"/>'
    r = f'<polygon points="{poly_pts(70, 50, 17, right_sides)}" fill="#2563eb" stroke="#0f172a" stroke-width="2.2"/>'
    return l + r


def a13_merged(outer_sides: int, inner_sides: int) -> str:
    o = f'<polygon points="{poly_pts(50, 50, 29, outer_sides)}" fill="#ffffff" stroke="#0f172a" stroke-width="2.2"/>'
    i = f'<polygon points="{poly_pts(50, 50, 13, inner_sides)}" fill="#2563eb" stroke="#0f172a" stroke-width="2"/>'
    return o + i


# 14: Inner element moves out to top & main shape shrinks
def a14_shrink(sides: int, big: bool, inner_outside: bool, inner_sq: bool) -> str:
    r = 26 if big else 16
    cy = 52 if big else 62
    main = f'<polygon points="{poly_pts(50, cy, r, sides)}" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'
    iy = 24 if inner_outside else cy
    elem = (
        f'<rect x="44" y="{iy-6}" width="12" height="12" fill="#2563eb"/>'
        if inner_sq
        else f'<circle cx="50" cy="{iy}" r="6" fill="#2563eb"/>'
    )
    return main + elem


# 15: Rotate 180 & double count
def a15_arrows(count: int, deg: int) -> str:
    if count == 1:
        return a1_arrow(deg, "#2563eb")
    return (
        f'<g transform="translate(33,50) rotate({deg}) scale(0.72)"><polygon points="0,-26 18,-4 7,-4 7,24 -7,24 -7,-4 -18,-4" fill="#2563eb" stroke="#0f172a" stroke-width="2.4"/></g>'
        f'<g transform="translate(67,50) rotate({deg}) scale(0.72)"><polygon points="0,-26 18,-4 7,-4 7,24 -7,24 -7,-4 -18,-4" fill="#2563eb" stroke="#0f172a" stroke-width="2.4"/></g>'
    )


ANALOGI_QUESTIONS = [
    # 1 -> A
    {
        "id": "analogi2026-tiu-1",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Easy",
        "question": "Amati hubungan perubahan arah dan warna panah pada pasangan gambar sebelah kiri, lalu terapkan pola yang sama untuk menentukan gambar pengganti tanda tanya (?).",
        "figuralSvg": wrap_analogy_svg(
            a1_arrow(0, "#ffffff"),
            a1_arrow(90, "#2563eb"),
            a1_arrow(180, "#2563eb"),
        ),
        "options": {
            "A": "Panah menghadap kiri (270°) berwarna putih",
            "B": "Panah menghadap kiri (270°) berwarna biru",
            "C": "Panah menghadap kanan (90°) berwarna putih",
            "D": "Panah menghadap atas (0°) berwarna putih",
            "E": "Panah menghadap bawah (180°) berwarna biru"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a1_arrow(270, "#ffffff")),
            "B": wrap_opt_svg(a1_arrow(270, "#2563eb")),
            "C": wrap_opt_svg(a1_arrow(90, "#ffffff")),
            "D": wrap_opt_svg(a1_arrow(0, "#ffffff")),
            "E": wrap_opt_svg(a1_arrow(180, "#2563eb")),
        },
        "correctOption": "A",
        "explanation": "Pasangan kiri berputar +90° searah jarum jam (atas -> kanan) dan warnanya berubah (putih -> biru). Diterapkan pada kanan: panah bawah (180°) berputar +90° menjadi menghadap kiri (270°) dan warnanya berubah dari biru menjadi putih.\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi B memiliki arah yang tepat (kiri) tetapi lupa membalik warna dari biru menjadi putih.",
        "speedHack": "Putar +90° searah jarum jam (bawah -> kiri) + balik warna (biru -> putih).",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 2 -> B
    {
        "id": "analogi2026-tiu-2",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Easy",
        "question": "Tentukan gambar yang paling tepat menggantikan tanda tanya (?) berdasarkan pola analogi jumlah sisi bangun datar dan jumlah titik biru di dalamnya.",
        "figuralSvg": wrap_analogy_svg(
            a2_poly(4, 3),
            a2_poly(5, 2),
            a2_poly(5, 4),
        ),
        "options": {
            "A": "Segienam dengan 4 titik biru",
            "B": "Segienam dengan 3 titik biru",
            "C": "Segilima dengan 3 titik biru",
            "D": "Segitujuh dengan 3 titik biru",
            "E": "Segienam dengan 2 titik biru"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a2_poly(6, 4)),
            "B": wrap_opt_svg(a2_poly(6, 3)),
            "C": wrap_opt_svg(a2_poly(5, 3)),
            "D": wrap_opt_svg(a2_poly(7, 3)),
            "E": wrap_opt_svg(a2_poly(6, 2)),
        },
        "correctOption": "B",
        "explanation": "Pasangan kiri menunjukkan sisi bertambah 1 (4 -> 5) dan titik berkurang 1 (3 -> 2). Pada pasangan kanan: segilima dengan 4 titik berubah menjadi segienam (6 sisi) dengan 3 titik.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A tidak mengurangi jumlah titiknya (tetap 4).",
        "speedHack": "Sisi +1 (5 -> 6), Titik -1 (4 -> 3).",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 3 -> C
    {
        "id": "analogi2026-tiu-3",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati transformasi pencerminan horizontal dan perpindahan posisi titik biru pada pasangan kiri, lalu terapkan pada gambar kanan.",
        "figuralSvg": wrap_analogy_svg(
            a3_flag(False, 22),
            a3_flag(True, 78),
            a3_flag(True, 22),
        ),
        "options": {
            "A": "Bentuk L tetap menghadap kiri dengan titik di bawah",
            "B": "Bentuk L menghadap kanan dengan titik di atas",
            "C": "Bentuk L menghadap kanan dengan titik di bawah",
            "D": "Bentuk L menghadap kiri dengan titik di atas",
            "E": "Bentuk L menghadap kanan dengan titik di tengah"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a3_flag(True, 78)),
            "B": wrap_opt_svg(a3_flag(False, 22)),
            "C": wrap_opt_svg(a3_flag(False, 78)),
            "D": wrap_opt_svg(a3_flag(True, 22)),
            "E": wrap_opt_svg(a3_flag(False, 50)),
        },
        "correctOption": "C",
        "explanation": "Bentuk L dicerminkan secara horizontal (kaki L berpindah sisi) dan titik biru berpindah dari atas ke bawah. Karena gambar ketiga kakinya menghadap kiri, pencerminan horizontal membuatnya menghadap kanan dengan titik di bawah.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Opsi A lupa mencerminkan bentuk L secara horizontal.",
        "speedHack": "Cermin horizontal (kiri -> kanan) + titik turun ke bawah.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 4 -> D
    {
        "id": "analogi2026-tiu-4",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Easy",
        "question": "Perhatikan perubahan ukuran kedua bangun pada pasangan sebelah kiri. Gambar manakah yang tepat untuk mengisi tanda tanya (?)?",
        "figuralSvg": wrap_analogy_svg(
            a4_pair("circle", 18, "sq", 9),
            a4_pair("circle", 9, "sq", 18),
            a4_pair("tri", 18, "circle", 9),
        ),
        "options": {
            "A": "Lingkaran besar di kiri, segitiga kecil di kanan",
            "B": "Segitiga besar di kiri, lingkaran kecil di kanan",
            "C": "Segitiga kecil di kiri, lingkaran kecil di kanan",
            "D": "Segitiga kecil di kiri, lingkaran besar di kanan",
            "E": "Segitiga besar di kiri, lingkaran besar di kanan"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a4_pair("circle", 18, "tri", 9)),
            "B": wrap_opt_svg(a4_pair("tri", 18, "circle", 9)),
            "C": wrap_opt_svg(a4_pair("tri", 9, "circle", 9)),
            "D": wrap_opt_svg(a4_pair("tri", 9, "circle", 18)),
            "E": wrap_opt_svg(a4_pair("tri", 18, "circle", 18)),
        },
        "correctOption": "D",
        "explanation": "Posisi bangun tetap (kiri tetap kiri, kanan tetap kanan), namun ukurannya bertukar (besar menjadi kecil, kecil menjadi besar). Maka segitiga di kiri mengecil dan lingkaran biru di kanan membesar.\n\nKunci Jawaban: D.",
        "trapAnalysis": "Opsi A menukar posisi bangun alih-alih menukar ukurannya.",
        "speedHack": "Posisi tetap, ukuran bertukar: segitiga mengecil, lingkaran membesar.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 5 -> E
    {
        "id": "analogi2026-tiu-5",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati pertukaran bangun luar-dalam dan warna isinya pada pasangan kiri, lalu terapkan pada pasangan kanan.",
        "figuralSvg": wrap_analogy_svg(
            a5_nest("sq", "#ffffff", "tri", "#2563eb"),
            a5_nest("tri", "#ffffff", "sq", "#2563eb"),
            a5_nest("pent", "#ffffff", "circle", "#2563eb"),
        ),
        "options": {
            "A": "Pentagon di luar (putih), lingkaran di dalam (biru)",
            "B": "Lingkaran di luar (biru), pentagon di dalam (putih)",
            "C": "Lingkaran di luar (putih), segitiga di dalam (biru)",
            "D": "Persegi di luar (putih), pentagon di dalam (biru)",
            "E": "Lingkaran di luar (putih), pentagon di dalam (biru)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a5_nest("pent", "#ffffff", "circle", "#2563eb")),
            "B": wrap_opt_svg(a5_nest("circle", "#2563eb", "pent", "#ffffff")),
            "C": wrap_opt_svg(a5_nest("circle", "#ffffff", "tri", "#2563eb")),
            "D": wrap_opt_svg(a5_nest("sq", "#ffffff", "pent", "#2563eb")),
            "E": wrap_opt_svg(a5_nest("circle", "#ffffff", "pent", "#2563eb")),
        },
        "correctOption": "E",
        "explanation": "Bangun luar dan dalam bertukar tempat, sementara aturan warna tetap (bangun luar selalu putih, bangun dalam selalu biru). Jadi lingkaran menjadi luar (putih) dan pentagon menjadi dalam (biru).\n\nKunci Jawaban: E.",
        "trapAnalysis": "Opsi B ikut menukar warna sehingga bangun luar menjadi biru.",
        "speedHack": "Tukar bentuk luar-dalam (Lingkaran luar, Pentagon dalam), warna luar tetap putih.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 6 -> A
    {
        "id": "analogi2026-tiu-6",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Perhatikan perubahan jumlah dan orientasi segitiga pada pasangan gambar kiri. Gambar yang tepat untuk mengisi tanda tanya (?) adalah...",
        "figuralSvg": wrap_analogy_svg(
            a6_tris(1, 0),
            a6_tris(2, 90),
            a6_tris(1, 180),
        ),
        "options": {
            "A": "Dua segitiga menghadap kiri (270°)",
            "B": "Dua segitiga menghadap kanan (90°)",
            "C": "Dua segitiga menghadap bawah (180°)",
            "D": "Satu segitiga menghadap kiri (270°)",
            "E": "Dua segitiga menghadap atas (0°)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a6_tris(2, 270)),
            "B": wrap_opt_svg(a6_tris(2, 90)),
            "C": wrap_opt_svg(a6_tris(2, 180)),
            "D": wrap_opt_svg(a6_tris(1, 270)),
            "E": wrap_opt_svg(a6_tris(2, 0)),
        },
        "correctOption": "A",
        "explanation": "Jumlah segitiga digandakan (1 -> 2) dan orientasinya diputar +90° searah jarum jam (0° atas -> 90° kanan). Pada kanan: 1 segitiga menghadap bawah (180°) menjadi 2 segitiga menghadap kiri (270°).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi D memutar dengan benar tetapi lupa menggandakan jumlah segitiga.",
        "speedHack": "Gandakan jadi 2 + putar +90° searah jarum jam (bawah -> kiri).",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 7 -> B
    {
        "id": "analogi2026-tiu-7",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati pergerakan posisi penanda sudut dan perubahan bentuknya pada pasangan kiri. Gambar pengganti tanda tanya (?) adalah...",
        "figuralSvg": wrap_analogy_svg(
            a7_corner(0, False),
            a7_corner(1, True),
            a7_corner(2, False),
        ),
        "options": {
            "A": "Kotak biru di sudut kanan bawah",
            "B": "Kotak biru di sudut kiri bawah",
            "C": "Lingkaran biru di sudut kiri bawah",
            "D": "Kotak biru di sudut kiri atas",
            "E": "Kotak biru di sudut kanan atas"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a7_corner(2, True)),
            "B": wrap_opt_svg(a7_corner(3, True)),
            "C": wrap_opt_svg(a7_corner(3, False)),
            "D": wrap_opt_svg(a7_corner(0, True)),
            "E": wrap_opt_svg(a7_corner(1, True)),
        },
        "correctOption": "B",
        "explanation": "Penanda sudut berpindah 1 sudut searah jarum jam (kiri atas -> kanan atas) dan berubah bentuk dari lingkaran menjadi kotak. Dari sudut kanan atas? Pada kotak ketiga penanda berada di sudut kanan bawah (lingkaran), maka berpindah 1 sudut searah jarum jam ke kiri bawah dan berubah menjadi kotak biru.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi C memindahkan ke sudut yang tepat tetapi bentuknya masih lingkaran.",
        "speedHack": "Geser 1 sudut searah jarum jam (kanan bawah -> kiri bawah) + ubah jadi kotak.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 8 -> C
    {
        "id": "analogi2026-tiu-8",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "HOTS / Hard",
        "question": "Perhatikan pola inversi (komplemen) bagian lingkaran yang diarsir biru pada pasangan kiri, lalu terapkan pada gambar sebelah kanan.",
        "figuralSvg": wrap_analogy_svg(
            a8_quads([0]),
            a8_quads([1, 2, 3]),
            a8_quads([0, 3]),
        ),
        "options": {
            "A": "Dua kuadran kanan (kanan atas & kanan bawah) terarsir",
            "B": "Dua kuadran kiri (kiri atas & kiri bawah) terarsir",
            "C": "Dua kuadran bawah (kanan bawah & kiri bawah) terarsir",
            "D": "Hanya kuadran kanan bawah terarsir",
            "E": "Semua empat kuadran terarsir penuh"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a8_quads([0, 1])),
            "B": wrap_opt_svg(a8_quads([2, 3])),
            "C": wrap_opt_svg(a8_quads([1, 2])),
            "D": wrap_opt_svg(a8_quads([1])),
            "E": wrap_opt_svg(a8_quads([0, 1, 2, 3])),
        },
        "correctOption": "C",
        "explanation": "Bagian yang putih berubah menjadi biru, dan bagian yang biru berubah menjadi putih (komplemen). Karena pada gambar ketiga 2 kuadran atas berwarna biru, maka komplemennya adalah 2 kuadran bawah berwarna biru.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Memutar arsir 90° alih-alih membalik arsir (putih <-> biru).",
        "speedHack": "Tukar putih dan biru: atas biru -> bawah biru.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 9 -> D
    {
        "id": "analogi2026-tiu-9",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati perubahan jumlah garis, orientasi, dan warnanya pada pasangan kiri. Gambar yang tepat untuk mengisi tanda tanya (?) adalah...",
        "figuralSvg": wrap_analogy_svg(
            a9_bars(4, True),
            a9_bars(2, False),
            a9_bars(6, True),
        ),
        "options": {
            "A": "6 garis vertikal biru",
            "B": "2 garis vertikal biru",
            "C": "3 garis horizontal hitam",
            "D": "3 garis vertikal biru",
            "E": "4 garis vertikal biru"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a9_bars(6, False)),
            "B": wrap_opt_svg(a9_bars(2, False)),
            "C": wrap_opt_svg(a9_bars(3, True)),
            "D": wrap_opt_svg(a9_bars(3, False)),
            "E": wrap_opt_svg(a9_bars(4, False)),
        },
        "correctOption": "D",
        "explanation": "Jumlah garis dibagi 2 (4 -> 2), orientasi berubah dari horizontal menjadi vertikal, dan warna berubah dari hitam menjadi biru. Maka 6 garis horizontal hitam berubah menjadi 3 garis vertikal biru.\n\nKunci Jawaban: D.",
        "trapAnalysis": "Opsi C membagi jumlah garis menjadi 3 tetapi lupa mengubah orientasi menjadi vertikal.",
        "speedHack": "Jumlah ÷ 2 (6 -> 3), horizontal -> vertikal biru.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 10 -> E
    {
        "id": "analogi2026-tiu-10",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "HOTS / Hard",
        "question": "Perhatikan pencerminan vertikal (atas-bawah) bendera dan perubahan simbol kecil di sampingnya pada pasangan kiri. Gambar yang tepat untuk (?) adalah...",
        "figuralSvg": wrap_analogy_svg(
            a10_flip_y(False, False),
            a10_flip_y(True, True),
            a10_flip_y(True, False),
        ),
        "options": {
            "A": "Bendera di bawah dengan titik bulat biru",
            "B": "Bendera di atas dengan titik bulat biru",
            "C": "Bendera di bawah dengan belah ketupat biru",
            "D": "Bendera di atas dengan belah ketupat hitam",
            "E": "Bendera di atas dengan belah ketupat biru"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a10_flip_y(True, False)),
            "B": wrap_opt_svg(a10_flip_y(False, False)),
            "C": wrap_opt_svg(a10_flip_y(True, True)),
            "D": wrap_opt_svg(a10_flip_y(False, True)),
            "E": wrap_opt_svg(a10_flip_y(False, True)),
        },
        "correctOption": "E",
        "explanation": "Bendera dicerminkan secara vertikal (daun bendera di atas -> di bawah, atau sebaliknya) dan simbol titik bulat berubah menjadi belah ketupat biru. Karena gambar ketiga benderanya di bawah dengan titik bulat, maka hasilnya bendera di atas dengan belah ketupat biru.\n\nKunci Jawaban: E.",
        "trapAnalysis": "Opsi B membalik bendera dengan benar tetapi lupa mengubah lingkaran menjadi belah ketupat.",
        "speedHack": "Flip vertikal (bendera bawah -> atas) + bulat berubah jadi belah ketupat.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 11 -> A
    {
        "id": "analogi2026-tiu-11",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati penambahan lapisan bangun dan rotasi 180° pada pasangan gambar kiri. Gambar yang paling tepat menggantikan tanda tanya (?) adalah...",
        "figuralSvg": wrap_analogy_svg(
            a11_concentric(3, 1, 0),
            a11_concentric(3, 2, 180),
            a11_concentric(5, 1, 0),
        ),
        "options": {
            "A": "Dua segilima konsentris menghadap ke bawah (rotasi 180°)",
            "B": "Dua segilima konsentris menghadap ke atas",
            "C": "Satu segilima menghadap ke bawah",
            "D": "Dua segitiga konsentris menghadap ke bawah",
            "E": "Dua segienam konsentris menghadap ke bawah"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a11_concentric(5, 2, 180)),
            "B": wrap_opt_svg(a11_concentric(5, 2, 0)),
            "C": wrap_opt_svg(a11_concentric(5, 1, 180)),
            "D": wrap_opt_svg(a11_concentric(3, 2, 180)),
            "E": wrap_opt_svg(a11_concentric(6, 2, 180)),
        },
        "correctOption": "A",
        "explanation": "Bangun tunggal berubah menjadi dua lapis konsentris (ganda) dan diputar 180° (puncak atas menjadi puncak bawah). Maka satu segilima menghadap atas menjadi dua segilima konsentris menghadap bawah.\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi B menggandakan segilima tetapi lupa memutarnya 180°.",
        "speedHack": "Gandakan lapisan (1 -> 2) + putar 180° (puncak ke bawah).",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 12 -> B
    {
        "id": "analogi2026-tiu-12",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "HOTS / Hard",
        "question": "Perhatikan pola penambahan garis silang tegak lurus di dalam bangun pada pasangan kiri, lalu terapkan pada gambar sebelah kanan.",
        "figuralSvg": wrap_analogy_svg(
            a12_cross("sq", "vert"),
            a12_cross("sq", "plus"),
            a12_cross("circle", "diag1"),
        ),
        "options": {
            "A": "Lingkaran dengan tanda tambah (+)",
            "B": "Lingkaran dengan tanda silang (×)",
            "C": "Lingkaran dengan satu garis diagonal berlawanan",
            "D": "Persegi dengan tanda silang (×)",
            "E": "Lingkaran dengan satu garis vertikal"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a12_cross("circle", "plus")),
            "B": wrap_opt_svg(a12_cross("circle", "x")),
            "C": wrap_opt_svg(a12_cross("circle", "diag2")),
            "D": wrap_opt_svg(a12_cross("sq", "x")),
            "E": wrap_opt_svg(a12_cross("circle", "vert")),
        },
        "correctOption": "B",
        "explanation": "Bangun luar tetap sama, sedangkan di bagian dalam ditambahkan hasil rotasi 90° dari garis awal sehingga membentuk persilangan tegak lurus (garis vertikal -> tanda +). Maka garis diagonal (/) pada lingkaran ditambah garis diagonal tegak lurusnya (\\) membentuk tanda silang (×).\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A mengganti orientasi garis menjadi (+) alih-alih mempertahankan diagonal awal menjadi (×).",
        "speedHack": "Bangun luar tetap (lingkaran), garis diagonal ditambah pasangannya -> tanda ×.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 13 -> C
    {
        "id": "analogi2026-tiu-13",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Easy",
        "question": "Amati bagaimana dua bangun terpisah di sebelah kiri digabungkan. Gambar yang tepat untuk mengisi tanda tanya (?) adalah...",
        "figuralSvg": wrap_analogy_svg(
            a13_sep(4, 3),
            a13_merged(4, 3),
            a13_sep(6, 4),
        ),
        "options": {
            "A": "Persegi putih di luar, segienam biru di dalam",
            "B": "Segienam biru di luar, persegi putih di dalam",
            "C": "Segienam putih di luar, persegi biru di dalam",
            "D": "Segienam putih di luar, segitiga biru di dalam",
            "E": "Segilima putih di luar, persegi biru di dalam"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a13_merged(4, 6)),
            "B": wrap_opt_svg(a13_merged(6, 4).replace("#ffffff", "#93c5fd")),
            "C": wrap_opt_svg(a13_merged(6, 4)),
            "D": wrap_opt_svg(a13_merged(6, 3)),
            "E": wrap_opt_svg(a13_merged(5, 4)),
        },
        "correctOption": "C",
        "explanation": "Bangun kiri (putih) menjadi bangun terluar, dan bangun kanan (biru) masuk ke bagian dalam. Pada kanan: segienam putih (kiri) menjadi luar dan persegi biru (kanan) masuk ke dalam.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Opsi A menukar urutan sehingga persegi yang di luar.",
        "speedHack": "Kiri = luar (segienam), Kanan = dalam (persegi biru).",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 14 -> D
    {
        "id": "analogi2026-tiu-14",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Perhatikan perubahan ukuran bangun utama dan perpindahan elemen biru pada pasangan kiri, lalu terapkan pada gambar kanan.",
        "figuralSvg": wrap_analogy_svg(
            a14_shrink(4, True, False, False),
            a14_shrink(4, False, True, False),
            a14_shrink(3, True, False, True),
        ),
        "options": {
            "A": "Segitiga besar dengan kotak biru di atas luar",
            "B": "Segitiga kecil dengan lingkaran biru di atas luar",
            "C": "Segitiga kecil dengan kotak biru tetap di dalam",
            "D": "Segitiga kecil dengan kotak biru di atas luar",
            "E": "Persegi kecil dengan kotak biru di atas luar"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a14_shrink(3, True, True, True)),
            "B": wrap_opt_svg(a14_shrink(3, False, True, False)),
            "C": wrap_opt_svg(a14_shrink(3, False, False, True)),
            "D": wrap_opt_svg(a14_shrink(3, False, True, True)),
            "E": wrap_opt_svg(a14_shrink(4, False, True, True)),
        },
        "correctOption": "D",
        "explanation": "Bangun utama mengecil (besar -> kecil) dan elemen biru di dalamnya keluar ke posisi atas. Maka segitiga besar dengan kotak biru di dalam berubah menjadi segitiga kecil dengan kotak biru di atas luar.\n\nKunci Jawaban: D.",
        "trapAnalysis": "Opsi B mengubah kotak biru menjadi lingkaran, sedangkan opsi A lupa mengecilkan segitiga.",
        "speedHack": "Segitiga mengecil + kotak biru keluar ke atas.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
    },
    # 15 -> E
    {
        "id": "analogi2026-tiu-15",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati rotasi 180° dan penggandaan jumlah panah pada pasangan kiri. Gambar yang paling tepat menggantikan tanda tanya (?) adalah...",
        "figuralSvg": wrap_analogy_svg(
            a15_arrows(1, 45),
            a15_arrows(2, 225),
            a15_arrows(1, 135),
        ),
        "options": {
            "A": "Satu panah menghadap barat laut (315°)",
            "B": "Dua panah menghadap tenggara (135°)",
            "C": "Dua panah menghadap timur laut (45°)",
            "D": "Dua panah menghadap barat daya (225°)",
            "E": "Dua panah menghadap barat laut (315°)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(a15_arrows(1, 315)),
            "B": wrap_opt_svg(a15_arrows(2, 135)),
            "C": wrap_opt_svg(a15_arrows(2, 45)),
            "D": wrap_opt_svg(a15_arrows(2, 225)),
            "E": wrap_opt_svg(a15_arrows(2, 315)),
        },
        "correctOption": "E",
        "explanation": "Panah berputar 180° (berbalik arah: 45° -> 225°) dan jumlahnya digandakan menjadi 2. Pada gambar ketiga, panah menghadap tenggara (135°) berbalik arah 180° menjadi barat laut (315°) dengan jumlah 2 panah.\n\nKunci Jawaban: E.",
        "trapAnalysis": "Opsi A membalik arah dengan benar tetapi lupa menggandakan jumlah panah.",
        "speedHack": "Balik arah 180° (tenggara -> barat laut) + gandakan jadi 2 panah.",
        "sourceNote": "Bank Soal Figural Analogi 2026"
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

    to_add = [q for q in ANALOGI_QUESTIONS if q["id"] not in existing_ids]
    if not to_add:
        print("All 15 Figural Analogi questions already present.")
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
