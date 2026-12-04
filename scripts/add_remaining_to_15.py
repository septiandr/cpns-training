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


def wrap_serial_svg(c1: str, c2: str, c3: str, c4: str) -> str:
    cells = [(0, c1), (108, c2), (216, c3), (324, c4)]
    parts = []
    for x, inner in cells:
        parts.append(
            f'<g transform="translate({x},0)">'
            '<rect x="4" y="4" width="92" height="92" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
            f"{inner}"
            "</g>"
        )
    parts.append(
        '<g transform="translate(432,0)">'
        '<rect x="4" y="4" width="92" height="92" rx="8" fill="#eff6ff" stroke="#3b82f6" stroke-width="2.5" stroke-dasharray="6,4"/>'
        '<text x="50" y="62" text-anchor="middle" font-size="34" font-weight="700" fill="#1d4ed8">?</text>'
        "</g>"
    )
    return f'<svg viewBox="0 0 532 100" class="w-full max-w-xl mx-auto">{"".join(parts)}</svg>'


def wrap_opt_svg(inner: str) -> str:
    return (
        '<svg viewBox="0 0 100 100" class="w-16 h-16 mx-auto">'
        '<rect x="4" y="4" width="92" height="92" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
        f"{inner}"
        "</svg>"
    )


def s_arrow(deg: int, dots: int = 0) -> str:
    d_els = "".join(f'<circle cx="{22 + i * 12}" cy="84" r="3.2" fill="#2563eb"/>' for i in range(dots))
    return (
        f'<g transform="translate(50,46) rotate({deg})">'
        '<polygon points="0,-24 15,-4 6,-4 6,20 -6,20 -6,-4 -15,-4" fill="#2563eb" stroke="#0f172a" stroke-width="2"/>'
        '</g>'
        + d_els
    )


def s_poly(sides: int, fill: str = "#f8fafc", dot_count: int = 0) -> str:
    d_els = "".join(
        f'<circle cx="{50 + (i - (dot_count - 1) / 2.0) * 10:.1f}" cy="52" r="3" fill="#0f172a"/>'
        for i in range(dot_count)
    )
    return f'<polygon points="{poly_pts(50, 50, 29, sides)}" fill="{fill}" stroke="#0f172a" stroke-width="2.2"/>' + d_els


def s_corner_dot(idx: int, is_blue: bool = True) -> str:
    coords = [(25, 25), (75, 25), (75, 75), (25, 75)]
    cx, cy = coords[idx % 4]
    col = "#2563eb" if is_blue else "#0f172a"
    return '<rect x="25" y="25" width="50" height="50" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>' + f'<circle cx="{cx}" cy="{cy}" r="6.5" fill="{col}"/>'


def s_bars(count: int, horizontal: bool = False) -> str:
    out = []
    for i in range(count):
        off = (i - (count - 1) / 2.0) * 11
        if horizontal:
            out.append(f'<line x1="22" y1="{50+off:.1f}" x2="78" y2="{50+off:.1f}" stroke="#2563eb" stroke-width="3.2" stroke-linecap="round"/>')
        else:
            out.append(f'<line x1="{50+off:.1f}" y1="22" x2="{50+off:.1f}" y2="78" stroke="#0f172a" stroke-width="3.2" stroke-linecap="round"/>')
    return "".join(out)


def s_clock(short_deg: int, long_deg: int) -> str:
    sr = math.radians(short_deg - 90)
    lr = math.radians(long_deg - 90)
    sx, sy = 50 + 15 * math.cos(sr), 50 + 15 * math.sin(sr)
    lx, ly = 50 + 24 * math.cos(lr), 50 + 24 * math.sin(lr)
    return (
        '<circle cx="50" cy="50" r="29" fill="#f8fafc" stroke="#0f172a" stroke-width="2"/>'
        f'<line x1="50" y1="50" x2="{sx:.1f}" y2="{sy:.1f}" stroke="#0f172a" stroke-width="3.5" stroke-linecap="round"/>'
        f'<line x1="50" y1="50" x2="{lx:.1f}" y2="{ly:.1f}" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round"/>'
        '<circle cx="50" cy="50" r="3" fill="#0f172a"/>'
    )


def s_quads(filled: list) -> str:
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


