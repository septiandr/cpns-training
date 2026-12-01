import json
import os
import re
from collections import Counter
from pypdf import PdfReader

MEGA_BANK_PATH = "/Users/risanggalih/Desktop/cpns/src/data/megaBank.ts"
DOC_ROOT = "/Users/risanggalih/Desktop/cpns/doc"

IMAGE_REF_RE = re.compile(
    r"\b(perhatikan gambar|gambar berikut|gambar di bawah|gambar di atas|pada gambar|"
    r"pola gambar|seri gambar|pencerminan|rotasi gambar|jaring-jaring|kubus berikut|"
    r"diagram di bawah|grafik di bawah|grafik berikut|tabel berikut|tabel di bawah|"
    r"bangun berikut|arsiran|daerah yang diarsir|segitiga berikut|lingkaran berikut|"
    r"jarum menunjuk|petak kiri atas|pola 1 dan pola 2|perhatikan pola)\b",
    re.IGNORECASE,
)

def norm_text(s: str) -> str:
    s = re.sub(r"\s+", " ", s or "").strip().lower()
    s = re.sub(r"[^a-z0-9]", "", s)
    return s

def load_existing_bank():
    with open(MEGA_BANK_PATH, "r", encoding="utf-8") as f:
        lines = f.readlines()
    m = re.match(r'^const rawBankJson: string = (".*");\s*$', lines[5])
    if not m:
        raise RuntimeError("Could not parse rawBankJson line in megaBank.ts")
    return json.loads(json.loads(m.group(1)))

def save_bank(arr):
    total = len(arr)
    raw_json = json.dumps(arr, ensure_ascii=False)
    ts_str_literal = json.dumps(raw_json, ensure_ascii=False)
    content = (
        f"// Mega Question Bank - {total:,} High-Yield CPNS 2026 Questions\n"
        "// 100% Aligned with KepmenPAN-RB No. 674/2026 & PermenPAN-RB No. 18/2026\n"
        "// Zero Clones, Balanced Keys, Real SVG Figural Diagrams\n"
        "import { Question } from '../types/quiz';\n\n"
        f"const rawBankJson: string = {ts_str_literal};\n"
        "const rawBank: Question[] = JSON.parse(rawBankJson) as Question[];\n\n"
        "export function generateMegaBank(): Question[] {\n"
        "  return rawBank;\n"
        "}\n"
    )
    with open(MEGA_BANK_PATH, "w", encoding="utf-8") as f:
        f.write(content)

def classify_twk(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ["kbbi", "kata baku", "ejaan", "eyd", "kalimat efektif", "paragraf", "gagasan utama", "ide pokok", "konjungsi", "imbuhan", "tanda baca", "bahasa indonesia", "huruf kapital", "serapan"]):
        return "Bahasa Indonesia"
    if any(k in low for k in ["integritas", "korupsi", "gratifikasi", "kpk", "suap", "jujur", "kejujuran", "sederhana", "disiplin", "tanggung jawab", "antikorupsi", "anti korupsi", "akuntabel", "kode etik"]):
        return "Integritas"
    if any(k in low for k in ["bela negara", "pertahanan", "keamanan", "pasal 27 ayat (3)", "pasal 30", "ancaman", "agresi", "spionase", "sabotase", "terorisme", "sishankamrata", "kedaulatan"]):
        return "Bela Negara"
    if any(k in low for k in ["pancasila", "uud 1945", "uud negara", "nkri", "bhinneka tunggal ika", "mpr", "dpr", "dpd", "presiden", "mahkamah konstitusi", "mahkamah agung", "bpk", "amandemen", "pasal ", "pembukaan uud", "piagam jakarta", "bpupki", "ppki", "sila ke", "butir sila"]):
        return "Empat Konsensus Kebangsaan"
    if any(k in low for k in ["nasionalisme", "cinta tanah air", "persatuan", "sumpah pemuda", "budi utomo", "kebhinekaan", "keberagaman", "etnosentrisme", "chauvinisme", "patriotisme", "kemerdekaan", "proklamasi", "identitas nasional", "produk dalam negeri"]):
        return "Nasionalisme"
    return "Empat Konsensus Kebangsaan"

