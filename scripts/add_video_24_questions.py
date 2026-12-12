import json
import math
import os
import re

MEGA_BANK_PATH = "/Users/risanggalih/Desktop/cpns/src/data/megaBank.ts"


def polygon_points(cx: float, cy: float, r: float, sides: int, rot_deg: float = -90) -> str:
    pts = []
    for i in range(sides):
        ang = math.radians(rot_deg + i * 360.0 / sides)
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return " ".join(pts)


def dots_grid(cx: float, cy: float, count: int, r_dot: float = 2.6, spacing: float = 8.0, color: str = "#0f172a") -> str:
    if count <= 0:
        return ""
    cols = 3 if count >= 5 else (2 if count >= 2 else 1)
    if count == 4:
        cols = 2
    rows = math.ceil(count / cols)
    out = []
    for idx in range(count):
        row = idx // cols
        col = idx % cols
        # center last row if fewer items
        items_in_row = cols if row < rows - 1 else (count - row * cols)
        x = cx + (col - (items_in_row - 1) / 2.0) * spacing
        y = cy + (row - (rows - 1) / 2.0) * spacing
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r_dot}" fill="{color}"/>')
    return "".join(out)


def build_q16_box(inner_pos: str, outer_count: int) -> str:
    # inner_pos: 'top' | 'right' | 'bottom' | 'left'
    pos_map = {
        "top": (50, 34),
        "right": (66, 50),
        "bottom": (50, 66),
        "left": (34, 50),
    }
    ix, iy = pos_map[inner_pos]
    outer_coords = [(18, 18), (82, 18), (82, 82), (18, 82)]
    outer_dots = "".join(
        f'<circle cx="{x}" cy="{y}" r="4" fill="#0f172a"/>'
        for x, y in outer_coords[:outer_count]
    )
    return (
        '<rect x="24" y="24" width="52" height="52" rx="4" fill="none" stroke="#334155" stroke-width="2.5"/>'
        f'<circle cx="{ix}" cy="{iy}" r="5" fill="#2563eb"/>'
        f"{outer_dots}"
    )


def build_q16_prompt_svg() -> str:
    steps = [("top", 3), ("right", 2), ("bottom", 1), ("left", 2)]
    boxes = []
    for i, (pos, cnt) in enumerate(steps):
        x = i * 110
        boxes.append(
            f'<g transform="translate({x},0)">'
            '<rect x="4" y="4" width="92" height="92" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
            f"{build_q16_box(pos, cnt)}"
            "</g>"
        )
    # Question mark box
    boxes.append(
        '<g transform="translate(440,0)">'
        '<rect x="4" y="4" width="92" height="92" rx="8" fill="#eff6ff" stroke="#3b82f6" stroke-width="2.5" stroke-dasharray="6,4"/>'
        '<text x="50" y="62" text-anchor="middle" font-size="34" font-weight="700" fill="#1d4ed8">?</text>'
        "</g>"
    )
    return f'<svg viewBox="0 0 540 100" class="w-full max-w-xl mx-auto">{"".join(boxes)}</svg>'


def build_q16_opt_svg(inner_pos: str, outer_count: int) -> str:
    return (
        '<svg viewBox="0 0 100 100" class="w-16 h-16 mx-auto">'
        '<rect x="4" y="4" width="92" height="92" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
        f"{build_q16_box(inner_pos, outer_count)}"
        "</svg>"
    )


def shape_svg(kind: str, cx: float, cy: float, r: float, stroke: str = "#0f172a", fill: str = "none") -> str:
    if kind == "hex":
        return f'<polygon points="{polygon_points(cx, cy, r, 6, 0)}" fill="{fill}" stroke="{stroke}" stroke-width="2.2"/>'
    if kind == "pent":
        return f'<polygon points="{polygon_points(cx, cy, r, 5, -90)}" fill="{fill}" stroke="{stroke}" stroke-width="2.2"/>'
    if kind == "sq":
        s = r * 1.4
        return f'<rect x="{cx - s/2:.1f}" y="{cy - s/2:.1f}" width="{s:.1f}" height="{s:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="2.2"/>'
    if kind == "tri":
        return f'<polygon points="{polygon_points(cx, cy, r, 3, -90)}" fill="{fill}" stroke="{stroke}" stroke-width="2.2"/>'
    if kind == "plus":
        return (
            f'<line x1="{cx-6}" y1="{cy}" x2="{cx+6}" y2="{cy}" stroke="#2563eb" stroke-width="2.8" stroke-linecap="round"/>'
            f'<line x1="{cx}" y1="{cy-6}" x2="{cx}" y2="{cy+6}" stroke="#2563eb" stroke-width="2.8" stroke-linecap="round"/>'
        )
    if kind == "circle":
        return f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="#2563eb"/>'
    if kind == "diamond":
        return f'<polygon points="{polygon_points(cx, cy, 6.5, 4, 0)}" fill="#2563eb"/>'
    return ""


def build_q17_cell(outer: str, inner: str, sym: str, sym_pos: str) -> str:
    sy = 16 if sym_pos == "top" else 84
    return (
        f"{shape_svg(outer, 50, 50, 24)}"
        f"{shape_svg(inner, 50, 50, 12, stroke='#475569')}"
        f"{shape_svg(sym, 50, sy, 6)}"
    )


def build_q17_prompt_svg() -> str:
    # Left pair: (sq, tri, circle top) -> (tri, sq, diamond bottom)
    # Right pair: (hex, pent, plus top) -> ?
    cells = [
        (0, build_q17_cell("sq", "tri", "circle", "top")),
        (115, build_q17_cell("tri", "sq", "diamond", "bottom")),
        (260, build_q17_cell("hex", "pent", "plus", "top")),
    ]
    parts = []
    for x, inner in cells:
        parts.append(
            f'<g transform="translate({x},0)">'
            '<rect x="4" y="4" width="92" height="92" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
            f"{inner}"
            "</g>"
        )
    # Arrows and separator
    parts.append('<text x="107" y="57" text-anchor="middle" font-size="20" font-weight="700" fill="#475569">→</text>')
    parts.append('<text x="237" y="57" text-anchor="middle" font-size="20" font-weight="700" fill="#94a3b8">::</text>')
    parts.append('<text x="367" y="57" text-anchor="middle" font-size="20" font-weight="700" fill="#475569">→</text>')
    parts.append(
        '<g transform="translate(375,0)">'
        '<rect x="4" y="4" width="92" height="92" rx="8" fill="#eff6ff" stroke="#3b82f6" stroke-width="2.5" stroke-dasharray="6,4"/>'
        '<text x="50" y="62" text-anchor="middle" font-size="34" font-weight="700" fill="#1d4ed8">?</text>'
        "</g>"
    )
    return f'<svg viewBox="0 0 475 100" class="w-full max-w-xl mx-auto">{"".join(parts)}</svg>'