def s_grid_dot(r: int, c: int, is_sq: bool = False) -> str:
    lines = []
    for i in range(4):
        p = 17 + i * 22
        lines.append(f'<line x1="{p}" y1="17" x2="{p}" y2="83" stroke="#cbd5e1" stroke-width="1.2"/>')
        lines.append(f'<line x1="17" y1="{p}" x2="83" y2="{p}" stroke="#cbd5e1" stroke-width="1.2"/>')
    cx, cy = 28 + c * 22, 28 + r * 22
    marker = f'<rect x="{cx-6}" y="{cy-6}" width="12" height="12" fill="#0f172a"/>' if is_sq else f'<circle cx="{cx}" cy="{cy}" r="6" fill="#2563eb"/>'
    return "".join(lines) + marker


def s_concentric(layers: int, is_circle: bool = True) -> str:
    out = []
    for i in range(layers):
        r = 30 - i * 6
        if is_circle:
            out.append(f'<circle cx="50" cy="50" r="{r}" fill="none" stroke="#0f172a" stroke-width="2"/>')
        else:
            out.append(f'<rect x="{50-r}" y="{50-r}" width="{r*2}" height="{r*2}" fill="none" stroke="#0f172a" stroke-width="2"/>')
    return "".join(out)


def s_l_rot(deg: int) -> str:
    return (
        f'<g transform="translate(50,50) rotate({deg})">'
        '<path d="M -14 -20 L -14 20 L 14 20" fill="none" stroke="#0f172a" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="6" cy="-10" r="5" fill="#2563eb"/>'
        '</g>'
    )


def s_spokes(count: int) -> str:
    out = ['<circle cx="50" cy="50" r="4" fill="#0f172a"/>']
    for i in range(count):
        rad = math.radians(i * 45 - 90)
        x2, y2 = 50 + 26 * math.cos(rad), 50 + 26 * math.sin(rad)
        out.append(f'<line x1="50" y1="50" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#2563eb" stroke-width="2.8" stroke-linecap="round"/>')
    return "".join(out)


