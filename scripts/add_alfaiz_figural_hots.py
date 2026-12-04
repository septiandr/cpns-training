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


def wrap_opt_svg(inner: str, size: int = 100) -> str:
    return (
        f'<svg viewBox="0 0 {size} {size}" class="w-16 h-16 mx-auto">'
        f'<rect x="4" y="4" width="{size-8}" height="{size-8}" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
        f"{inner}"
        "</svg>"
    )


# Q1: Two opposite rotations: arrow +45 CW, corner dot -90 CCW (TL -> BL -> BR -> TR -> TL)
def q1_cell(arrow_deg: int, corner_idx: int) -> str:
    # corners: 0=TL, 1=BL, 2=BR, 3=TR
    coords = [(20, 20), (20, 80), (80, 80), (80, 20)]
    dx, dy = coords[corner_idx % 4]
    return (
        f'<g transform="translate(50,50) rotate({arrow_deg})">'
        '<polygon points="0,-22 14,-4 5,-4 5,20 -5,20 -5,-4 -14,-4" fill="#0f172a"/>'
        '</g>'
        f'<circle cx="{dx}" cy="{dy}" r="6" fill="#2563eb"/>'
    )


# Q2: Color inversion (White <-> Black) + nested shape swap
def q2_cell(outer_fill: str, inner_fill: str, outer_sq: bool) -> str:
    o = (
        f'<rect x="22" y="22" width="56" height="56" fill="{outer_fill}" stroke="#0f172a" stroke-width="2.2"/>'
        if outer_sq
        else f'<circle cx="50" cy="50" r="28" fill="{outer_fill}" stroke="#0f172a" stroke-width="2.2"/>'
    )
    i = (
        f'<polygon points="{poly_pts(50, 52, 15, 3)}" fill="{inner_fill}" stroke="#0f172a" stroke-width="2"/>'
        if outer_sq
        else f'<rect x="38" y="38" width="24" height="24" fill="{inner_fill}" stroke="#0f172a" stroke-width="2"/>'
    )
    return o + i


# Q3: Black dot moves +1 corner CW; White L-flag flips horizontally each step
def q3_cell(black_idx: int, flip_x: bool) -> str:
    coords = [(22, 22), (78, 22), (78, 78), (22, 78)]
    bx, by = coords[black_idx % 4]
    sx = -1 if flip_x else 1
    return (
        f'<g transform="translate(50,50) scale({sx},1)">'
        '<path d="M -10 -16 L -10 16 L 12 16" fill="#ffffff" stroke="#0f172a" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
        '</g>'
        f'<circle cx="{bx}" cy="{by}" r="6.5" fill="#0f172a"/>'
    )


# Q4: 3-tier color reversal (White, Black, Gray -> Gray, Black, White)
def q4_cell(top_c: str, mid_c: str, bot_c: str) -> str:
    return (
        f'<rect x="22" y="20" width="56" height="18" fill="{top_c}" stroke="#0f172a" stroke-width="2"/>'
        f'<rect x="22" y="41" width="56" height="18" fill="{mid_c}" stroke="#0f172a" stroke-width="2"/>'
        f'<rect x="22" y="62" width="56" height="18" fill="{bot_c}" stroke="#0f172a" stroke-width="2"/>'
    )


# Q5: Rotate -90 CCW + right element smaller
def q5_cell(deg: int, right_small: bool) -> str:
    lr = 16 if right_small else 9
    rr = 9 if right_small else 16
    return (
        f'<g transform="translate(50,50) rotate({deg})">'
        f'<rect x="{-18-lr}" y="{-lr}" width="{lr*2}" height="{lr*2}" fill="#ffffff" stroke="#0f172a" stroke-width="2"/>'
        f'<circle cx="{18}" cy="0" r="{rr}" fill="#2563eb" stroke="#0f172a" stroke-width="2"/>'
        '</g>'
    )