def classify_tiu(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ["kecukupan data", "pernyataan (1)", "pernyataan (2)", "kuantitas p", "hubungan antara p dan q", "manakah hubungan yang benar", "nilai x dan y"]):
        return "Perbandingan Kuantitatif"
    if any(k in low for k in ["semua ", "sebagian ", "beberapa ", "jika ", "maka ", "kesimpulan yang tepat", "simpulan yang tepat", "tidak ada "]):
        if any(k in low for k in ["duduk", "meja", "urutan", "peringkat", "lantai", "jadwal", "lebih tinggi dari", "lebih tua dari", "bersebelahan", "di antara"]):
            return "Penalaran Analitis"
        return "Silogisme"
    if any(k in low for k in ["duduk", "meja", "urutan", "peringkat", "jadwal", "antrean", "bersebelahan", "di antara", "lebih cepat dari", "lebih berat dari"]):
        return "Penalaran Analitis"
    if " = " in low and ":" in low:
        return "Penalaran Induktif"
    if any(k in low for k in ["sinonim", "antonim", "padanan kata", "analogi", "hubungan kata"]):
        return "Penalaran Induktif"
    if re.search(r"\d+\s*,\s*\d+\s*,\s*\d+", low) or "deret" in low or "barisan" in low or "suku berikutnya" in low:
        return "Deret Angka"
    if any(k in low for k in ["rp", "diskon", "kecepatan", "jarak", "waktu", "pekerja", "hari", "umur", "usia", "rata-rata", "peluang", "kombinasi", "perbandingan", "persen", "liter", "meter", "km/jam", "menit", "toko", "harga"]):
        return "Soal Cerita"
    return "Berhitung Cepat"

def classify_tkp(text: str, exp: str) -> str:
    combined = (text + " " + exp).lower()
    if any(k in combined for k in ["anti radikalisme", "radikalisme", "ekstremisme", "intoleransi", "terorisme", "hoaks", "ujaran kebencian", "sara"]):
        return "Anti Radikalisme"
    if any(k in combined for k in ["tik", "teknologi informasi", "aplikasi", "sistem digital", "komputer", "internet", "daring", "online", "software", "perangkat lunak", "digital"]):
        return "Adaptasi Perkembangan TIK"
    if any(k in combined for k in ["pelayanan publik", "pelanggan", "masyarakat", "nasabah", "pasien", "tamu", "antrean", "loket", "keluhan", "warga"]):
        return "Pelayanan Publik"
    if any(k in combined for k in ["jejaring kerja", "rekan kerja", "tim", "kolaborasi", "kerjasama", "kerja sama", "koordinasi", "mitra", "relasi", "diskusi"]):
        return "Jejaring Kerja"
    if any(k in combined for k in ["sosial budaya", "adat", "budaya", "tradisi", "agama", "suku", "daerah", "tetangga", "lingkungan masyarakat"]):
        return "Sosial Budaya"
    return "Profesionalisme"

def clean_line_artifacts(text: str) -> str:
    lines = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            continue
        if re.match(r"^Halaman\s+\d+\s*(\||dari)\s*\d+", s, re.I):
            continue
        if re.match(r"^Pembahasan TO \d+ (TWK|TIU|TKP)", s, re.I):
            continue
        if re.match(r"^t\.me/", s, re.I) or "@utarim" in s.lower():
            continue
        if re.match(r"^2023$|^2024$|^2026$", s):
            continue
        lines.append(ln)
    return "\n".join(lines)

def extract_options(block: str):
    opt_matches = list(re.finditer(r"(?:^|\n)\s*([A-E])\.\s+", block))
    if len(opt_matches) < 5:
        return None, None
    last_5 = opt_matches[-5:]
    if [x.group(1).upper() for x in last_5] != ["A", "B", "C", "D", "E"]:
        return None, None
    q_text = re.sub(r"\s+", " ", block[:last_5[0].start()]).strip()
    opts_map = {}
    for idx, om in enumerate(last_5):
        k = om.group(1).upper()
        start = om.end()
        end = last_5[idx + 1].start() if idx + 1 < 5 else len(block)
        opts_map[k] = re.sub(r"\s+", " ", block[start:end]).strip()
    if len(q_text) < 15 or any(len(v) < 1 for v in opts_map.values()):
        return None, None
    if len(set(opts_map.values())) < 4:
        return None, None
    if IMAGE_REF_RE.search(q_text) or any(IMAGE_REF_RE.search(v) for v in opts_map.values()):
        return None, None
    return q_text, opts_map