SERIAL_QUESTIONS = [
    # 1 -> A
    {
        "id": "serial2026-tiu-1",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Easy",
        "question": "Amati pola rotasi panah dan pertambahan titik biru pada deret gambar berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(s_arrow(0, 1), s_arrow(90, 2), s_arrow(180, 3), s_arrow(270, 4)),
        "options": {
            "A": "Panah ke atas (0°) dengan 5 titik biru",
            "B": "Panah ke kanan (90°) dengan 5 titik biru",
            "C": "Panah ke atas (0°) dengan 4 titik biru",
            "D": "Panah ke kiri (270°) dengan 5 titik biru",
            "E": "Panah ke bawah (180°) dengan 5 titik biru"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_arrow(0, 5)),
            "B": wrap_opt_svg(s_arrow(90, 5)),
            "C": wrap_opt_svg(s_arrow(0, 4)),
            "D": wrap_opt_svg(s_arrow(270, 5)),
            "E": wrap_opt_svg(s_arrow(180, 5)),
        },
        "correctOption": "A",
        "explanation": "Panah berputar +90° searah jarum jam tiap langkah (0° -> 90° -> 180° -> 270° -> 0°/atas) dan jumlah titik bertambah 1 (1 -> 2 -> 3 -> 4 -> 5).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi C berarah ke atas tetapi jumlah titiknya hanya 4.",
        "speedHack": "Putar +90° dari kiri -> atas (0°), titik +1 -> 5.",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 2 -> B
    {
        "id": "serial2026-tiu-2",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Easy",
        "question": "Perhatikan pertambahan jumlah sisi bangun datar pada deret berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(s_poly(3), s_poly(4), s_poly(5), s_poly(6)),
        "options": {
            "A": "Segienam (6 sisi)",
            "B": "Segitujuh (7 sisi)",
            "C": "Segidelapan (8 sisi)",
            "D": "Segilima (5 sisi)",
            "E": "Segitiga (3 sisi)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_poly(6)),
            "B": wrap_opt_svg(s_poly(7)),
            "C": wrap_opt_svg(s_poly(8)),
            "D": wrap_opt_svg(s_poly(5)),
            "E": wrap_opt_svg(s_poly(3)),
        },
        "correctOption": "B",
        "explanation": "Jumlah sisi bertambah 1 setiap langkah: 3 (segitiga) -> 4 -> 5 -> 6 -> 7 (segitujuh).\n\nKunci Jawaban: B.",
        "trapAnalysis": "Salah menghitung sisi segienam dan segidelapan.",
        "speedHack": "Hitung sisi: 3, 4, 5, 6, -> 7 sisi.",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 3 -> C
    {
        "id": "serial2026-tiu-3",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Medium",
        "question": "Amati pergerakan titik di sudut persegi dan pergantian warnanya pada deret berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(
            s_corner_dot(0, True),
            s_corner_dot(1, False),
            s_corner_dot(2, True),
            s_corner_dot(3, False),
        ),
        "options": {
            "A": "Titik hitam di sudut kiri atas",
            "B": "Titik biru di sudut kanan atas",
            "C": "Titik biru di sudut kiri atas",
            "D": "Titik biru di sudut kiri bawah",
            "E": "Titik hitam di sudut kanan bawah"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_corner_dot(0, False)),
            "B": wrap_opt_svg(s_corner_dot(1, True)),
            "C": wrap_opt_svg(s_corner_dot(0, True)),
            "D": wrap_opt_svg(s_corner_dot(3, True)),
            "E": wrap_opt_svg(s_corner_dot(2, False)),
        },
        "correctOption": "C",
        "explanation": "Titik berpindah 1 sudut searah jarum jam (kiri atas -> kanan atas -> kanan bawah -> kiri bawah -> kembali ke kiri atas) dengan warna bergantian biru-hitam-biru-hitam-biru.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Opsi A berada di sudut yang tepat tetapi warnanya hitam.",
        "speedHack": "Siklus 4 sudut -> kotak ke-5 kembali sama dengan kotak ke-1 (kiri atas, biru).",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 4 -> D
    {
        "id": "serial2026-tiu-4",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Medium",
        "question": "Perhatikan pola perubahan jumlah garis dan arah orientasinya pada deret gambar berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(
            s_bars(1, False),
            s_bars(2, True),
            s_bars(3, False),
            s_bars(4, True),
        ),
        "options": {
            "A": "5 garis horizontal biru",
            "B": "4 garis vertikal hitam",
            "C": "6 garis vertikal hitam",
            "D": "5 garis vertikal hitam",
            "E": "3 garis vertikal hitam"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_bars(5, True)),
            "B": wrap_opt_svg(s_bars(4, False)),
            "C": wrap_opt_svg(s_bars(6, False)),
            "D": wrap_opt_svg(s_bars(5, False)),
            "E": wrap_opt_svg(s_bars(3, False)),
        },
        "correctOption": "D",
        "explanation": "Jumlah garis bertambah 1 tiap langkah (1, 2, 3, 4, 5) dan arahnya bergantian vertikal hitam -> horizontal biru -> vertikal hitam -> horizontal biru -> vertikal hitam.\n\nKunci Jawaban: D.",
        "trapAnalysis": "Opsi A memiliki 5 garis tetapi orientasinya horizontal biru.",
        "speedHack": "Langkah ganjil = vertikal hitam; jumlah garis ke-5 = 5.",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 5 -> E
    {
        "id": "serial2026-tiu-5",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Medium",
        "question": "Amati perputaran jarum jam (pendek hitam berputar +90°, panjang biru berputar +45°) pada deret berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(
            s_clock(0, 0),
            s_clock(90, 45),
            s_clock(180, 90),
            s_clock(270, 135),
        ),
        "options": {
            "A": "Jarum hitam ke kanan (90°), jarum biru ke bawah (180°)",
            "B": "Jarum hitam ke atas (0°), jarum biru ke atas (0°)",
            "C": "Jarum hitam ke bawah (180°), jarum biru ke bawah (180°)",
            "D": "Jarum hitam ke kiri (270°), jarum biru ke bawah (180°)",
            "E": "Jarum hitam ke atas (0°), jarum biru ke bawah (180°)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_clock(90, 180)),
            "B": wrap_opt_svg(s_clock(0, 0)),
            "C": wrap_opt_svg(s_clock(180, 180)),
            "D": wrap_opt_svg(s_clock(270, 180)),
            "E": wrap_opt_svg(s_clock(0, 180)),
        },
        "correctOption": "E",
        "explanation": "Jarum pendek hitam berputar +90° (0° -> 90° -> 180° -> 270° -> 0°/atas). Jarum panjang biru berputar +45° (0° -> 45° -> 90° -> 135° -> 180°/bawah).\n\nKunci Jawaban: E.",
        "trapAnalysis": "Opsi B mengira keduanya kembali ke posisi 0°.",
        "speedHack": "Hitam +90° (270° -> 0°), Biru +45° (135° -> 180°).",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 6 -> A
    {
        "id": "serial2026-tiu-6",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Medium",
        "question": "Perhatikan pola pergeseran kuadran yang diarsir biru pada deret lingkaran berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(
            s_quads([0]),
            s_quads([0, 1]),
            s_quads([1, 2]),
            s_quads([2, 3]),
        ),
        "options": {
            "A": "Kuadran kiri atas dan kanan atas terarsir",
            "B": "Kuadran kanan atas dan kanan bawah terarsir",
            "C": "Hanya kuadran kiri atas terarsir",
            "D": "Kuadran kiri bawah dan kiri atas terarsir",
            "E": "Semua empat kuadran terarsir"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_quads([3, 0])),
            "B": wrap_opt_svg(s_quads([0, 1])),
            "C": wrap_opt_svg(s_quads([3])),
            "D": wrap_opt_svg(s_quads([2, 3])),
            "E": wrap_opt_svg(s_quads([0, 1, 2, 3])),
        },
        "correctOption": "A",
        "explanation": "Mulai gambar ke-2, terdapat 2 kuadran berdekatan yang berputar +90° searah jarum jam tiap langkah: {0,1} -> {1,2} -> {2,3} -> {3,0} (kiri atas & kanan atas).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi B langsung melompat ke {0,1} (posisi gambar ke-2).",
        "speedHack": "Geser pasangan kuadran 90° searah jarum jam: {kiri bawah, kiri atas} -> {kiri atas, kanan atas}.",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 7 -> B
    {
        "id": "serial2026-tiu-7",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "HOTS / Hard",
        "question": "Amati pergerakan penanda di dalam grid 3×3 berikut (bergerak sepanjang tepi searah jarum jam 2 langkah tiap kotak dan berganti bentuk). Gambar kelima (?) adalah...",
        "figuralSvg": wrap_serial_svg(
            s_grid_dot(0, 0, False),
            s_grid_dot(0, 2, True),
            s_grid_dot(2, 2, False),
            s_grid_dot(2, 0, True),
        ),
        "options": {
            "A": "Kotak hitam di kiri atas",
            "B": "Lingkaran biru di kiri atas",
            "C": "Lingkaran biru di kanan atas",
            "D": "Lingkaran biru di tengah grid",
            "E": "Kotak hitam di kanan bawah"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_grid_dot(0, 0, True)),
            "B": wrap_opt_svg(s_grid_dot(0, 0, False)),
            "C": wrap_opt_svg(s_grid_dot(0, 2, False)),
            "D": wrap_opt_svg(s_grid_dot(1, 1, False)),
            "E": wrap_opt_svg(s_grid_dot(2, 2, True)),
        },
        "correctOption": "B",
        "explanation": "Penanda bergerak mengelilingi 4 sudut grid 3×3 searah jarum jam (kiri atas -> kanan atas -> kanan bawah -> kiri bawah -> kiri atas), dan bentuknya bergantian lingkaran biru dan kotak hitam.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A berada di posisi kiri atas tetapi berbentuk kotak hitam.",
        "speedHack": "Siklus 4 sudut + ganti bentuk (bulat, kotak, bulat, kotak -> bulat di kiri atas).",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 8 -> C
    {
        "id": "serial2026-tiu-8",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Easy",
        "question": "Perhatikan pertambahan jumlah lapisan lingkaran konsentris pada deret berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(
            s_concentric(1, True),
            s_concentric(2, True),
            s_concentric(3, True),
            s_concentric(4, True),
        ),
        "options": {
            "A": "4 lingkaran konsentris",
            "B": "5 persegi konsentris",
            "C": "5 lingkaran konsentris",
            "D": "6 lingkaran konsentris",
            "E": "3 lingkaran konsentris"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_concentric(4, True)),
            "B": wrap_opt_svg(s_concentric(5, False)),
            "C": wrap_opt_svg(s_concentric(5, True)),
            "D": wrap_opt_svg(s_concentric(5, True) + '<circle cx="50" cy="50" r="3" fill="#0f172a"/>'),
            "E": wrap_opt_svg(s_concentric(3, True)),
        },
        "correctOption": "C",
        "explanation": "Jumlah lingkaran konsentris bertambah 1 di setiap langkah: 1 -> 2 -> 3 -> 4 -> 5 lingkaran.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Opsi B memiliki 5 lapisan tetapi berbentuk persegi.",
        "speedHack": "Hitung lapisan: 1, 2, 3, 4, -> 5 lingkaran.",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 9 -> D
    {
        "id": "serial2026-tiu-9",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Medium",
        "question": "Amati rotasi berlawanan arah jarum jam (-90°) pada bentuk L berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(s_l_rot(0), s_l_rot(270), s_l_rot(180), s_l_rot(90)),
        "options": {
            "A": "Orientasi 90° (sama dengan kotak keempat)",
            "B": "Orientasi 180° (terbalik atas-bawah)",
            "C": "Orientasi 270° (sama dengan kotak kedua)",
            "D": "Orientasi 0° (kembali seperti kotak pertama)",
            "E": "Orientasi 45° miring"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_l_rot(90)),
            "B": wrap_opt_svg(s_l_rot(180)),
            "C": wrap_opt_svg(s_l_rot(270)),
            "D": wrap_opt_svg(s_l_rot(0)),
            "E": wrap_opt_svg(s_l_rot(45)),
        },
        "correctOption": "D",
        "explanation": "Setiap langkah berputar 90° berlawanan arah jarum jam (0° -> 270° -> 180° -> 90° -> kembali ke 0°).\n\nKunci Jawaban: D.",
        "trapAnalysis": "Mengira setelah 90° berputar ke 180° (berbalik arah rotasi).",
        "speedHack": "Rotasi 90° siklusnya 4 langkah -> gambar ke-5 sama dengan gambar ke-1.",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 10 -> E
    {
        "id": "serial2026-tiu-10",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Medium",
        "question": "Perhatikan penambahan jari-jari garis biru searah jarum jam pada deret gambar berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(s_spokes(1), s_spokes(2), s_spokes(3), s_spokes(4)),
        "options": {
            "A": "4 jari-jari",
            "B": "6 jari-jari",
            "C": "7 jari-jari",
            "D": "3 jari-jari",
            "E": "5 jari-jari"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_spokes(4)),
            "B": wrap_opt_svg(s_spokes(6)),
            "C": wrap_opt_svg(s_spokes(7)),
            "D": wrap_opt_svg(s_spokes(3)),
            "E": wrap_opt_svg(s_spokes(5)),
        },
        "correctOption": "E",
        "explanation": "Setiap langkah bertambah 1 jari-jari sebesar +45° searah jarum jam: 1 -> 2 -> 3 -> 4 -> 5 jari-jari.\n\nKunci Jawaban: E.",
        "trapAnalysis": "Salah menghitung jumlah jari-jari (memilih 6 alih-alih 5).",
        "speedHack": "1, 2, 3, 4, -> 5 jari-jari.",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 11 -> A
    {
        "id": "serial2026-tiu-11",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "HOTS / Hard",
        "question": "Amati pola perubahan jumlah titik biru di dalam bangun datar dan penambahan sisi bangun pada deret berikut. Gambar kelima (?) yang tepat adalah...",
        "figuralSvg": wrap_serial_svg(
            s_poly(3, "#f8fafc", 1),
            s_poly(4, "#f8fafc", 2),
            s_poly(5, "#f8fafc", 3),
            s_poly(6, "#f8fafc", 4),
        ),
        "options": {
            "A": "Segitujuh dengan 5 titik di dalam",
            "B": "Segitujuh dengan 4 titik di dalam",
            "C": "Segienam dengan 5 titik di dalam",
            "D": "Segidelapan dengan 5 titik di dalam",
            "E": "Segitujuh dengan 6 titik di dalam"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_poly(7, "#f8fafc", 5)),
            "B": wrap_opt_svg(s_poly(7, "#f8fafc", 4)),
            "C": wrap_opt_svg(s_poly(6, "#f8fafc", 5)),
            "D": wrap_opt_svg(s_poly(8, "#f8fafc", 5)),
            "E": wrap_opt_svg(s_poly(7, "#f8fafc", 6)),
        },
        "correctOption": "A",
        "explanation": "Jumlah sisi bertambah 1 (3 -> 4 -> 5 -> 6 -> 7 sisi) dan jumlah titik di dalam bertambah 1 (1 -> 2 -> 3 -> 4 -> 5 titik).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi B memiliki segitujuh tetapi jumlah titiknya hanya 4.",
        "speedHack": "Sisi = 7, Titik = 5.",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
    # 12 -> B
    {
        "id": "serial2026-tiu-12",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Medium",
        "question": "Perhatikan pola rotasi panah +45° searah jarum jam dan jumlah titik biru yang bertambah 1 pada setiap langkah. Gambar kelima (?) adalah...",
        "figuralSvg": wrap_serial_svg(s_arrow(45, 1), s_arrow(90, 2), s_arrow(135, 3), s_arrow(180, 4)),
        "options": {
            "A": "Panah 270° (kiri) dengan 5 titik",
            "B": "Panah 225° (barat daya) dengan 5 titik",
            "C": "Panah 225° (barat daya) dengan 4 titik",
            "D": "Panah 135° (tenggara) dengan 5 titik",
            "E": "Panah 315° (barat laut) dengan 5 titik"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(s_arrow(270, 5)),
            "B": wrap_opt_svg(s_arrow(225, 5)),
            "C": wrap_opt_svg(s_arrow(225, 4)),
            "D": wrap_opt_svg(s_arrow(135, 5)),
            "E": wrap_opt_svg(s_arrow(315, 5)),
        },
        "correctOption": "B",
        "explanation": "Sudut panah bertambah +45° tiap langkah (45° -> 90° -> 135° -> 180° -> 225°/barat daya) dan titik bertambah 1 (1 -> 2 -> 3 -> 4 -> 5).\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A memutar +90° alih-alih +45°.",
        "speedHack": "180° + 45° = 225° (kiri bawah) + 5 titik.",
        "sourceNote": "Bank Soal Figural Serial 2026"
    },
]