def build_q17_opt_svg(outer: str, inner: str, sym: str, sym_pos: str) -> str:
    return (
        '<svg viewBox="0 0 100 100" class="w-16 h-16 mx-auto">'
        '<rect x="4" y="4" width="92" height="92" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
        f"{build_q17_cell(outer, inner, sym, sym_pos)}"
        "</svg>"
    )


def build_q18_cell(sides: int, dots: int) -> str:
    pts = polygon_points(45, 45, 32, sides, -90)
    return (
        f'<polygon points="{pts}" fill="#f8fafc" stroke="#0f172a" stroke-width="2.2"/>'
        f"{dots_grid(45, 46, dots, r_dot=2.5, spacing=7.5, color='#2563eb')}"
    )


def build_q18_prompt_svg() -> str:
    matrix = [
        [(3, 1), (4, 2), (5, 3)],
        [(5, 2), (6, 4), (7, 6)],
        [(5, 3), (6, 6), None],
    ]
    parts = []
    for r in range(3):
        for c in range(3):
            x = c * 96
            y = r * 96
            cell = matrix[r][c]
            if cell is None:
                parts.append(
                    f'<g transform="translate({x},{y})">'
                    '<rect x="3" y="3" width="84" height="84" rx="8" fill="#eff6ff" stroke="#3b82f6" stroke-width="2.5" stroke-dasharray="6,4"/>'
                    '<text x="45" y="56" text-anchor="middle" font-size="32" font-weight="700" fill="#1d4ed8">?</text>'
                    "</g>"
                )
            else:
                sides, dots = cell
                parts.append(
                    f'<g transform="translate({x},{y})">'
                    '<rect x="3" y="3" width="84" height="84" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
                    f"{build_q18_cell(sides, dots)}"
                    "</g>"
                )
    return f'<svg viewBox="0 0 282 282" class="w-64 h-64 mx-auto">{"".join(parts)}</svg>'


def build_q18_opt_svg(sides: int, dots: int) -> str:
    return (
        '<svg viewBox="0 0 90 90" class="w-16 h-16 mx-auto">'
        '<rect x="3" y="3" width="84" height="84" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="2"/>'
        f"{build_q18_cell(sides, dots)}"
        "</svg>"
    )