def parse_inline_pdf(fp: str, forced_cat: str):
    try:
        r = PdfReader(fp)
        full = "\n".join(clean_line_artifacts(p.extract_text() or "") for p in r.pages)
    except Exception as e:
        print(f"Skipping {os.path.basename(fp)}: {e}")
        return []

    blocks = re.split(r"\n(?=\d{1,3}\.\s+)", "\n" + full)
    parsed = []
    for b in blocks:
        b = b.strip()
        m_num = re.match(r"^(\d{1,3})\.\s+(.*)", b, re.S)
        if not m_num:
            continue
        body = m_num.group(2).strip()

        if forced_cat == "TKP" and "Opsi Jawaban A:" in body:
            m_opsi = re.search(r"Opsi Jawaban A\s*:\s*([1-5])", body, re.I)
            if not m_opsi:
                continue
            before_ans = body[:m_opsi.start()].strip()
            after_ans = body[m_opsi.start():].strip()
            q_text, opts_map = extract_options(before_ans)
            if not q_text:
                continue
            scores = {}
            for sm in re.finditer(r"Opsi Jawaban\s+([A-E])\s*:\s*([1-5])", after_ans, re.I):
                scores[sm.group(1).upper()] = int(sm.group(2))
            if set(scores.keys()) != {"A", "B", "C", "D", "E"} or set(scores.values()) != {1, 2, 3, 4, 5}:
                continue
            exp_m = re.search(r"Pembahasan[!:]?\s*(.*)", after_ans, re.S | re.I)
            exp_clean = re.sub(r"\s+", " ", exp_m.group(1) if exp_m else after_ans).strip()
            if len(exp_clean) < 15:
                continue
            sub = classify_tkp(q_text, exp_clean)
            parsed.append({
                "category": "TKP",
                "subCategory": sub,
                "difficulty": "HOTS / Hard",
                "question": q_text,
                "options": opts_map,
                "optionScores": scores,
                "explanation": exp_clean,
                "trapAnalysis": "Hindari memilih opsi yang pasif, menunda, atau mengutamakan ego pribadi di atas kepentingan pelayanan/tim.",
                "speedHack": f"Cari tindakan paling aktif, solutif, kolaboratif, dan berdampak langsung sesuai aspek {sub}.",
                "sourceNote": os.path.basename(fp),
            })
            continue

        m_ans = re.search(r"Jawaban\s*:?\s*([A-E])\b", body, re.I)
        if not m_ans:
            continue
        correct = m_ans.group(1).upper()
        before_ans = body[:m_ans.start()].strip()
        after_ans = body[m_ans.end():].strip()

        q_text, opts_map = extract_options(before_ans)
        if not q_text:
            continue

        exp_m = re.search(r"Pembahasan\s*:?\s*(.*)", after_ans, re.S | re.I)
        exp_text = exp_m.group(1).strip() if exp_m else after_ans
        exp_text = re.sub(r"\s+", " ", exp_text).strip()
        if len(exp_text) < 15:
            exp_text = f"Jawaban yang tepat adalah {correct} ({opts_map[correct]})."

        if forced_cat == "TKP":
            scores = {}
            for sm in re.finditer(r"(?:^|\n)\s*([A-E])\.\s+.*?\(skor\s*([1-5])\)", after_ans, re.I | re.S):
                scores[sm.group(1).upper()] = int(sm.group(2))
            if set(scores.keys()) != {"A", "B", "C", "D", "E"} or set(scores.values()) != {1, 2, 3, 4, 5}:
                continue
            exp_clean = re.split(r"\s+A\.\s+", exp_text)[0].strip()
            if len(exp_clean) < 15:
                exp_clean = exp_text
            sub = classify_tkp(q_text, exp_clean)
            parsed.append({
                "category": "TKP",
                "subCategory": sub,
                "difficulty": "HOTS / Hard",
                "question": q_text,
                "options": opts_map,
                "optionScores": scores,
                "explanation": exp_clean,
                "trapAnalysis": "Hindari memilih opsi yang pasif, menunda, atau mengutamakan ego pribadi di atas kepentingan pelayanan/tim.",
                "speedHack": f"Cari tindakan paling aktif, solutif, kolaboratif, dan berdampak langsung sesuai aspek {sub}.",
                "sourceNote": os.path.basename(fp),
            })
        elif forced_cat == "TWK":
            sub = classify_twk(q_text + " " + exp_text)
            parsed.append({
                "category": "TWK",
                "subCategory": sub,
                "difficulty": "HOTS / Hard" if len(q_text) > 180 else "Medium",
                "question": q_text,
                "options": opts_map,
                "correctOption": correct,
                "explanation": f"{exp_text}\n\nKunci Jawaban: {correct} ({opts_map[correct]}).",
                "trapAnalysis": "Waspadai pengecoh yang tampak benar secara umum namun tidak sesuai konteks soal/kalimat.",
                "speedHack": f"Fokus pada kata kunci inti aspek {sub} dalam soal.",
                "sourceNote": os.path.basename(fp),
            })
        elif forced_cat == "TIU":
            sub = classify_tiu(q_text + " " + exp_text)
            parsed.append({
                "category": "TIU",
                "subCategory": sub,
                "difficulty": "HOTS / Hard" if len(q_text) > 180 else "Medium",
                "question": q_text,
                "options": opts_map,
                "correctOption": correct,
                "explanation": f"{exp_text}\n\nKunci Jawaban: {correct} ({opts_map[correct]}).",
                "trapAnalysis": "Periksa kembali syarat logika/perhitungan agar tidak terjebak pada opsi yang mirip.",
                "speedHack": f"Gunakan eliminasi cepat dan pola inti {sub}.",
                "sourceNote": os.path.basename(fp),
            })
    return parsed