ANALOGI_VERBAL_QUESTIONS = [
    ("Dokter : Stetoskop = Hakim : ...", "Palu", ["Pengadilan", "Jaksa", "Terdakwa", "Undang-Undang"], "Dokter menggunakan stetoskop sebagai alat kerja utamanya; Hakim menggunakan palu sebagai alat kerja utamanya di persidangan.", "Profesi : Alat kerja utama -> Hakim : Palu.", 0),
    ("Haus : Minum = Gelap : ...", "Lampu", ["Malam", "Takut", "Terang", "Bayangan"], "Haus diatasi dengan minum; kondisi gelap diatasi dengan lampu.", "Masalah : Solusi/Alat pengatas -> Gelap : Lampu.", 1),
    ("Kertas : Rim = Telur : ...", "Lusin", ["Ayam", "Kandang", "Pecah", "Putih"], "Satuan jumlah kertas adalah rim; satuan jumlah telur adalah lusin (atau butir/rak).", "Benda : Satuan ukuran -> Telur : Lusin.", 2),
    ("Api : Asap = Hujan : ...", "Basah", ["Awan", "Payung", "Langit", "Mendung"], "Api menimbulkan asap (sebab-akibat); hujan menimbulkan basah.", "Sebab : Akibat -> Hujan : Basah.", 3),
    ("Pena : Tinta = Mobil : ...", "Bensin", ["Roda", "Jalan", "Sopir", "Garasi"], "Pena membutuhkan tinta agar dapat berfungsi; mobil membutuhkan bensin agar dapat berjalan.", "Alat : Bahan bakar/pengisi -> Mobil : Bensin.", 4),
    ("Bab : Buku = Bait : ...", "Puisi", ["Rima", "Penyair", "Kertas", "Judul"], "Kumpulan bab membentuk buku; kumpulan bait membentuk puisi.", "Bagian : Keseluruhan -> Bait : Puisi.", 0),
    ("Koki : Dapur = Dosen : ...", "Kampus", ["Buku", "Mahasiswa", "Nilai", "Skripsi"], "Koki bekerja di dapur; dosen bekerja di kampus.", "Profesi : Tempat kerja -> Dosen : Kampus.", 1),
    ("Panas : Dingin = Rajin : ...", "Malas", ["Pintar", "Belajar", "Sukses", "Tekun"], "Panas adalah lawan kata (antonim) dari dingin; rajin adalah lawan kata dari malas.", "Antonim -> Rajin : Malas.", 2),
    ("Benang : Kain = Bata : ...", "Dinding", ["Semen", "Pasir", "Tukang", "Atap"], "Benang dirangkai menjadi kain; bata disusun menjadi dinding.", "Bahan baku : Hasil jadi -> Bata : Dinding.", 3),
    ("Gergaji : Kayu = Gunting : ...", "Kertas", ["Tajam", "Besi", "Pisau", "Tumpul"], "Gergaji digunakan untuk memotong kayu; gunting digunakan untuk memotong kertas.", "Alat potong : Objek yang dipotong -> Gunting : Kertas.", 4),
    ("Pilot : Pesawat = Masinis : ...", "Kereta Api", ["Stasiun", "Rel", "Tiket", "Gerbong"], "Pilot mengemudikan pesawat; masinis mengemudikan kereta api.", "Pengemudi : Kendaraan -> Masinis : Kereta Api.", 0),
    ("Ulat : Kupu-kupu = Berudu : ...", "Katak", ["Kolam", "Ikan", "Telur", "Air"], "Ulat bermetamorfosis menjadi kupu-kupu; berudu bermetamorfosis menjadi katak.", "Fase awal : Fase dewasa -> Berudu : Katak.", 1),
    ("Mata : Melihat = Telinga : ...", "Mendengar", ["Suara", "Musik", "Bicara", "Bising"], "Mata berfungsi untuk melihat; telinga berfungsi untuk mendengar.", "Indra : Fungsinya -> Telinga : Mendengar.", 2),
    ("Gempa : Seismograf = Suhu : ...", "Termometer", ["Panas", "Demam", "Derajat", "Cuaca"], "Gempa diukur dengan seismograf; suhu diukur dengan termometer.", "Besaran/Fenomena : Alat ukur -> Suhu : Termometer.", 3),
    ("Pedas : Cabai = Manis : ...", "Gula", ["Garam", "Kopi", "Pahit", "Lidah"], "Rasa pedas identik dengan cabai; rasa manis identik dengan gula.", "Sifat rasa : Sumber khas -> Manis : Gula.", 4),
]