# Q6: 3x3 HOTS Matrix (XOR corner dot: B+B=W, B+W=B + Latin Square color W/G/B + Head direction Up/Left/Down)
def q6_cell(body_fill: str, head_deg: int, dot_top_black: bool, dot_bot_black: bool) -> str:
    t_fill = "#0f172a" if dot_top_black else "#ffffff"
    b_fill = "#0f172a" if dot_bot_black else "#ffffff"
    return (
        f'<g transform="translate(45,45) rotate({head_deg})">'
        f'<polygon points="0,-24 18,16 -18,16" fill="{body_fill}" stroke="#0f172a" stroke-width="2.2"/>'
        '</g>'
        f'<circle cx="16" cy="16" r="5" fill="{t_fill}" stroke="#0f172a" stroke-width="1.8"/>'
        f'<circle cx="74" cy="74" r="5" fill="{b_fill}" stroke="#0f172a" stroke-width="1.8"/>'
    )


# Q7: Dual speed rotation (Black hand +90 CW, Blue dot +45 CW) + fill cycle (W -> G -> B -> W -> G)
def q7_cell(hand_deg: int, dot_deg: int, fill_c: str) -> str:
    hr = math.radians(hand_deg - 90)
    dr = math.radians(dot_deg - 90)
    hx, hy = 50 + 20 * math.cos(hr), 50 + 20 * math.sin(hr)
    dx, dy = 50 + 30 * math.cos(dr), 50 + 30 * math.sin(dr)
    return (
        f'<circle cx="50" cy="50" r="24" fill="{fill_c}" stroke="#0f172a" stroke-width="2.2"/>'
        f'<line x1="50" y1="50" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#0f172a" stroke-width="3.2" stroke-linecap="round"/>'
        f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="5.5" fill="#2563eb"/>'
    )


# Q8: 3x3 Matrix: 3 concentric layer color rotation + inner arrow +90 CW
def q8_cell(c_out: str, c_in: str, arrow_deg: int) -> str:
    return (
        f'<circle cx="45" cy="45" r="30" fill="{c_out}" stroke="#0f172a" stroke-width="2"/>'
        f'<rect x="27" y="27" width="36" height="36" fill="{c_in}" stroke="#0f172a" stroke-width="2"/>'
        f'<g transform="translate(45,45) rotate({arrow_deg})">'
        '<line x1="0" y1="10" x2="0" y2="-10" stroke="#2563eb" stroke-width="3" stroke-linecap="round"/>'
        '<polyline points="-5,-5 0,-10 5,-5" fill="none" stroke="#2563eb" stroke-width="2.5" stroke-linecap="round"/>'
        '</g>'
    )


# Q9: Vertical flip left + color invert right
def q9_cell(flip_y: bool, right_black: bool) -> str:
    sy = -1 if flip_y else 1
    rf = "#0f172a" if right_black else "#ffffff"
    return (
        f'<g transform="translate(32,50) scale(1,{sy})">'
        '<polygon points="0,-20 14,14 -14,14" fill="#ffffff" stroke="#0f172a" stroke-width="2.2"/>'
        '</g>'
        f'<rect x="54" y="34" width="24" height="32" fill="{rf}" stroke="#0f172a" stroke-width="2.2"/>'
    )


# Q10: 3x3 Matrix 2x2 XOR grid (B+B=W, B+W=B, W+W=W)
def q10_cell(tl: bool, tr: bool, bl: bool, br: bool) -> str:
    vals = [(21, 21, tl), (45, 21, tr), (21, 45, bl), (45, 45, br)]
    return "".join(
        f'<rect x="{x}" y="{y}" width="24" height="24" fill="{"#0f172a" if v else "#ffffff"}" stroke="#0f172a" stroke-width="1.8"/>'
        for x, y, v in vals
    )