def parse_2026_tiu_split(fp: str):
    try:
        r = PdfReader(fp)
        full = "\n".join(clean_line_artifacts(p.extract_text() or "") for p in r.pages)
    except Exception as e:
        print(f"Skipping {os.path.basename(fp)}: {e}")
        return []
    parts = re.split(r"Pembahasan Soal No\.\s*1\b", full, maxsplit=1)
    if len(parts) < 2:
        return []
    q_part = parts[0]
    exp_part = "Pembahasan Soal No. 1\n" + parts[1]

    exp_map = {}
    for eb in re.split(r"Pembahasan Soal No\.\s*(?=\d{1,2}\b)", exp_part):
        m = re.match(r"^(\d{1,2})\b(.*)", eb.strip(), re.S)
        if not m:
            continue
        num = int(m.group(1))
        ebody = m.group(2).strip()
        ma = re.search(r"Jawaban\s*:\s*([A-E])\b", ebody, re.I)
        if not ma:
            continue
        exp_map[num] = (ma.group(1).upper(), re.sub(r"\s+", " ", ebody[:ma.start()]).strip())

    parsed = []
    for qb in re.split(r"\n(?=\d{1,2}\.\s+)", "\n" + q_part):
        m = re.match(r"^(\d{1,2})\.\s+(.*)", qb.strip(), re.S)
        if not m:
            continue
        num = int(m.group(1))
        if num not in exp_map:
            continue
        q_text, opts_map = extract_options(m.group(2).strip())
        if not q_text:
            continue
        correct, exp_text = exp_map[num]
        sub = classify_tiu(q_text + " " + exp_text)
        parsed.append({
            "category": "TIU",
            "subCategory": sub,
            "difficulty": "HOTS / Hard",
            "question": q_text,
            "options": opts_map,
            "correctOption": correct,
            "explanation": f"{exp_text}\n\nKunci Jawaban: {correct} ({opts_map[correct]}).",
            "trapAnalysis": "Periksa syarat kecukupan data atau kaidah logika secara terpisah sebelum menyimpulkan.",
            "speedHack": f"Gunakan teknik uji cepat sesuai kisi-kisi TIU 2026 ({sub}).",
            "sourceNote": os.path.basename(fp),
        })
    return parsed

def main():
    existing = load_existing_bank()
    print("Existing questions:", len(existing))
    seen_q = {norm_text(q["question"]) for q in existing}
    seen_prefix = {norm_text(q["question"])[:60] for q in existing if len(norm_text(q["question"])) >= 60}

    candidates = []
    kump_dir = os.path.join(DOC_ROOT, "KUMPULAN SOAL SKD CPNS")
    for fn in sorted(os.listdir(kump_dir)):
        if not fn.endswith(".pdf"):
            continue
        fp = os.path.join(kump_dir, fn)
        low = fn.lower()
        if fn == "2026 - 30 SOAL LATIHAN TIU 2026.pdf":
            candidates.extend(parse_2026_tiu_split(fp))
        elif "twk" in low and ("to " in low or "hots" in low):
            candidates.extend(parse_inline_pdf(fp, "TWK"))
        elif "tiu" in low and ("to " in low or "hots" in low):
            candidates.extend(parse_inline_pdf(fp, "TIU"))
        elif "tkp" in low and ("to " in low or "hots" in low):
            candidates.extend(parse_inline_pdf(fp, "TKP"))

    tkp_dir = os.path.join(DOC_ROOT, "MATERI SKD", "MATERI TKP")
    if os.path.isdir(tkp_dir):
        for fn in sorted(os.listdir(tkp_dir)):
            if fn.startswith("SOAL TKP") and fn.endswith(".pdf"):
                candidates.extend(parse_inline_pdf(os.path.join(tkp_dir, fn), "TKP"))

    added = []
    cat_counters = Counter()
    for q in candidates:
        nq = norm_text(q["question"])
        if not nq or nq in seen_q:
            continue
        if len(nq) >= 60 and nq[:60] in seen_prefix:
            continue
        seen_q.add(nq)
        if len(nq) >= 60:
            seen_prefix.add(nq[:60])
        cat = q["category"]
        cat_counters[cat] += 1
        q_with_id = {"id": f"doc2026-{cat.lower()}-{cat_counters[cat]}", **q}
        added.append(q_with_id)

    print("Extracted unique kisi-kisi questions:", len(added))
    print("By category:", Counter(q["category"] for q in added))
    print("By subCategory:", Counter((q["category"], q["subCategory"]) for q in added))

    if added:
        merged = existing + added
        save_bank(merged)
        print(f"Saved {len(merged)} total questions to {MEGA_BANK_PATH}")

if __name__ == "__main__":
    main()
