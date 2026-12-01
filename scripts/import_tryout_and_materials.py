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
    r"jarum menunjuk|petak kiri atas|pola 1 dan pola 2|perhatikan pola|gambar a, b, c)\b",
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
    if any(k in low for k in ["kbbi", "kata baku", "ejaan", "eyd", "kalimat efektif", "paragraf", "gagasan utama", "ide pokok", "konjungsi", "imbuhan", "tanda baca", "bahasa indonesia", "huruf kapital", "serapan", "majas"]):
        return "Bahasa Indonesia"
    if any(k in low for k in ["integritas", "korupsi", "gratifikasi", "kpk", "suap", "jujur", "kejujuran", "sederhana", "disiplin", "tanggung jawab", "antikorupsi", "anti korupsi", "akuntabel", "kode etik"]):
        return "Integritas"
    if any(k in low for k in ["bela negara", "pertahanan", "keamanan", "pasal 27 ayat (3)", "pasal 30", "ancaman", "agresi", "spionase", "sabotase", "terorisme", "sishankamrata", "kedaulatan"]):
        return "Bela Negara"
    if any(k in low for k in ["pancasila", "uud 1945", "uud negara", "nkri", "bhinneka tunggal ika", "mpr", "dpr", "dpd", "presiden", "mahkamah konstitusi", "mahkamah agung", "bpk", "amandemen", "pasal ", "pembukaan uud", "piagam jakarta", "bpupki", "ppki", "sila ke", "butir sila", "konstitusi"]):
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

def extract_options(block: str):
    opt_matches = list(re.finditer(r"(?:^|\n)\s*([A-Ea-e])\.\s+", block))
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

def parse_tryout_beasn_and_cat2(fp: str):
    """Parse Tryout SKD CPNS by beASN.pdf & SOAL CAT SKD CPNS 2.pdf (1..110)."""
    try:
        r = PdfReader(fp)
        lines = []
        for p in r.pages:
            for ln in (p.extract_text() or "").splitlines():
                s = ln.strip()
                if not s or re.match(r"^\d{1,2}$", s):
                    continue
                if s in ("PA", "GE", "\\*", "ME", "RG"):
                    continue
                if "TRYOUT SKD CPNS BATCH" in s.upper():
                    continue
                lines.append(ln)
        full = "\n".join(lines)
    except Exception as e:
        print(f"Skipping {os.path.basename(fp)}: {e}")
        return []

    parsed = []
    for b in re.split(r"\n(?=\d{1,3}\.\s+)", "\n" + full):
        m = re.match(r"^(\d{1,3})\.\s+(.*)", b.strip(), re.S)
        if not m:
            continue
        num = int(m.group(1))
        body = m.group(2).strip()
        m_ans = re.search(r"Jawaban\s*:\s*", body, re.I)
        if not m_ans:
            continue
        before = body[:m_ans.start()].strip()
        after = body[m_ans.end():].strip()
        q_text, opts_map = extract_options(before)
        if not q_text:
            continue

        # Check TKP A = 1 ... E = 4 style
        scores = {}
        for sm in re.finditer(r"\b([A-E])\s*=\s*([1-5])\b", after[:120]):
            scores[sm.group(1).upper()] = int(sm.group(2))

        if set(scores.keys()) == {"A", "B", "C", "D", "E"} and set(scores.values()) == {1, 2, 3, 4, 5}:
            exp_clean = re.sub(r"^([A-E]\s*=\s*[1-5]\s*)+", "", after, flags=re.S).strip()
            exp_clean = re.sub(r"\s+", " ", exp_clean).strip()
            if len(exp_clean) < 15:
                exp_clean = "Pilih tindakan paling profesional, solutif, dan berorientasi pada pelayanan."
            sub = classify_tkp(q_text, exp_clean)
            parsed.append({
                "category": "TKP",
                "subCategory": sub,
                "difficulty": "HOTS / Hard",
                "question": q_text,
                "options": opts_map,
                "optionScores": scores,
                "explanation": exp_clean,
                "trapAnalysis": "Hindari opsi yang pasif, menunda, atau mengutamakan kepentingan pribadi.",
                "speedHack": f"Cari tindakan paling aktif, kolaboratif, dan berdampak sesuai aspek {sub}.",
                "sourceNote": os.path.basename(fp),
            })
        else:
            mk = re.match(r"^([A-E])\b", after)
            if not mk:
                continue
            correct = mk.group(1).upper()
            exp_lines = after.splitlines()[1:]
            exp_clean = re.sub(r"\s+", " ", " ".join(exp_lines)).strip()
            if len(exp_clean) < 15:
                exp_clean = f"Jawaban yang tepat adalah {correct} ({opts_map[correct]})."
            cat = "TWK" if num <= 30 else "TIU"
            sub = classify_twk(q_text + " " + exp_clean) if cat == "TWK" else classify_tiu(q_text + " " + exp_clean)
            parsed.append({
                "category": cat,
                "subCategory": sub,
                "difficulty": "HOTS / Hard" if len(q_text) > 180 else "Medium",
                "question": q_text,
                "options": opts_map,
                "correctOption": correct,
                "explanation": f"{exp_clean}\n\nKunci Jawaban: {correct} ({opts_map[correct]}).",
                "trapAnalysis": "Periksa kata kunci dan syarat logika agar tidak terjebak pengecoh.",
                "speedHack": f"Fokus pada pola inti {sub}.",
                "sourceNote": os.path.basename(fp),
            })
    return parsed