FAIZ_FIGURAL_HOTS = [
    # 1 -> Key C (Serial)
    {
        "id": "faizfig2026-1",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "HOTS / Hard",
        "question": "Amati dua elemen yang bergerak berlawanan arah: panah hitam berputar +45° searah jarum jam, sedangkan titik biru berpindah 1 sudut berlawanan arah jarum jam. Gambar kelima (?) adalah...",
        "figuralSvg": wrap_serial_svg(q1_cell(0, 0), q1_cell(45, 1), q1_cell(90, 2), q1_cell(135, 3)),
        "options": {
            "A": "Panah ke bawah (180°) dengan titik biru di kanan atas",
            "B": "Panah ke kanan (90°) dengan titik biru di kiri atas",
            "C": "Panah ke bawah (180°) dengan titik biru di kiri atas",
            "D": "Panah ke barat daya (225°) dengan titik biru di kiri atas",
            "E": "Panah ke bawah (180°) dengan titik biru di kiri bawah"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q1_cell(180, 3)),
            "B": wrap_opt_svg(q1_cell(90, 0)),
            "C": wrap_opt_svg(q1_cell(180, 0)),
            "D": wrap_opt_svg(q1_cell(225, 0)),
            "E": wrap_opt_svg(q1_cell(180, 1)),
        },
        "correctOption": "C",
        "explanation": "Panah berputar +45° CW: 0° -> 45° -> 90° -> 135° -> 180° (bawah). Titik biru bergerak 1 sudut CCW: kiri atas -> kiri bawah -> kanan bawah -> kanan atas -> kembali ke kiri atas.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Opsi A mengarah ke bawah dengan benar tetapi titik birunya tertinggal di kanan atas.",
        "speedHack": "Lacak terpisah: panah +45° (135° -> 180° bawah), titik biru siklus 4 sudut CCW (kotak ke-5 = kotak ke-1 di kiri atas).",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
    },
    # 2 -> Key E (Analogi)
    {
        "id": "faizfig2026-2",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati transformasi pembalikan warna (hitam ↔ putih) pada pasangan gambar sebelah kiri, lalu terapkan aturan yang sama pada gambar kanan.",
        "figuralSvg": wrap_analogy_svg(
            q2_cell("#ffffff", "#0f172a", True),
            q2_cell("#0f172a", "#ffffff", True),
            q2_cell("#0f172a", "#ffffff", False),
        ),
        "options": {
            "A": "Lingkaran hitam di luar, persegi putih di dalam",
            "B": "Lingkaran putih di luar, persegi putih di dalam",
            "C": "Lingkaran hitam di luar, persegi hitam di dalam",
            "D": "Persegi putih di luar, segitiga hitam di dalam",
            "E": "Lingkaran putih di luar, persegi hitam di dalam"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q2_cell("#0f172a", "#ffffff", False)),
            "B": wrap_opt_svg(q2_cell("#ffffff", "#ffffff", False)),
            "C": wrap_opt_svg(q2_cell("#0f172a", "#0f172a", False)),
            "D": wrap_opt_svg(q2_cell("#ffffff", "#0f172a", True)),
            "E": wrap_opt_svg(q2_cell("#ffffff", "#0f172a", False)),
        },
        "correctOption": "E",
        "explanation": "Bentuk bangun luar dan dalam tetap sama, tetapi warnanya dibalik (putih menjadi hitam, hitam menjadi putih). Maka lingkaran hitam luar & persegi putih dalam berubah menjadi lingkaran putih luar & persegi hitam dalam.\n\nKunci Jawaban: E.",
        "trapAnalysis": "Opsi D membalik warna tetapi mengganti bentuk menjadi persegi-segitiga.",
        "speedHack": "Bentuk tetap (lingkaran luar, persegi dalam), balik warna (hitam -> putih, putih -> hitam).",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
    },
    # 3 -> Key B (Serial)
    {
        "id": "faizfig2026-3",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "HOTS / Hard",
        "question": "Pada deret gambar berikut, titik hitam berpindah 1 sudut searah jarum jam setiap langkah, sedangkan bentuk L putih dicerminkan secara horizontal setiap langkah. Gambar kelima (?) adalah...",
        "figuralSvg": wrap_serial_svg(q3_cell(0, False), q3_cell(1, True), q3_cell(2, False), q3_cell(3, True)),
        "options": {
            "A": "Titik hitam di kiri atas, bentuk L terbalik (kaki ke kiri)",
            "B": "Titik hitam di kiri atas, bentuk L normal (kaki ke kanan)",
            "C": "Titik hitam di kanan atas, bentuk L normal (kaki ke kanan)",
            "D": "Titik hitam di kiri bawah, bentuk L normal (kaki ke kanan)",
            "E": "Titik hitam di kanan bawah, bentuk L terbalik (kaki ke kiri)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q3_cell(0, True)),
            "B": wrap_opt_svg(q3_cell(0, False)),
            "C": wrap_opt_svg(q3_cell(1, False)),
            "D": wrap_opt_svg(q3_cell(3, False)),
            "E": wrap_opt_svg(q3_cell(2, True)),
        },
        "correctOption": "B",
        "explanation": "Titik hitam bergerak +1 sudut CW (kiri atas -> kanan atas -> kanan bawah -> kiri bawah -> kiri atas). Bentuk L putih dicerminkan bergantian (normal -> cermin -> normal -> cermin -> normal).\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A meletakkan titik hitam di posisi yang benar tetapi bentuk L tidak kembali normal.",
        "speedHack": "Langkah ganjil (1, 3, 5) bentuk L normal; titik hitam siklus 4 sudut kembali ke kiri atas.",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
    },
    # 4 -> Key D (Analogi)
    {
        "id": "faizfig2026-4",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati pembalikan urutan tiga warna bertingkat (atas-tengah-bawah) pada pasangan sebelah kiri, lalu terapkan pada gambar kanan.",
        "figuralSvg": wrap_analogy_svg(
            q4_cell("#ffffff", "#0f172a", "#94a3b8"),
            q4_cell("#94a3b8", "#0f172a", "#ffffff"),
            q4_cell("#0f172a", "#94a3b8", "#ffffff"),
        ),
        "options": {
            "A": "Atas hitam, tengah abu-abu, bawah putih",
            "B": "Atas putih, tengah hitam, bawah abu-abu",
            "C": "Atas abu-abu, tengah putih, bawah hitam",
            "D": "Atas putih, tengah abu-abu, bawah hitam",
            "E": "Atas abu-abu, tengah hitam, bawah putih"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q4_cell("#0f172a", "#94a3b8", "#ffffff")),
            "B": wrap_opt_svg(q4_cell("#ffffff", "#0f172a", "#94a3b8")),
            "C": wrap_opt_svg(q4_cell("#94a3b8", "#ffffff", "#0f172a")),
            "D": wrap_opt_svg(q4_cell("#ffffff", "#94a3b8", "#0f172a")),
            "E": wrap_opt_svg(q4_cell("#94a3b8", "#0f172a", "#ffffff")),
        },
        "correctOption": "D",
        "explanation": "Urutan warna atas-tengah-bawah dibalik (bawah menjadi atas, atas menjadi bawah). Dari Hitam–Abu–Putih dibalik menjadi Putih–Abu–Hitam.\n\nKunci Jawaban: D.",
        "trapAnalysis": "Opsi B menukar warna tengah sehingga tidak lagi abu-abu.",
        "speedHack": "Balik urutan atas <-> bawah: (Hitam, Abu, Putih) -> (Putih, Abu, Hitam).",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
    },
    # 5 -> Key A (Analogi)
    {
        "id": "faizfig2026-5",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "HOTS / Hard",
        "question": "Amati rotasi -90° (berlawanan arah jarum jam) dan aturan ukuran pasangan gambar kiri. Gambar yang tepat untuk (?) adalah...",
        "figuralSvg": wrap_analogy_svg(
            q5_cell(0, True),
            q5_cell(270, True),
            q5_cell(90, True),
        ),
        "options": {
            "A": "Berputar -90° ke orientasi 0° (persegi besar di kiri, lingkaran kecil di kanan)",
            "B": "Berputar +90° ke orientasi 180° (lingkaran kecil di kiri, persegi besar di kanan)",
            "C": "Berputar -90° ke orientasi 0° dengan lingkaran lebih besar dari persegi",
            "D": "Tetap di orientasi 90° (persegi besar di atas, lingkaran kecil di bawah)",
            "E": "Berputar 180° ke orientasi 270°"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q5_cell(0, True)),
            "B": wrap_opt_svg(q5_cell(180, True)),
            "C": wrap_opt_svg(q5_cell(0, False)),
            "D": wrap_opt_svg(q5_cell(90, True)),
            "E": wrap_opt_svg(q5_cell(270, True)),
        },
        "correctOption": "A",
        "explanation": "Gambar diputar -90° CCW (0° -> 270°) dengan mempertahankan ukuran persegi besar dan lingkaran biru kecil. Dari orientasi 90° diputar -90° CCW kembali ke 0° (persegi besar di kiri, lingkaran biru kecil di kanan).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi C berorientasi benar tetapi membalik ukuran lingkaran menjadi lebih besar.",
        "speedHack": "Putar -90° CCW (90° -> 0°) + pastikan lingkaran biru tetap lebih kecil.",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
    },
    # 6 -> Key B (Penalaran Matriks - Soal 10 video)
    {
        "id": "faizfig2026-6",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "HOTS / Hard",
        "question": "Matriks 3×3 berikut mengikuti 3 aturan sekaligus: (1) setiap baris memuat tepat 1 segitiga putih, abu-abu, dan hitam; (2) setiap baris memuat arah puncak Atas, Kiri, dan Bawah; (3) titik sudut mengikuti aturan XOR (Hitam+Hitam=Putih, Hitam+Putih=Hitam, Putih+Putih=Putih). Gambar pengganti (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            q6_cell("#ffffff", 0, True, False), q6_cell("#94a3b8", 270, True, True), q6_cell("#0f172a", 180, False, True),
            q6_cell("#94a3b8", 270, False, True), q6_cell("#0f172a", 180, True, True), q6_cell("#ffffff", 0, True, False),
            q6_cell("#0f172a", 180, True, False), q6_cell("#94a3b8", 0, False, True), None
        ]),
        "options": {
            "A": "Segitiga putih menghadap atas (0°), titik kiri atas hitam & kanan bawah hitam",
            "B": "Segitiga putih menghadap kiri (270°), titik kiri atas hitam & kanan bawah hitam",
            "C": "Segitiga hitam menghadap kiri (270°), titik kiri atas hitam & kanan bawah hitam",
            "D": "Segitiga putih menghadap kiri (270°), titik kiri atas putih & kanan bawah putih",
            "E": "Segitiga abu-abu menghadap kiri (270°), titik kiri atas hitam & kanan bawah hitam"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q6_cell("#ffffff", 0, True, True), 90),
            "B": wrap_opt_svg(q6_cell("#ffffff", 270, True, True), 90),
            "C": wrap_opt_svg(q6_cell("#0f172a", 270, True, True), 90),
            "D": wrap_opt_svg(q6_cell("#ffffff", 270, False, False), 90),
            "E": wrap_opt_svg(q6_cell("#94a3b8", 270, True, True), 90),
        },
        "correctOption": "B",
        "explanation": "Baris 3 sudah memiliki segitiga hitam (180°) dan abu-abu (0°), sehingga yang kurang adalah segitiga putih menghadap kiri (270°). Untuk titik sudut (XOR): kiri atas (Hitam XOR Putih = Hitam), kanan bawah (Putih XOR Hitam = Hitam).\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A memiliki segitiga putih dengan titik benar tetapi arah puncaknya ke atas (sudah dipakai di Kolom 2).",
        "speedHack": "Eliminasi cepat: warna kurang = Putih, arah kurang = Kiri (270°) -> langsung sisa B dan D, lalu cek XOR titik = Hitam.",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
    },
    # 7 -> Key A (Serial)
    {
        "id": "faizfig2026-7",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "HOTS / Hard",
        "question": "Amati jarum hitam berputar +90° searah jarum jam, titik biru berputar +45° searah jarum jam, dan warna lingkaran berganti Putih → Abu → Hitam secara berulang. Gambar kelima (?) adalah...",
        "figuralSvg": wrap_serial_svg(
            q7_cell(0, 0, "#ffffff"),
            q7_cell(90, 45, "#94a3b8"),
            q7_cell(180, 90, "#0f172a"),
            q7_cell(270, 135, "#ffffff"),
        ),
        "options": {
            "A": "Lingkaran abu-abu, jarum hitam ke atas (0°), titik biru ke bawah (180°)",
            "B": "Lingkaran putih, jarum hitam ke atas (0°), titik biru ke bawah (180°)",
            "C": "Lingkaran hitam, jarum hitam ke atas (0°), titik biru ke bawah (180°)",
            "D": "Lingkaran abu-abu, jarum hitam ke kanan (90°), titik biru ke bawah (180°)",
            "E": "Lingkaran abu-abu, jarum hitam ke atas (0°), titik biru ke atas (0°)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q7_cell(0, 180, "#94a3b8")),
            "B": wrap_opt_svg(q7_cell(0, 180, "#ffffff")),
            "C": wrap_opt_svg(q7_cell(0, 180, "#0f172a")),
            "D": wrap_opt_svg(q7_cell(90, 180, "#94a3b8")),
            "E": wrap_opt_svg(q7_cell(0, 0, "#94a3b8")),
        },
        "correctOption": "A",
        "explanation": "Siklus warna (Putih -> Abu -> Hitam -> Putih -> Abu). Jarum hitam +90° (270° -> 0°/atas). Titik biru +45° (135° -> 180°/bawah).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi B dan C tepat pada posisi jarum dan titik tetapi keliru warna lingkarannya.",
        "speedHack": "Cek warna dulu: Putih-Abu-Hitam-Putih -> Abu (sisa A, D, E), lalu jarum ke atas.",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
    },
    # 8 -> Key C (Penalaran Matriks)
    {
        "id": "faizfig2026-8",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "Medium",
        "question": "Setiap baris pada matriks 3×3 berikut memuat lingkaran luar dan persegi dalam dengan kombinasi warna berbeda (Putih, Abu-abu, Hitam) serta panah biru berputar +90° per kolom. Gambar pengganti (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            q8_cell("#ffffff", "#94a3b8", 0), q8_cell("#94a3b8", "#0f172a", 90), q8_cell("#0f172a", "#ffffff", 180),
            q8_cell("#94a3b8", "#ffffff", 90), q8_cell("#0f172a", "#94a3b8", 180), q8_cell("#ffffff", "#0f172a", 270),
            q8_cell("#0f172a", "#94a3b8", 180), q8_cell("#ffffff", "#0f172a", 270), None
        ]),
        "options": {
            "A": "Lingkaran abu-abu, persegi putih, panah ke bawah (180°)",
            "B": "Lingkaran hitam, persegi putih, panah ke atas (0°)",
            "C": "Lingkaran abu-abu, persegi putih, panah ke atas (0°)",
            "D": "Lingkaran abu-abu, persegi hitam, panah ke atas (0°)",
            "E": "Lingkaran putih, persegi abu-abu, panah ke atas (0°)"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q8_cell("#94a3b8", "#ffffff", 180), 90),
            "B": wrap_opt_svg(q8_cell("#0f172a", "#ffffff", 0), 90),
            "C": wrap_opt_svg(q8_cell("#94a3b8", "#ffffff", 0), 90),
            "D": wrap_opt_svg(q8_cell("#94a3b8", "#0f172a", 0), 90),
            "E": wrap_opt_svg(q8_cell("#ffffff", "#94a3b8", 0), 90),
        },
        "correctOption": "C",
        "explanation": "Pada Baris 3: lingkaran luar sudah ada Hitam dan Putih -> kurang Abu-abu; persegi dalam sudah ada Abu-abu dan Hitam -> kurang Putih; panah berputar +90° (180° -> 270° -> 0°/atas).\n\nKunci Jawaban: C.",
        "trapAnalysis": "Opsi A warnanya tepat tetapi panahnya menghadap ke bawah.",
        "speedHack": "Luar kurang Abu, Dalam kurang Putih, Panah 270° + 90° = 0° (atas).",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
    },
    # 9 -> Key D (Analogi)
    {
        "id": "faizfig2026-9",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati pasangan kiri: bangun segitiga di kiri dicerminkan vertikal (atas ↔ bawah), sedangkan persegi panjang di kanan dibalik warnanya (putih ↔ hitam). Gambar yang tepat untuk (?) adalah...",
        "figuralSvg": wrap_analogy_svg(
            q9_cell(False, False),
            q9_cell(True, True),
            q9_cell(True, False),
        ),
        "options": {
            "A": "Segitiga menghadap bawah, persegi panjang hitam",
            "B": "Segitiga menghadap atas, persegi panjang putih",
            "C": "Segitiga menghadap bawah, persegi panjang putih",
            "D": "Segitiga menghadap atas, persegi panjang hitam",
            "E": "Segitiga hitam menghadap atas, persegi panjang putih"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q9_cell(True, True)),
            "B": wrap_opt_svg(q9_cell(False, False)),
            "C": wrap_opt_svg(q9_cell(True, False)),
            "D": wrap_opt_svg(q9_cell(False, True)),
            "E": wrap_opt_svg(q9_cell(False, False).replace("#ffffff", "#0f172a")),
        },
        "correctOption": "D",
        "explanation": "Segitiga di gambar ketiga menghadap bawah, sehingga dicerminkan vertikal menjadi menghadap atas. Persegi panjang putih di kanan dibalik warnanya menjadi hitam.\n\nKunci Jawaban: D.",
        "trapAnalysis": "Opsi B membalik segitiga ke atas tetapi lupa menghitamkan persegi panjang kanan.",
        "speedHack": "Segitiga flip atas-bawah (bawah -> atas) + persegi kanan balik warna (putih -> hitam).",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
    },
    # 10 -> Key E (Penalaran Matriks - XOR 2x2)
    {
        "id": "faizfig2026-10",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "HOTS / Hard",
        "question": "Pada setiap baris matriks 3×3 berikut, kotak 2×2 pada kolom ketiga dihasilkan dari aturan XOR antara kolom pertama dan kolom kedua: Hitam + Hitam = Putih, Hitam + Putih = Hitam, Putih + Putih = Putih. Gambar pengganti (?) adalah...",
        "figuralSvg": wrap_matrix_svg([
            q10_cell(True, False, False, False), q10_cell(True, True, False, False), q10_cell(False, True, False, False),
            q10_cell(False, True, True, False), q10_cell(True, True, False, True), q10_cell(True, False, True, True),
            q10_cell(True, True, False, True), q10_cell(False, True, True, True), None
        ]),
        "options": {
            "A": "Hitam di kiri atas dan kanan atas",
            "B": "Hitam di kanan atas dan kanan bawah",
            "C": "Hitam di seluruh empat kotak",
            "D": "Hitam di kiri bawah dan kanan bawah",
            "E": "Hitam di kiri atas dan kiri bawah"
        },
        "optionSvgs": {
            "A": wrap_opt_svg(q10_cell(True, True, False, False), 90),
            "B": wrap_opt_svg(q10_cell(False, True, False, True), 90),
            "C": wrap_opt_svg(q10_cell(True, True, True, True), 90),
            "D": wrap_opt_svg(q10_cell(False, False, True, True), 90),
            "E": wrap_opt_svg(q10_cell(True, False, True, False), 90),
        },
        "correctOption": "E",
        "explanation": "Uji setiap petak 2×2 pada Baris 3:\n- Kiri atas: Hitam + Putih = Hitam\n- Kanan atas: Hitam + Hitam = Putih\n- Kiri bawah: Putih + Hitam = Hitam\n- Kanan bawah: Hitam + Hitam = Putih.\nJadi hanya sisi kiri (kiri atas dan kiri bawah) yang berwarna hitam.\n\nKunci Jawaban: E.",
        "trapAnalysis": "Opsi C menggunakan aturan gabungan (OR) alih-alih XOR.",
        "speedHack": "Cek petak kembar hitam di kanan atas & kanan bawah -> langsung hilang (Putih) -> tersisa sisi kiri hitam.",
        "sourceNote": "Privat Al Faiz - Figural HOTS (md8ZxCujBFk)"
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

    to_add = [q for q in FAIZ_FIGURAL_HOTS if q["id"] not in existing_ids]
    if not to_add:
        print("All 10 Figural HOTS questions already present.")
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