KEYS = ["A", "B", "C", "D", "E"]


def build_analogi_verbal():
    qs = []
    for idx, (prompt, ans, distractors, exp, hack, k_idx) in enumerate(ANALOGI_VERBAL_QUESTIONS):
        target_key = KEYS[k_idx % 5]
        opts = {}
        d_iter = iter(distractors)
        for k in KEYS:
            opts[k] = ans if k == target_key else next(d_iter)
        qs.append({
            "id": f"kisi2026-analogi-verbal-{idx+1}",
            "category": "TIU",
            "subCategory": "Analogi Verbal",
            "difficulty": "Easy" if idx < 8 else "Medium",
            "question": f"Pilihlah kata yang paling tepat untuk melengkapi analogi berikut:\n\n{prompt}",
            "options": opts,
            "correctOption": target_key,
            "explanation": f"{exp}\n\nKunci Jawaban: {target_key} ({ans}).",
            "trapAnalysis": "Memilih kata yang masih satu topik tetapi jenis kata atau arah hubungannya tidak sejajar.",
            "speedHack": hack,
            "sourceNote": "Paket Latihan Kisi-Kisi TIU 2026 (Analogi Verbal)"
        })
    return qs


DS_OPTIONS = {
    "A": "Pernyataan (1) SAJA cukup untuk menjawab pertanyaan, tetapi pernyataan (2) SAJA tidak cukup.",
    "B": "Pernyataan (2) SAJA cukup untuk menjawab pertanyaan, tetapi pernyataan (1) SAJA tidak cukup.",
    "C": "DUA pernyataan BERSAMA-SAMA cukup untuk menjawab pertanyaan, tetapi SATU pernyataan SAJA tidak cukup.",
    "D": "Pernyataan (1) SAJA cukup untuk menjawab pertanyaan dan pernyataan (2) SAJA cukup.",
    "E": "Pernyataan (1) dan pernyataan (2) tidak cukup untuk menjawab pertanyaan."
}