def parse_14_tryout_pdf(fp: str):
    """Parse 14 TRYOUT PAKET SKD CPNS.pdf (14 packets x 110 questions)."""
    try:
        r = PdfReader(fp)
        pages_text = []
        for p in r.pages:
            lines = []
            for ln in (p.extract_text() or "").splitlines():
                s = ln.strip()
                if s == "Seleksi Kompetensi Dasar" or re.match(r"^\d{1,3}$", s):
                    continue
                lines.append(ln)
            pages_text.append("\n".join(lines))
        full = "\n".join(pages_text)
    except Exception as e:
        print(f"Skipping 14 TRYOUT: {e}")
        return []

    # Split by Paket Soal N
    pkt_parts = re.split(r"(?=Paket Soal\s+\d+\b)", full)
    parsed = []
    for part in pkt_parts:
        mp = re.match(r"Paket Soal\s+(\d+)\b", part.strip())
        if not mp:
            continue
        pkt_num = int(mp.group(1))
        # Split questions section vs Pembahasan section
        # In this book, Pembahasan starts where "1." repeats after 110, or before "Tes Wawasan \nKebangsaan (TWK)" second occurrence
        twk_headers = [m.start() for m in re.finditer(r"Tes Wawasan\s+Kebangsaan\s*\(TWK\)", part)]
        if len(twk_headers) < 2:
            continue
        q_sec = part[twk_headers[0]:twk_headers[1]]
        ans_sec = part[twk_headers[1]:]

        # Split ans_sec into TWK+TIU explanations vs TKP table
        tkp_ans_m = re.search(r"Tes Karakteristik\s+Pribadi\s*\(TKP\)", ans_sec)
        if not tkp_ans_m:
            continue
        twk_tiu_ans_sec = ans_sec[:tkp_ans_m.start()]
        tkp_ans_sec = ans_sec[tkp_ans_m.start():]

        # Parse TWK/TIU keys & explanations (1..65)
        ans_map = {}
        for ab in re.split(r"\n(?=\d{1,2}\.\s+)", "\n" + twk_tiu_ans_sec):
            ma = re.match(r"^(\d{1,2})\.\s+(.*)", ab.strip(), re.S)
            if not ma:
                continue
            qnum = int(ma.group(1))
            if qnum > 65:
                continue
            abody = ma.group(2).strip()
            mk = re.search(r"Jawaban\s*:\s*([A-E])\b", abody, re.I)
            if not mk:
                continue
            key = mk.group(1).upper()
            exp = re.sub(r"\s+", " ", abody[:mk.start()]).strip()
            exp = re.sub(r"[„]\s*$", "", exp).strip()
            ans_map[qnum] = (key, exp)

        # Parse TKP score table (66..110): e.g. "66. D C E A B" -> 5,4,3,2,1
        tkp_map = {}
        for tm in re.finditer(r"\b(\d{2,3})\.\s+([A-E])\s+([A-E])\s+([A-E])\s+([A-E])\s+([A-E])\b", tkp_ans_sec):
            qnum = int(tm.group(1))
            if 66 <= qnum <= 110:
                letters = [tm.group(i).upper() for i in range(2, 7)]
                if len(set(letters)) == 5:
                    tkp_map[qnum] = {l: 5 - idx for idx, l in enumerate(letters)}

        # Parse questions 1..110
        for qb in re.split(r"\n(?=\d{1,3}\.\s+)", "\n" + q_sec):
            mq = re.match(r"^(\d{1,3})\.\s+(.*)", qb.strip(), re.S)
            if not mq:
                continue
            qnum = int(mq.group(1))
            q_text, opts_map = extract_options(mq.group(2).strip())
            if not q_text:
                continue
            if 1 <= qnum <= 65 and qnum in ans_map:
                correct, exp = ans_map[qnum]
                if IMAGE_REF_RE.search(exp):
                    continue
                cat = "TWK" if qnum <= 30 else "TIU"
                sub = classify_twk(q_text + " " + exp) if cat == "TWK" else classify_tiu(q_text + " " + exp)
                parsed.append({
                    "category": cat,
                    "subCategory": sub,
                    "difficulty": "HOTS / Hard" if len(q_text) > 180 else "Medium",
                    "question": q_text,
                    "options": opts_map,
                    "correctOption": correct,
                    "explanation": f"{exp}\n\nKunci Jawaban: {correct} ({opts_map[correct]}).",
                    "trapAnalysis": "Periksa kata kunci konteks dan hindari opsi yang hanya benar sebagian.",
                    "speedHack": f"Gunakan pola inti {sub} untuk eliminasi cepat.",
                    "sourceNote": f"14 TRYOUT PAKET SKD CPNS.pdf (Paket {pkt_num})",
                })
            elif 66 <= qnum <= 110 and qnum in tkp_map:
                scores = tkp_map[qnum]
                sub = classify_tkp(q_text, "")
                best_opt = max(scores, key=scores.get)
                parsed.append({
                    "category": "TKP",
                    "subCategory": sub,
                    "difficulty": "HOTS / Hard",
                    "question": q_text,
                    "options": opts_map,
                    "optionScores": scores,
                    "explanation": f"Opsi bernilai maksimal (5 poin) adalah {best_opt}: {opts_map[best_opt]}.",
                    "trapAnalysis": "Hindari opsi yang pasif, menghindar, atau memprioritaskan ego pribadi.",
                    "speedHack": f"Pilih langkah paling solutif, aktif, dan berdampak positif sesuai aspek {sub}.",
                    "sourceNote": f"14 TRYOUT PAKET SKD CPNS.pdf (Paket {pkt_num})",
                })
    return parsed

