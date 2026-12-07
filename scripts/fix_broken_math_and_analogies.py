import json
import re

MEGA_BANK_PATH = "/Users/risanggalih/Desktop/cpns/src/data/megaBank.ts"

FIXES = {
    "doc2026-tiu-39": {
        "question": "(57/3) + 0,35 × 70 − 1 = ...",
        "explanation": "Kerjakan pembagian dan perkalian terlebih dahulu:\n57/3 = 19\n0,35 × 70 = 24,5\nMaka: 19 + 24,5 − 1 = 42,5.\n\nKunci Jawaban: C (42,5).",
        "speedHack": "57 ÷ 3 = 19; 0,35 × 70 = 3,5 × 7 = 24,5 -> 19 + 24,5 − 1 = 42,5."
    },
    "doc2026-tiu-40": {
        "question": "√(3² + 5² + 7² + 2³ + 71) = ...",
        "explanation": "Hitung nilai di dalam akar:\n3² + 5² + 7² + 2³ + 71 = 9 + 25 + 49 + 8 + 71 = 162.\nSederhanakan akar: √162 = √(81 × 2) = 9√2.\n\nKunci Jawaban: D (9√2).",
        "speedHack": "9 + 25 + 49 + 8 + 71 = 162 = 81 × 2 -> √162 = 9√2."
    },
    "doc2026-tiu-61": {
        "question": "Jika a = (15/12) × (10/18) × (3/7) dan b = (15/12) × (7/18) × (5/7), maka...",
        "explanation": "Coret faktor yang sama pada a dan b (keduanya sama-sama dikali 15/12 dan berpenyebut 18 × 7):\n- Sisa pembilang a = 10 × 3 = 30\n- Sisa pembilang b = 7 × 5 = 35\nKarena 30 < 35, maka a < b.\n\nKunci Jawaban: C (a < b).",
        "speedHack": "Coret faktor kembar (15/12, penyebut 18 dan 7): bandingkan pembilangnya saja -> 10×3 (30) < 7×5 (35) -> a < b."
    },
    "doc2026-tiu-62": {
        "question": "−5² + 30 × 120 ÷ 0,5 = ...",
        "explanation": "Kerjakan pangkat dan perkalian/pembagian terlebih dahulu:\n−5² = −25\n30 × 120 ÷ 0,5 = 3.600 × 2 = 7.200\nMaka: −25 + 7.200 = 7.175.\n\nKunci Jawaban: C (7.175).",
        "speedHack": "30 × 120 × 2 = 7.200, lalu 7.200 − 25 = 7.175."
    },
    "doc2026-tiu-63": {
        "question": "3,20 × 75% + (6/8) ÷ (1/3) = ...",
        "options": {"A": "8,98", "B": "5,79", "C": "4,65", "D": "5%", "E": "3 2/5"},
        "explanation": "Ubah ke pecahan/desimal:\n3,20 × 75% = 3,20 × 3/4 = 2,40\n(6/8) ÷ (1/3) = (6/8) × 3 = 18/8 = 2,25\nTotal: 2,40 + 2,25 = 4,65.\n\nKunci Jawaban: C (4,65).",
        "speedHack": "3,2 × 3/4 = 2,40; 6/8 × 3 = 2,25 -> 2,40 + 2,25 = 4,65."
    },
    "doc2026-tiu-64": {
        "question": "27% × (2/5) − 120 ÷ (5/7) = ...",
        "explanation": "Hitung masing-masing suku:\n27% × (2/5) = 0,27 × 0,4 = 0,108\n120 ÷ (5/7) = 120 × 7/5 = 24 × 7 = 168\nMaka: 0,108 − 168 ≈ −167,9.\n\nKunci Jawaban: B (-167,9).",
        "speedHack": "120 × 7/5 = 168, dan 0,27 × 0,4 ≈ 0,1 -> 0,1 − 168 = −167,9."
    },
    "doc2026-tiu-83": {
        "question": "Jika a = 0,875 × (2/9) × (3/4) dan b = (7/8) × (3/4) × 0,222..., maka...",
        "explanation": "Gunakan pecahan istimewa: 0,875 = 7/8 dan 0,222... = 2/9.\nTerlihat bahwa faktor-faktor pada a dan b identik (hanya urutan perkaliannya yang ditukar), sehingga a = b.\n\nKunci Jawaban: C (a=b).",
        "speedHack": "0,875 = 7/8 dan 0,222... = 2/9 -> semua faktor a dan b sama persis -> a = b."
    },
    "doc2026-tiu-84": {
        "question": "(2/9) ÷ 0,5 + 0,625 × 10 − 1,0 = ...",
        "explanation": "Hitung pembagian dan perkalian lebih dulu:\n(2/9) ÷ 0,5 = (2/9) × 2 = 4/9 ≈ 0,44\n0,625 × 10 = 6,25\nMaka: 0,44 + 6,25 − 1,0 = 5,69.\n\nKunci Jawaban: E (5,69).",
        "speedHack": "4/9 ≈ 0,44; 6,25 − 1 = 5,25 -> 5,25 + 0,44 = 5,69."
    },
    "doc2026-tiu-104": {
        "question": "8³ − 12 + 3 × 0,25 − (57/3) = ...",
        "options": {"A": "490,25", "B": "491,25", "C": "481,75", "D": "482,75", "E": "480,50"},
        "explanation": "Hitung pangkat, perkalian, dan pembagian terlebih dahulu:\n8³ = 512\n3 × 0,25 = 0,75\n57/3 = 19\nMaka: 512 − 12 + 0,75 − 19 = 500 − 19 + 0,75 = 481,75.\n\nKunci Jawaban: C (481,75).",
        "speedHack": "512 − 12 = 500; 500 − 19 + 0,75 = 481,75."
    },
    "doc2026-tiu-105": {
        "question": "(2023 × 2023 − 2022 × 2022) / (2023 × 2024 − 2024 × 2023 + 2023 + 2022) = ...",
        "explanation": "Gunakan identitas a² − b² = (a + b)(a − b):\nPembilang = 2023² − 2022² = (2023 + 2022)(2023 − 2022) = (2023 + 2022) × 1.\nPenyebut = (2023×2024 − 2024×2023) + 2023 + 2022 = 0 + 2023 + 2022.\nMaka hasilnya = (2023 + 2022) / (2023 + 2022) = 1.\n\nKunci Jawaban: B (1).",
        "speedHack": "2023×2024 − 2024×2023 = 0; pembilang (a+b)(a−b) ÷ penyebut (a+b) = a − b = 2023 − 2022 = 1."
    },
    "doc2026-tiu-166": {
        "question": "√(13 + 12) − 2 8/9 + 7 9/3 = ...",
        "explanation": "Sederhanakan tiap suku:\n√(13 + 12) = √25 = 5\n2 8/9 = 26/9 ≈ 2,88\n7 9/3 = 7 + 3 = 10\nMaka: 5 − 2,88 + 10 = 15 − 2,88 = 12,12.\n\nKunci Jawaban: B (12,12).",
        "speedHack": "5 + 10 − 2,88 = 12,12."
    },
    "doc2026-tiu-190": {
        "question": "(8/21 + 3 3/7 − 2/3) × 0,5 = ...",
        "options": {"A": "1,75", "B": "1 8/14", "C": "1 9/21", "D": "1 6/7", "E": "1"},
        "explanation": "Samakan penyebut menjadi 21 (ingat 3 3/7 = 24/7 = 72/21 dan 2/3 = 14/21):\n(8 + 72 − 14) / 21 × 1/2 = (66/21) × 1/2 = (22/7) × 1/2 = 22/14 = 1 8/14.\n\nKunci Jawaban: B (1 8/14).",
        "speedHack": "Samakan penyebut ke 21: (8 + 72 − 14)/21 = 66/21 = 22/7, lalu × 1/2 = 22/14 = 1 8/14."
    },
    "to2026-tiu-21": {
        "question": "Diketahui nilai X dan Y sebagai berikut:\n\nX | Y\n9 / 3⁻² | 3³ × log₄ 64\n\nPernyataan yang benar dari hubungan kedua variabel di atas adalah...",
        "options": {"A": "X = Y", "B": "X < Y", "C": "X = 2Y", "D": "X = 2/Y", "E": "Hubungan antara X dan Y tidak dapat ditentukan"},
        "explanation": "Hitung masing-masing nilai:\nX = 9 / 3⁻² = 3² × 3² = 3⁴ = 81.\nY = 3³ × log₄ 64 = 27 × 3 = 81.\nJadi X = Y.\n\nKunci Jawaban: A (X = Y).",
        "speedHack": "X = 9 × 9 = 81; Y = 27 × 3 = 81 (karena 4³ = 64) -> X = Y."
    }
}