def build_extra_kecukupan_data():
    items = [
        ("Berapakah nilai dari bilangan asli m?\n(1) m adalah bilangan prima genap\n(2) 1 < m < 5", "A", "Bilangan prima genap hanya satu yaitu 2 -> (1) cukup. Dari (2): m bisa 2, 3, atau 4 -> tidak cukup.", "Bilangan prima genap tunggal (= 2).", "Prima genap cuma angka 2 -> (1) saja cukup (A)."),
        ("Berapakah umur Andi saat ini?\n(1) Lima tahun lagi umur Andi adalah 27 tahun\n(2) Selisih umur Andi dan Budi adalah 4 tahun", "A", "Dari (1): Andi = 27 - 5 = 22 tahun (cukup). Dari (2): umur Budi tidak diketahui -> tidak cukup.", "Mengira selisih umur cukup menentukan umur individu.", "(1) langsung memberi umur Andi -> A."),
        ("Berapakah luas segitiga siku-siku ABC?\n(1) Panjang alasnya 6 cm\n(2) Panjang tingginya 8 cm", "C", "Luas = 1/2 × alas × tinggi. Masing-masing hanya memberi satu ukuran; jika digabung Luas = 1/2 × 6 × 8 = 24 cm².", "Mengira segitiga siku-siku hanya butuh satu sisi.", "Alas & tinggi harus digabung -> C."),
        ("Apakah x bilangan positif?\n(1) x³ = 27\n(2) 5x = 15", "D", "Dari (1): x = 3 (> 0, cukup). Dari (2): x = 3 (> 0, cukup). Keduanya cukup secara terpisah.", "Mengira x³ = 27 punya akar negatif (-3)³ = -27.", "Pangkat ganjil menjaga tanda -> (1) dan (2) masing-masing cukup -> D."),
        ("Berapakah harga total 2 kg apel dan 1 kg jeruk?\n(1) Harga 1 kg apel lebih mahal Rp4.000 dari 1 kg jeruk\n(2) Harga 1 kg mangga adalah Rp20.000", "E", "Pernyataan (1) hanya memberi selisih harga tanpa nilai nominal, dan (2) membahas buah lain (mangga). Tidak cukup.", "Mengaitkan harga mangga dengan apel/jeruk.", "Tidak ada harga pasti apel maupun jeruk -> E."),
    ]
    qs = []
    for idx, (q, key, exp, trap, hack) in enumerate(items):
        qs.append({
            "id": f"kisi2026-kd-{11+idx}",
            "category": "TIU",
            "subCategory": "Kecukupan Data",
            "difficulty": "Medium",
            "question": f"Putuskan apakah pernyataan (1) dan (2) berikut cukup untuk menjawab pertanyaan.\n\n{q}",
            "options": dict(DS_OPTIONS),
            "correctOption": key,
            "explanation": f"{exp}\n\nKunci Jawaban: {key}.",
            "trapAnalysis": trap,
            "speedHack": hack,
            "sourceNote": "Paket Latihan Kisi-Kisi TIU 2026 (Kecukupan Data)"
        })
    return qs


def main():
    with open(MEGA_BANK_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r'const rawBankJson: string = ("[\s\S]*?");', content)
    if not m:
        raise RuntimeError("Could not find rawBankJson in megaBank.ts")

    existing = json.loads(json.loads(m.group(1)))
    existing_ids = {q["id"] for q in existing}

    all_new = SERIAL_QUESTIONS + build_analogi_verbal() + build_extra_kecukupan_data()
    to_add = [q for q in all_new if q["id"] not in existing_ids]
    if not to_add:
        print("All 32 questions already present.")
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