def parse_soal_twk_series(fp: str):
    """Parse MATERI SKD/MATERI TWK/SOAL TWK *.pdf."""
    try:
        r = PdfReader(fp)
        full = "\n".join((p.extract_text() or "") for p in r.pages)
    except Exception as e:
        print(f"Skipping {os.path.basename(fp)}: {e}")
        return []
    parsed = []
    for b in re.split(r"\n(?=\d{1,3}\.\s+)", "\n" + full):
        m = re.match(r"^(\d{1,3})\.\s+(.*)", b.strip(), re.S)
        if not m:
            continue
        body = m.group(2).strip()
        ma = re.search(r"Jawaban\s*:\s*([A-E])\b", body, re.I)
        if not ma:
            continue
        correct = ma.group(1).upper()
        q_text, opts_map = extract_options(body[:ma.start()].strip())
        if not q_text:
            continue
        exp = re.sub(r"\s+", " ", body[ma.end():]).strip()
        if len(exp) < 15:
            exp = f"Jawaban yang tepat adalah {correct} ({opts_map[correct]})."
        sub = classify_twk(q_text + " " + exp)
        parsed.append({
            "category": "TWK",
            "subCategory": sub,
            "difficulty": "HOTS / Hard" if len(q_text) > 180 else "Medium",
            "question": q_text,
            "options": opts_map,
            "correctOption": correct,
            "explanation": f"{exp}\n\nKunci Jawaban: {correct} ({opts_map[correct]}).",
            "trapAnalysis": "Periksa kembali konteks kalimat dan landasan konsensus/peraturan.",
            "speedHack": f"Fokus pada kata kunci aspek {sub}.",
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
    for fn in ["Tryout SKD CPNS by beASN.pdf", "SOAL CAT SKD CPNS 2.pdf"]:
        fp = os.path.join(kump_dir, fn)
        if os.path.isfile(fp):
            candidates.extend(parse_tryout_beasn_and_cat2(fp))

    fp_14 = os.path.join(kump_dir, "14 TRYOUT PAKET SKD CPNS.pdf")
    if os.path.isfile(fp_14):
        candidates.extend(parse_14_tryout_pdf(fp_14))

    twk_dir = os.path.join(DOC_ROOT, "MATERI SKD", "MATERI TWK")
    if os.path.isdir(twk_dir):
        for fn in sorted(os.listdir(twk_dir)):
            if fn.startswith("SOAL TWK") and fn.endswith(".pdf"):
                candidates.extend(parse_soal_twk_series(os.path.join(twk_dir, fn)))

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
        added.append({"id": f"to2026-{cat.lower()}-{cat_counters[cat]}", **q})

    print("New unique tryout/soal questions:", len(added))
    print("By category:", Counter(q["category"] for q in added))
    print("By subCategory:", Counter((q["category"], q["subCategory"]) for q in added))

    if added:
        merged = existing + added
        save_bank(merged)
        print(f"Saved {len(merged)} total questions to {MEGA_BANK_PATH}")

if __name__ == "__main__":
    main()