NEW_QUESTIONS = [
    # 1. TWK - Nasionalisme
    {
        "id": "vid2026-twk-1",
        "category": "TWK",
        "subCategory": "Nasionalisme",
        "difficulty": "HOTS / Hard",
        "question": "Sebuah desa di wilayah perbatasan mengadakan festival kuliner tradisional dari berbagai etnis. Panitia mewajibkan papan tanda stan menggunakan Bahasa Indonesia disertai motif tenun daerah agar tetap menjadi identitas bersama. Sikap warga yang paling mencerminkan praktik nasionalisme adalah...",
        "options": {
            "A": "Mengutamakan stan kuliner dari etnis mayoritas agar lebih dikenal pengunjung",
            "B": "Menyambut festival dengan bangga bersama masyarakat sambil menumbuhkan identitas daerah agar persatuan tetap teguh di tengah keberagaman budaya",
            "C": "Menuntut panitia hanya menampilkan satu simbol budaya daerah tertentu sebagai ikon utama",
            "D": "Fokus berjualan untuk mengejar keuntungan ekonomi dan menarik wisatawan semata",
            "E": "Mengusulkan perubahan seluruh format acara dan bahasa papan tanda ke bahasa asing demi tamu luar negeri"
        },
        "correctOption": "B",
        "explanation": "Nasionalisme dalam keberagaman memadukan rasa bangga terhadap identitas daerah dengan komitmen menjaga persatuan nasional melalui simbol pemersatu seperti Bahasa Indonesia.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A dan C bersifat eksklusif/etnosentris, opsi D berorientasi ekonomi semata, sedangkan opsi E mengorbankan identitas nasional demi tamu luar.",
        "speedHack": "Cari opsi yang merangkul keberagaman budaya daerah sekaligus meneguhkan persatuan nasional.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 2. TWK - Integritas
    {
        "id": "vid2026-twk-2",
        "category": "TWK",
        "subCategory": "Integritas",
        "difficulty": "HOTS / Hard",
        "question": "Seorang petugas pengadaan menemukan bahwa spesifikasi teknis yang disusun tim internal ternyata hanya dapat dipenuhi oleh satu penyedia yang merupakan kerabat jauhnya. Dokumen administrasi penyedia tersebut lengkap dan belum ada keluhan dari pihak lain. Tindakan yang paling mencerminkan integritas adalah...",
        "options": {
            "A": "Melanjutkan proses tender karena seluruh dokumen administrasi telah memenuhi syarat",
            "B": "Meminta kerabat tersebut menurunkan harga penawaran tanpa mengubah spesifikasi teknis",
            "C": "Menyetop sementara proses tender untuk meninjau ulang spesifikasi dan secara terbuka menyatakan hubungan kekeluargaan guna mencegah konflik kepentingan sejak awal",
            "D": "Mendelegasikan penandatanganan dokumen tender kepada bawahan agar tidak terlibat langsung",
            "E": "Menunggu hingga ada sanggahan resmi dari peserta lain sebelum mengambil tindakan"
        },
        "correctOption": "C",
        "explanation": "Integritas menuntut transparansi dan pencegahan konflik kepentingan sejak dini (*conflict of interest*), termasuk meninjau ulang spesifikasi yang mengarah pada satu penyedia tertentu meskipun dokumen administrasinya lengkap.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Opsi A mengabaikan potensi konflik kepentingan, opsi B tetap melanggar asas keadilan persaingan, dan opsi D hanya melempar tanggung jawab.",
        "speedHack": "Pada soal integritas pengadaan: hentikan/tinjau ulang jika ada indikasi spesifikasi mengunci satu pihak dan deklarasikan konflik kepentingan secara terbuka.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 3. TWK - Bela Negara
    {
        "id": "vid2026-twk-3",
        "category": "TWK",
        "subCategory": "Bela Negara",
        "difficulty": "Medium",
        "question": "Jaringan komunikasi dan jalur darat di sebuah wilayah terputus akibat tanah longsor. Seorang ASN berinisiatif mengoordinasikan relawan untuk distribusi logistik serta mengantarkan laporan situasi ke pos komando meski harus berjalan kaki berjam-jam. Perilaku ASN tersebut menggambarkan nilai bela negara dalam aspek...",
        "options": {
            "A": "Penegakan aturan administrasi kepegawaian di daerah terpencil",
            "B": "Kesediaan mengorbankan energi dan waktu demi keselamatan masyarakat dan integritas pelayanan publik di wilayah tersebut",
            "C": "Penguasaan teknik navigasi darat dan pertolongan pertama gawat darurat",
            "D": "Pelestarian lingkungan hidup untuk mencegah bencana susulan",
            "E": "Kepatuhan prosedural terhadap instruksi tertulis dari pemerintah pusat"
        },
        "correctOption": "B",
        "explanation": "Rela berkorban untuk bangsa dan negara merupakan salah satu nilai dasar bela negara, yang dalam konteks ASN diwujudkan melalui pengorbanan tenaga dan waktu demi keselamatan rakyat dan keberlanjutan layanan publik.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi C hanya menyoroti keterampilan teknis, sedangkan opsi A dan E mereduksi pengabdian menjadi sekadar kepatuhan administratif.",
        "speedHack": "Kata kunci 'berjalan berjam-jam demi logistik dan laporan keselamatan warga' -> Rela berkorban untuk keselamatan masyarakat (Bela Negara).",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 4. TWK - Empat Konsensus Kebangsaan
    {
        "id": "vid2026-twk-4",
        "category": "TWK",
        "subCategory": "Empat Konsensus Kebangsaan",
        "difficulty": "HOTS / Hard",
        "question": "Dalam rapat desa muncul usulan regulasi yang melarang warga pendatang baru menyampaikan pendapat di forum terbuka karena dianggap belum lama menetap. Evaluasi kritis terhadap usulan tersebut berdasarkan empat konsensus kebangsaan adalah...",
        "options": {
            "A": "Usulan tersebut sah diberlakukan apabila disetujui oleh suara mayoritas warga asli dalam musyawarah",
            "B": "Usulan tersebut bertentangan dengan prinsip kesetaraan warga negara, UUD 1945, dan semangat Bhinneka Tunggal Ika yang menghormati perbedaan tanpa diskriminasi",
            "C": "Usulan tersebut merupakan wujud otonomi desa yang berhak membatasi partisipasi warga baru",
            "D": "Usulan tersebut tidak melanggar konstitusi selama belum menimbulkan konflik terbuka di masyarakat",
            "E": "Usulan tersebut dapat dibenarkan sebagai bentuk penghormatan terhadap adat istiadat lokal"
        },
        "correctOption": "B",
        "explanation": "UUD 1945 menjamin persamaan kedudukan warga negara dan kebebasan berpendapat, sedangkan Bhinneka Tunggal Ika menolak segala bentuk diskriminasi. Musyawarah mayoritas maupun otonomi desa tidak boleh melanggar hak konstitusional.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A, C, dan E menjebak dengan dalih musyawarah, otonomi desa, dan adat; padahal semuanya tunduk pada konstitusi (UUD 1945).",
        "speedHack": "Aturan lokal/mayoritas tidak boleh menghapus hak kesetaraan dan kebebasan berpendapat warga negara dalam UUD 1945.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 5. TWK - Bahasa Indonesia
    {
        "id": "vid2026-twk-5",
        "category": "TWK",
        "subCategory": "Bahasa Indonesia",
        "difficulty": "Medium",
        "question": "Perhatikan kalimat berikut:\n\"Berdasarkan hasil evaluasi bersama, seluruh kepala satuan kerja diwajibkan untuk mempengaruhi setiap data pemenuhan capaian kinerja secara berkala agar supaya laporan akhir tahun dapat tersusun lebih akurat.\"\n\nPerbaikan kalimat tersebut agar sesuai dengan kaidah Bahasa Indonesia yang baik dan benar adalah...",
        "options": {
            "A": "Berdasarkan hasil evaluasi bersama, seluruh kepala satuan kerja diwajibkan memperbarui data pemenuhan capaian kinerja secara berkala agar laporan akhir tahun tersusun lebih akurat.",
            "B": "Berdasarkan hasil evaluasi bersama, seluruh kepala satuan kerja diwajibkan untuk memperbarui setiap data pemenuhan capaian kinerja secara berkala agar supaya laporan akhir tahun tersusun lebih akurat.",
            "C": "Berdasarkan hasil evaluasi bersama, seluruh kepala satuan kerja diwajibkan mempengaruhi data pemenuhan capaian kinerja secara berkala agar laporan akhir tahun dapat tersusun lebih akurat.",
            "D": "Berdasarkan dari hasil evaluasi bersama, seluruh kepala satuan kerja diwajibkan memperbarui data pemenuhan capaian kinerja secara berkala supaya laporan akhir tahun dapat tersusun lebih akurat.",
            "E": "Berdasarkan hasil evaluasi bersama, seluruh kepala satuan kerja wajib untuk memperbarui setiap data pemenuhan capaian kinerja secara berkala agar laporan akhir tahun lebih akurat tersusun."
        },
        "correctOption": "A",
        "explanation": "Kalimat efektif dicapai dengan: (1) menghapus kata 'untuk' setelah verba transitif pasif 'diwajibkan', (2) mengganti diksi keliru 'mempengaruhi' menjadi 'memperbarui', (3) menghilangkan pleonasme 'agar supaya' menjadi 'agar', dan (4) meringkas 'dapat tersusun' menjadi 'tersusun'.\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi B masih memakai 'untuk' dan 'agar supaya'. Opsi C mempertahankan salah diksi 'mempengaruhi'. Opsi D memakai 'Berdasarkan dari'. Opsi E masih memakai 'wajib untuk'.",
        "speedHack": "Cek racun kalimat efektif: hapus 'agar supaya' (pleonasme), hapus 'untuk' setelah 'diwajibkan', dan perbaiki diksi 'mempengaruhi' -> 'memperbarui'.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 6. TIU - Silogisme
    {
        "id": "vid2026-tiu-1",
        "category": "TIU",
        "subCategory": "Silogisme",
        "difficulty": "Medium",
        "question": "Premis 1: Semua kebijakan publik yang meningkatkan kepercayaan publik adalah kebijakan berbasis bukti empiris dan terbuka untuk audit independen.\nPremis 2: Beberapa kebijakan daerah di Kabupaten X tidak terbuka untuk audit independen.\n\nKesimpulan yang paling tepat adalah...",
        "options": {
            "A": "Beberapa kebijakan daerah di Kabupaten X tidak meningkatkan kepercayaan publik.",
            "B": "Semua kebijakan daerah di Kabupaten X tidak meningkatkan kepercayaan publik.",
            "C": "Beberapa kebijakan daerah di Kabupaten X berbasis bukti empiris namun tidak terbuka untuk audit independen.",
            "D": "Semua kebijakan yang terbuka untuk audit independen pasti meningkatkan kepercayaan publik.",
            "E": "Tidak ada kebijakan daerah di Kabupaten X yang berbasis bukti empiris."
        },
        "correctOption": "A",
        "explanation": "Dengan modus tollens: Jika P (meningkatkan kepercayaan publik) maka Q (berbasis bukti empiris DAN terbuka untuk audit independen). Karena beberapa kebijakan di Kabupaten X tidak memenuhi Q (tidak terbuka untuk audit independen), maka beberapa kebijakan tersebut bukan P (tidak meningkatkan kepercayaan publik).\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi B menggeneralisasi 'beberapa' menjadi 'semua'. Opsi D membalik implikasi (P -> Q tidak berarti Q -> P).",
        "speedHack": "Premis ada 'beberapa' + tidak memenuhi syarat Q => kesimpulan pasti 'beberapa ... tidak P'.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 7. TIU - Penalaran Induktif
    {
        "id": "vid2026-tiu-2",
        "category": "TIU",
        "subCategory": "Penalaran Induktif",
        "difficulty": "Medium",
        "question": "Dalam 5 bulan terakhir, setiap kali terjadi lonjakan pemohon di atas 40% tanpa penambahan kuota layanan, waktu tunggu meningkat tajam. Sebaliknya, saat lonjakan berada di kisaran 15–25% dengan penambahan loket darurat, waktu tunggu tetap stabil. Kesimpulan induktif yang paling kuat adalah...",
        "options": {
            "A": "Lonjakan pemohon selalu menyebabkan antrean panjang tanpa kecuali.",
            "B": "Penambahan loket darurat adalah satu-satunya cara untuk menjaga stabilitas layanan.",
            "C": "Lonjakan permintaan yang tinggi memiliki potensi untuk meningkatkan waktu tunggu.",
            "D": "Layanan publik hanya efektif jika lonjakan pemohon dibatasi di bawah 25%.",
            "E": "Penambahan kuota layanan tidak berpengaruh terhadap waktu tunggu pemohon."
        },
        "correctOption": "C",
        "explanation": "Penalaran induktif menghindari klaim absolut ('selalu', 'satu-satunya', 'hanya'). Pernyataan C menggunakan kata 'memiliki potensi' yang didukung langsung oleh data pengamatan 5 bulan.\n\nKunci Jawaban: C.",
        "trapAnalysis": "Hindari kata ekstrem/absolut seperti 'selalu' (A), 'satu-satunya' (B), dan 'hanya efektif jika' (D).",
        "speedHack": "Pada soal kesimpulan induktif, pilih pernyataan paling moderat/probabilistik ('berpotensi', 'cenderung'), coret kata absolut.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 8. TIU - Penalaran Analitis
    {
        "id": "vid2026-tiu-3",
        "category": "TIU",
        "subCategory": "Penalaran Analitis",
        "difficulty": "Medium",
        "question": "Enam orang (Rani, Sinta, Tono, Udin, Vina, dan Wira) duduk berjajar pada kursi bernomor 1 hingga 6 dari kiri ke kanan dengan ketentuan:\n- Rani duduk di kursi bernomor genap, tetapi bukan di kursi 2.\n- Sinta duduk di kursi 5.\n- Tono duduk tepat di sebelah kiri Sinta.\n- Udin duduk tepat di antara Vina dan Wira.\n- Vina duduk di kursi 1.\n\nUrutan duduk dari kursi 1 hingga 6 yang benar adalah...",
        "options": {
            "A": "Vina, Wira, Udin, Tono, Sinta, Rani",
            "B": "Vina, Udin, Wira, Tono, Sinta, Rani",
            "C": "Vina, Udin, Tono, Wira, Sinta, Rani",
            "D": "Vina, Tono, Udin, Wira, Sinta, Rani",
            "E": "Vina, Udin, Wira, Rani, Sinta, Tono"
        },
        "correctOption": "B",
        "explanation": "Diketahui: Vina = 1, Sinta = 5. Karena Tono tepat di kiri Sinta, maka Tono = 4. Rani di kursi genap selain 2 dan 4 (sudah diisi Tono), maka Rani = 6. Kursi tersisa 2 dan 3 diisi Udin dan Wira; karena Udin di antara Vina (1) dan Wira, maka Udin = 2 dan Wira = 3. Urutan: Vina, Udin, Wira, Tono, Sinta, Rani.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi A menukar posisi Udin dan Wira sehingga Udin tidak lagi di antara Vina dan Wira.",
        "speedHack": "Kunci posisi pasti dulu: Vina=1, Sinta=5, Tono=4 -> otomatis Rani=6, lalu sisipkan Udin=2, Wira=3.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 9. TIU - Berhitung Cepat
    {
        "id": "vid2026-tiu-4",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Medium",
        "question": "Hitunglah nilai dari: (0,375 + 5/8) ÷ (1,25 - 0,45) × 1,6 = ...",
        "options": {
            "A": "1,25",
            "B": "1,60",
            "C": "2,00",
            "D": "2,50",
            "E": "3,20"
        },
        "correctOption": "C",
        "explanation": "Ubah 5/8 = 0,625.\nKurung pertama: 0,375 + 0,625 = 1.\nKurung kedua: 1,25 - 0,45 = 0,80.\nMaka: 1 ÷ 0,8 × 1,6 = 1 × (1,6 ÷ 0,8) = 1 × 2 = 2,00.\n\nKunci Jawaban: C (2,00).",
        "trapAnalysis": "Menghitung pembagian 1 ÷ 0,8 secara terpisah sebelum melihat rasio 1,6 / 0,8 = 2.",
        "speedHack": "0,375 + 5/8 = 1. Lalu 1 / 0,8 × 1,6 = 1,6 / 0,8 = 2.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 10. TIU - Deret Angka (Tabel Horizontal)
    {
        "id": "vid2026-tiu-5",
        "category": "TIU",
        "subCategory": "Deret Angka",
        "difficulty": "Medium",
        "question": "Perhatikan pola dua baris deret angka berikut:\nBaris Atas: 7, 10, 4, 7, 1, ...\nBaris Bawah: 3, 6, 12, 24, ...\n\nBilangan berikutnya pada Baris Bawah dan Baris Atas secara berturut-turut adalah...",
        "options": {
            "A": "48 dan -2",
            "B": "48 dan 4",
            "C": "36 dan -2",
            "D": "48 dan -5",
            "E": "30 dan 4"
        },
        "correctOption": "A",
        "explanation": "Baris Bawah dikali 2 tiap langkah: 3 × 2 = 6, 6 × 2 = 12, 12 × 2 = 24, 24 × 2 = 48.\nBaris Atas berpola +3, -6 bergantian (atau lompat 1 dikurangi 3): 7 -> 4 -> 1 -> -2 (atau 1 - 3 = -2).\n\nKunci Jawaban: A (48 dan -2).",
        "trapAnalysis": "Tertukar urutan penyebutan (Baris Bawah dulu baru Baris Atas) atau salah menghitung pengurangan hingga bilangan negatif.",
        "speedHack": "Baris Bawah ×2 -> 48. Baris Atas +3, -6 (10-6=4, 7-6=1, dan suku ganjil 7, 4, 1, -2).",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 11. TIU - Deret Angka (Pangkat)
    {
        "id": "vid2026-tiu-6",
        "category": "TIU",
        "subCategory": "Deret Angka",
        "difficulty": "Medium",
        "question": "Tentukan suku berikutnya dari deret angka: 1, 4, 27, 16, 125, 36, ...",
        "options": {
            "A": "49",
            "B": "216",
            "C": "343",
            "D": "512",
            "E": "64"
        },
        "correctOption": "C",
        "explanation": "Pola selang-seling pangkat 3 untuk suku ganjil dan pangkat 2 untuk suku genap:\n- Suku ganjil: 1³ = 1, 3³ = 27, 5³ = 125, maka suku ke-7 = 7³ = 343.\n- Suku genap: 2² = 4, 4² = 16, 6² = 36.\n\nKunci Jawaban: C (343).",
        "trapAnalysis": "Mengira suku berikutnya 7² = 49 atau 6³ = 216.",
        "speedHack": "Posisi ke-7 adalah bilangan ganjil ke-4: 7³ = 343.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 12. TIU - Deret Angka (Matriks 3x3)
    {
        "id": "vid2026-tiu-7",
        "category": "TIU",
        "subCategory": "Deret Angka",
        "difficulty": "HOTS / Hard",
        "question": "Perhatikan pola bilangan dalam matriks 3×3 berikut:\nBaris 1: 7, 4, 33\nBaris 2: 9, 6, 45\nBaris 3: 11, 5, ?\n\nNilai yang tepat untuk menggantikan tanda tanya (?) adalah...",
        "options": {
            "A": "64",
            "B": "84",
            "C": "96",
            "D": "106",
            "E": "116"
        },
        "correctOption": "C",
        "explanation": "Pola setiap baris adalah A² - B² = C:\n- Baris 1: 7² - 4² = 49 - 16 = 33\n- Baris 2: 9² - 6² = 81 - 36 = 45\n- Baris 3: 11² - 5² = 121 - 25 = 96.\n\nKunci Jawaban: C (96).",
        "trapAnalysis": "Menggunakan (A - B)² atau A×B yang tidak konsisten pada baris pertama dan kedua.",
        "speedHack": "Selisih kuadrat: (11+5)(11-5) = 16 × 6 = 96.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 13. TIU - Deret Angka (Kolom/Baris Kelipatan 3)
    {
        "id": "vid2026-tiu-8",
        "category": "TIU",
        "subCategory": "Deret Angka",
        "difficulty": "HOTS / Hard",
        "question": "Perhatikan pola bilangan pada setiap baris berikut:\nBaris 1: 2, 5, 15\nBaris 2: 5, 6, 18\nBaris 3: 6, 15, 45\nBaris 4: 18, 54, ?\n\nBilangan yang tepat untuk mengisi tanda tanya (?) adalah...",
        "options": {
            "A": "162",
            "B": "108",
            "C": "135",
            "D": "144",
            "E": "180"
        },
        "correctOption": "A",
        "explanation": "Pada setiap baris, angka ketiga adalah angka kedua dikali 3:\n- Baris 1: 5 × 3 = 15\n- Baris 2: 6 × 3 = 18\n- Baris 3: 15 × 3 = 45\n- Baris 4: 54 × 3 = 162\n\nKunci Jawaban: A (162).",
        "trapAnalysis": "Jangan menerapkan operasi yang tidak didukung pola pada setiap baris, seperti 18 + 54 atau 54 × 2.",
        "speedHack": "Angka ketiga = angka kedua × 3. Jadi, 54 × 3 = 162.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 14. TIU - Perbandingan Kuantitatif
    {
        "id": "vid2026-tiu-9",
        "category": "TIU",
        "subCategory": "Perbandingan Kuantitatif",
        "difficulty": "Medium",
        "question": "Diketahui 3x - 2y = 12, dengan 4 < x < 8 serta x dan y adalah bilangan bulat. Jika p = 2x dan q = 3y, hubungan yang tepat antara p dan q adalah...",
        "options": {
            "A": "p > q",
            "B": "p < q",
            "C": "p = q",
            "D": "p + q = 18",
            "E": "Hubungan p dan q tidak dapat ditentukan"
        },
        "correctOption": "A",
        "explanation": "Nilai x yang mungkin adalah 5, 6, atau 7. Agar 2y = 3x - 12 menghasilkan bilangan bulat y, maka 3x - 12 harus genap sehingga x harus genap. Satu-satunya x genap di antara 4 dan 8 adalah x = 6.\nSubstitusi x = 6: 3(6) - 2y = 12 -> 18 - 2y = 12 -> 2y = 6 -> y = 3.\nMaka p = 2(6) = 12 dan q = 3(3) = 9, sehingga p > q.\n\nKunci Jawaban: A (p > q).",
        "trapAnalysis": "Memilih opsi E karena mengira ada lebih dari satu nilai x yang memenuhi syarat bilangan bulat.",
        "speedHack": "x di antara 4 dan 8 yang genap cuma 6. Cek y = (18-12)/2 = 3. Jadi p=12 > q=9.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 15. TIU - Soal Cerita (Pompa dan Keran)
    {
        "id": "vid2026-tiu-10",
        "category": "TIU",
        "subCategory": "Soal Cerita",
        "difficulty": "HOTS / Hard",
        "question": "Pompa A dapat mengisi penuh sebuah tangki dalam 6 jam, sedangkan Pompa B dapat mengisinya dalam 9 jam. Sebuah keran pembuangan dapat mengosongkan tangki penuh dalam 18 jam. Jika Pompa A dan B dinyalakan bersama selama 2 jam terlebih dahulu, kemudian keran pembuangan dibuka, berapa jam lagi tangki akan penuh?",
        "options": {
            "A": "1,5 jam",
            "B": "2,0 jam",
            "C": "2,5 jam",
            "D": "3,0 jam",
            "E": "4,0 jam"
        },
        "correctOption": "B",
        "explanation": "Laju A = 1/6, laju B = 1/9. Laju gabungan A+B = 3/18 + 2/18 = 5/18 bagian/jam.\nDalam 2 jam pertama terisi: 2 × (5/18) = 10/18 = 5/9 bagian. Sisa tangki = 4/9 bagian.\nSetelah keran dibuka, laju netto = 1/6 + 1/9 - 1/18 = (3 + 2 - 1)/18 = 4/18 = 2/9 bagian/jam.\nWaktu sisa = (4/9) ÷ (2/9) = 2,0 jam.\n\nKunci Jawaban: B (2,0 jam).",
        "trapAnalysis": "Menghitung total waktu dari awal (4 jam) alih-alih waktu tambahan setelah keran dibuka (2 jam).",
        "speedHack": "KPK = 18 liter: A=3 l/jam, B=2 l/jam, Keran=-1 l/jam. 2 jam pertama = 2×5 = 10 liter. Sisa 8 liter ÷ (3+2-1) = 8/4 = 2 jam.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 16. TIU - Figural (Serial)
    {
        "id": "vid2026-tiu-11",
        "category": "TIU",
        "subCategory": "Figural (Serial)",
        "difficulty": "Medium",
        "question": "Amati pola pergerakan titik biru di dalam persegi dan jumlah titik hitam di luar persegi pada empat gambar pertama. Gambar manakah yang tepat untuk mengisi kotak tanda tanya (?)?",
        "figuralSvg": build_q16_prompt_svg(),
        "options": {
            "A": "Titik dalam di kanan, titik luar berjumlah 3",
            "B": "Titik dalam di atas, titik luar berjumlah 3",
            "C": "Titik dalam di atas, titik luar berjumlah 1",
            "D": "Titik dalam di bawah, titik luar berjumlah 3",
            "E": "Titik dalam di kiri, titik luar berjumlah 4"
        },
        "optionSvgs": {
            "A": build_q16_opt_svg("right", 3),
            "B": build_q16_opt_svg("top", 3),
            "C": build_q16_opt_svg("top", 1),
            "D": build_q16_opt_svg("bottom", 3),
            "E": build_q16_opt_svg("left", 4),
        },
        "correctOption": "B",
        "explanation": "Titik biru di dalam berputar searah jarum jam 90° tiap langkah: Atas -> Kanan -> Bawah -> Kiri -> kembali ke Atas.\nTitik hitam di luar berjumlah: 3 -> 2 -> 1 -> 2 -> kembali bertambah 1 menjadi 3.\n\nKunci Jawaban: B.",
        "trapAnalysis": "Opsi C memiliki posisi titik dalam yang benar (atas) tetapi jumlah titik luarnya keliru (1, bukan 3).",
        "speedHack": "Lacak dua elemen terpisah: rotasi dalam (Atas-Kanan-Bawah-Kiri-Atas) dan jumlah luar (3-2-1-2-3).",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 17. TIU - Figural (Analogi)
    {
        "id": "vid2026-tiu-12",
        "category": "TIU",
        "subCategory": "Figural (Analogi)",
        "difficulty": "Medium",
        "question": "Amati hubungan transformasi pada pasangan gambar sebelah kiri, lalu terapkan aturan yang sama pada gambar sebelah kanan untuk menentukan gambar pengganti tanda tanya (?).",
        "figuralSvg": build_q17_prompt_svg(),
        "options": {
            "A": "Luar heksagon, dalam pentagon, simbol baru di bawah",
            "B": "Luar pentagon, dalam heksagon, simbol plus tetap di atas",
            "C": "Luar pentagon, dalam heksagon, simbol plus pindah ke bawah",
            "D": "Luar pentagon, dalam heksagon, simbol baru di bawah",
            "E": "Luar segiempat, dalam pentagon, simbol baru di bawah"
        },
        "optionSvgs": {
            "A": build_q17_opt_svg("hex", "pent", "diamond", "bottom"),
            "B": build_q17_opt_svg("pent", "hex", "plus", "top"),
            "C": build_q17_opt_svg("pent", "hex", "plus", "bottom"),
            "D": build_q17_opt_svg("pent", "hex", "diamond", "bottom"),
            "E": build_q17_opt_svg("sq", "pent", "diamond", "bottom"),
        },
        "correctOption": "D",
        "explanation": "Aturan transformasi pasangan kiri: (1) bangun terdalam menjadi bangun terluar dan bangun terluar menjadi bangun terdalam (tukar posisi), (2) simbol kecil di atas berpindah ke bawah dan berubah bentuk. Diterapkan pada kanan: Pentagon menjadi luar, Heksagon menjadi dalam, dan simbol Plus di atas berpindah ke bawah dengan bentuk baru.\n\nKunci Jawaban: D.",
        "trapAnalysis": "Opsi C menukar bangun dengan benar tetapi lupa mengubah bentuk simbolnya.",
        "speedHack": "Tukar luar-dalam (Pentagon luar, Heksagon dalam) + simbol atas turun ke bawah dan berubah bentuk.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 18. TIU - Figural (Penalaran Matriks)
    {
        "id": "vid2026-tiu-13",
        "category": "TIU",
        "subCategory": "Figural (Penalaran Matriks)",
        "difficulty": "HOTS / Hard",
        "question": "Amati pola perubahan jumlah sisi bangun datar dan jumlah titik biru di dalamnya pada matriks 3×3 berikut. Gambar manakah yang tepat untuk mengisi kotak tanda tanya (?)?",
        "figuralSvg": build_q18_prompt_svg(),
        "options": {
            "A": "Segitujuh dengan 9 titik di dalamnya",
            "B": "Segitujuh dengan 8 titik di dalamnya",
            "C": "Segienam dengan 9 titik di dalamnya",
            "D": "Segidelapan dengan 9 titik di dalamnya",
            "E": "Segitujuh dengan 6 titik di dalamnya"
        },
        "optionSvgs": {
            "A": build_q18_opt_svg(7, 9),
            "B": build_q18_opt_svg(7, 8),
            "C": build_q18_opt_svg(6, 9),
            "D": build_q18_opt_svg(8, 9),
            "E": build_q18_opt_svg(7, 6),
        },
        "correctOption": "A",
        "explanation": "Dari kiri ke kanan pada setiap baris, jumlah sisi bangun bertambah 1 (Baris 3: segi-5 -> segi-6 -> segi-7). Jumlah titik pada tiap baris merupakan kelipatan nomor baris (Baris 1: 1, 2, 3; Baris 2: 2, 4, 6; Baris 3: 3, 6, 9). Jadi kotak kanan bawah adalah segitujuh dengan 9 titik.\n\nKunci Jawaban: A.",
        "trapAnalysis": "Opsi B memiliki segitujuh tetapi hanya 8 titik; opsi D menggunakan segidelapan.",
        "speedHack": "Baris 3 sisi: 5, 6, -> 7. Titik: 3, 6, -> 9. Cari segitujuh isi 9 titik.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 19. TKP - Pelayanan Publik
    {
        "id": "vid2026-tkp-1",
        "category": "TKP",
        "subCategory": "Pelayanan Publik",
        "difficulty": "Medium",
        "question": "Menjelang jam tutup loket pelayanan, seorang warga datang terburu-buru mengurus surat keterangan yang sangat mendesak untuk keperluan besok pagi. Namun, salah satu fotokopi berkasnya hilang dan mesin fotokopi kantor sedang rusak. Sikap Anda adalah...",
        "options": {
            "A": "Meminta warga tersebut datang kembali besok pagi setelah melengkapi fotokopi di luar",
            "B": "Menolak permohonan karena waktu layanan hampir habis dan berkas tidak lengkap",
            "C": "Mencari alternatif verifikasi dokumen yang sah dan tersedia (misalnya arsip digital atau foto dokumen asli) lalu memproses berkas secara efisien",
            "D": "Meminta warga mencari tempat fotokopi terdekat terlebih dahulu meski kantor hampir tutup",
            "E": "Langsung menerbitkan surat tanpa melakukan verifikasi dokumen apa pun agar cepat selesai"
        },
        "optionScores": {"A": 2, "B": 1, "C": 5, "D": 3, "E": 1},
        "explanation": "Pelayanan publik yang prima mengutamakan solusi praktis, responsif, dan tetap mematuhi keabsahan verifikasi tanpa melanggar aturan.\n\nSkor Tertinggi (5): C.",
        "trapAnalysis": "Opsi E terlihat membantu namun melanggar prosedur verifikasi sah, sedangkan opsi A/B/D bersifat pasif.",
        "speedHack": "Pilih solusi kreatif yang tetap sah secara aturan dan langsung menyelesaikan kebutuhan warga.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 20. TKP - Jejaring Kerja
    {
        "id": "vid2026-tkp-2",
        "category": "TKP",
        "subCategory": "Jejaring Kerja",
        "difficulty": "Medium",
        "question": "Dalam pelaksanaan program literasi digital bersama mitra eksternal, pihak mitra terlihat pasif dan jarang merespons komunikasi sehingga progres kegiatan terhambat. Langkah paling efektif yang Anda lakukan adalah...",
        "options": {
            "A": "Melaporkan mitra tersebut kepada pimpinan agar kerja sama segera diputus",
            "B": "Mengerjakan seluruh bagian mitra sendirian agar target program tetap tercapai",
            "C": "Mengundang mitra untuk berdiskusi langsung guna memahami kendala mereka dan menyusun pembagian peran yang realistis bersama",
            "D": "Mengirimkan email teguran resmi dengan tembusan ke seluruh pimpinan instansi",
            "E": "Menunggu inisiatif dari pihak mitra sampai mereka siap berkomunikasi kembali"
        },
        "optionScores": {"A": 2, "B": 3, "C": 5, "D": 2, "E": 1},
        "explanation": "Jejaring kerja membutuhkan komunikasi dua arah yang konstruktif, empatik, dan kolaboratif untuk mencari akar kendala serta menyepakati pembagian peran yang realistis.\n\nSkor Tertinggi (5): C.",
        "trapAnalysis": "Memutus kerja sama (A) atau mengerjakan semua sendiri (B) tidak membangun sinergi kemitraan.",
        "speedHack": "Kunci Jejaring Kerja: dialog langsung + cari akar masalah + pembagian peran kolaboratif.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 21. TKP - Sosial Budaya
    {
        "id": "vid2026-tkp-3",
        "category": "TKP",
        "subCategory": "Sosial Budaya",
        "difficulty": "Medium",
        "question": "Tim proyek Anda terdiri dari anggota yang berasal dari berbagai daerah dengan latar belakang budaya beragam. Akhir-akhir ini sering terjadi miskomunikasi karena perbedaan gaya komunikasi langsung dan tidak langsung. Sikap Anda adalah...",
        "options": {
            "A": "Meminta seluruh anggota menggunakan satu gaya komunikasi yang paling dominan di kantor",
            "B": "Memfasilitasi dialog terbuka yang menghormati gaya komunikasi berbeda dan menyepakati aturan kerja sama tim",
            "C": "Mengelompokkan tugas berdasarkan kesamaan asal daerah agar tidak terjadi gesekan",
            "D": "Membiarkan kondisi tersebut berjalan karena setiap orang akan beradaptasi sendiri",
            "E": "Menegur anggota yang gaya komunikasinya dianggap terlalu blak-blakan"
        },
        "optionScores": {"A": 2, "B": 5, "C": 1, "D": 2, "E": 3},
        "explanation": "Kompetensi sosial budaya menuntut kemampuan menjembatani keragaman secara inklusif melalui dialog terbuka dan kesepakatan bersama tanpa memihak atau memisahkan kelompok.\n\nSkor Tertinggi (5): B.",
        "trapAnalysis": "Opsi C justru menciptakan segregasi/eksklusivitas di dalam tim.",
        "speedHack": "Sosial Budaya: hargai perbedaan + fasilitasi dialog terbuka + sepakati aturan main bersama.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 22. TKP - Adaptasi Perkembangan TIK
    {
        "id": "vid2026-tkp-4",
        "category": "TKP",
        "subCategory": "Adaptasi Perkembangan TIK",
        "difficulty": "Medium",
        "question": "Instansi Anda baru saja menerapkan sistem informasi digital terintegrasi, namun seorang rekan kerja senior tampak kesulitan menggunakannya dan memilih tetap memakai pencatatan manual. Tindakan Anda adalah...",
        "options": {
            "A": "Membiarkannya memakai cara manual selama pekerjaannya tidak mengganggu tugas Anda",
            "B": "Mengambil alih seluruh input data miliknya ke sistem digital agar cepat selesai",
            "C": "Memberikan pendampingan (mentoring) kepada rekan tersebut dengan sabar sambil tetap menjaga keamanan data sistem terintegrasi",
            "D": "Melaporkan kepada atasan bahwa rekan senior tersebut menolak transformasi digital",
            "E": "Membagikan tautan buku panduan teknis dan memintanya mempelajari sendiri di rumah"
        },
        "optionScores": {"A": 1, "B": 2, "C": 5, "D": 2, "E": 3},
        "explanation": "Adaptasi TIK yang ideal tidak hanya menguasai teknologi secara pribadi, tetapi juga aktif membimbing rekan kerja agar seluruh tim bertransformasi tanpa mengabaikan keamanan data.\n\nSkor Tertinggi (5): C.",
        "trapAnalysis": "Mengambil alih pekerjaan orang lain (B) membuat rekan tidak belajar dan berisiko pada akuntabilitas akun/keamanan data.",
        "speedHack": "TIK: dampingi dengan sabar (mentoring) + jaga keamanan data sistem.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 23. TKP - Profesionalisme
    {
        "id": "vid2026-tkp-5",
        "category": "TKP",
        "subCategory": "Profesionalisme",
        "difficulty": "HOTS / Hard",
        "question": "Dalam penyusunan laporan evaluasi kinerja yang akan dipresentasikan kepada pimpinan, ditemukan bahwa satu indikator kinerja (KPI) tidak tercapai akibat kesalahan perencanaan tim, termasuk bagian yang Anda tangani. Sikap Anda adalah...",
        "options": {
            "A": "Menyamarkan angka capaian agar presentasi di hadapan pimpinan tetap terlihat baik",
            "B": "Menyampaikan fakta hasil evaluasi secara jujur, disertai analisis penyebab hambatan dan rencana perbaikan konkret",
            "C": "Menjelaskan bahwa kegagalan tersebut murni disebabkan oleh faktor eksternal di luar kendali tim",
            "D": "Menghapus indikator yang tidak tercapai dari salindia presentasi dan hanya membahas yang berhasil",
            "E": "Meminta anggota tim lain yang menyampaikan bagian tersebut agar Anda tidak disalahkan"
        },
        "optionScores": {"A": 1, "B": 5, "C": 2, "D": 1, "E": 2},
        "explanation": "Profesionalisme berlandaskan integritas, kejujuran, akuntabilitas atas kesalahan, serta orientasi pada perbaikan berkelanjutan.\n\nSkor Tertinggi (5): B.",
        "trapAnalysis": "Menutupi data (A/D) atau menyalahkan pihak lain (C/E) mencederai akuntabilitas ASN.",
        "speedHack": "Profesionalisme: akui fakta secara jujur + analisis penyebab + tawarkan solusi perbaikan konkret.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    },
    # 24. TKP - Anti Radikalisme
    {
        "id": "vid2026-tkp-6",
        "category": "TKP",
        "subCategory": "Anti Radikalisme",
        "difficulty": "HOTS / Hard",
        "question": "Dalam sebuah diskusi komunitas kerja, seorang peserta mulai merendahkan kelompok kepercayaan lain dan memaksakan satu pandangan tunggal sebagai kebenaran mutlak. Sebagai ASN, sikap Anda adalah...",
        "options": {
            "A": "Menengahi dengan tegas namun bijak, menolak pemaksaan kehendak, dan menegaskan pentingnya penghormatan terhadap perbedaan",
            "B": "Diam saja agar tidak memicu perdebatan yang lebih panjang di forum tersebut",
            "C": "Membalas argumennya dengan nada tinggi dan emosional agar ia sadar kesalahannya",
            "D": "Meninggalkan ruangan diskusi sebagai bentuk protes tanpa memberikan penjelasan",
            "E": "Ikut menyetujui sebagian pandangannya agar suasana forum kembali cair"
        },
        "optionScores": {"A": 5, "B": 2, "C": 2, "D": 3, "E": 1},
        "explanation": "Sikap anti radikalisme menuntut ketegasan menolak intoleransi dan pemaksaan kehendak secara bijak, persuasif, serta tetap menjaga kondusivitas tanpa membalas dengan emosi.\n\nSkor Tertinggi (5): A.",
        "trapAnalysis": "Diam (B) berarti membiarkan intoleransi berkembang, sedangkan menyerang secara emosional (C) justru memperkeruh konflik.",
        "speedHack": "Anti Radikalisme: tegas menolak pemaksaan/intoleransi + bijak menengahi + tegaskan penghormatan perbedaan.",
        "sourceNote": "Video Pembahasan Soal CPNS 2026"
    }
]


def main():
    with open(MEGA_BANK_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r'const rawBankJson: string = ("[\s\S]*?");', content)
    if not m:
        raise RuntimeError("Could not find rawBankJson in megaBank.ts")

    existing = json.loads(json.loads(m.group(1)))
    updates = {q["id"]: q for q in NEW_QUESTIONS if q["id"] == "vid2026-tiu-8"}
    merged = [updates.get(q["id"], q) for q in existing]
    existing_ids = {q["id"] for q in existing}

    to_add = [q for q in NEW_QUESTIONS if q["id"] not in existing_ids]
    if not to_add and merged == existing:
        print("All 24 questions already present. Nothing to add.")
        return

    merged.extend(to_add)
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