def main():
    with open(MEGA_BANK_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r'const rawBankJson: string = ("[\s\S]*?");', content)
    if not m:
        raise RuntimeError("Could not find rawBankJson in megaBank.ts")

    data = json.loads(json.loads(m.group(1)))

    # Remove remaining old word-analogy questions (e.g., "Mata : .... = .... : Ranjang")
    kept = []
    removed_analogy = 0
    fixed_math = 0

    for q in data:
        qt = q["question"]
        if q["subCategory"] != "Figural (Analogi)" and re.search(r"^[A-Za-zÀ-ÿ\s]+:\s*\.{3,4}\s*=\s*\.{3,4}\s*:", qt.strip()):
            removed_analogy += 1
            continue
        if q["subCategory"] != "Figural (Analogi)" and re.search(r"^[A-Za-zÀ-ÿ\s]+:\s*[A-Za-zÀ-ÿ\s]+\s*=\s*\.{3,4}\s*:\s*\.{3,4}$", qt.strip()):
            removed_analogy += 1
            continue

        if q["id"] in FIXES:
            q.update(FIXES[q["id"]])
            fixed_math += 1

        kept.append(q)

    new_json_str = json.dumps(json.dumps(kept, ensure_ascii=False))
    header = (
        f"// Mega Question Bank - {len(kept):,} Unique High-Yield CPNS 2026 Questions\n"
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

    print(f"Fixed {fixed_math} broken-math questions, removed {removed_analogy} old word-analogy questions. Total: {len(kept)}")


if __name__ == "__main__":
    main()
