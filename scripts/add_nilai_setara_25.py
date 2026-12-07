import json
import re
from fractions import Fraction

MEGA_BANK_PATH = "/Users/risanggalih/Desktop/cpns/src/data/megaBank.ts"
KEYS = ["A", "B", "C", "D", "E"]


def fmt_dec(val: float) -> str:
    if abs(val - round(val)) < 1e-9:
        return str(int(round(val)))
    s = f"{val:.4f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def make_opts(ans_str: str, distractors: list[str], idx: int):
    target_key = KEYS[idx % 5]
    opts = {}
    d_iter = iter(distractors)
    for k in KEYS:
        opts[k] = ans_str if k == target_key else next(d_iter)
    return opts, target_key


# 25 diverse "Nilai yang setara dengan ..." questions (mixed decimals, fractions, percents, powers)
PROBLEMS = [
    ("0,375 + (5/8 × 4/5) − 25% × 2", 0.375 + (5/8 * 4/5) - 0.25 * 2, "3/8 + 1/2 − 1/2 = 3/8 = 0,375", "Ubah 0,375 = 3/8 dan 25% = 1/4; (5/8 × 4/5 = 1/2) saling habis dengan −(25% × 2 = 1/2).", [0.25, 0.5, 0.625, 0.75]),
    ("(0,8)² ÷ 0,16 + 20% × 15", (0.8**2) / 0.16 + 0.20 * 15, "0,64 ÷ 0,16 + 3 = 4 + 3 = 7", "0,64 ÷ 0,16 = 64 ÷ 16 = 4, lalu 20% × 15 = 3 -> 4 + 3 = 7.", [5, 6, 8, 9]),
    ("1/4 + (2/5 × 15/8) − 0,25", 0.25 + (2/5 * 15/8) - 0.25, "1/4 dan −0,25 saling habis -> tersisa 2/5 × 15/8 = 3/4 = 0,75", "Coret 1/4 − 0,25 = 0 dulu! Sisa 30/40 = 0,75.", [0.5, 0.6, 0.85, 1.0]),
    ("12,5% × 32 + (3/4 ÷ 0,25)", 0.125 * 32 + (0.75 / 0.25), "1/8 × 32 + 3 = 4 + 3 = 7", "12,5% = 1/8 (×32 = 4); 0,75 ÷ 0,25 = 3 -> 4 + 3 = 7.", [5, 6, 8, 10]),
    ("(0,5)³ × 16 + 35% × 20", (0.5**3) * 16 + 0.35 * 20, "1/8 × 16 + 7 = 2 + 7 = 9", "(0,5)³ = 1/8 -> 1/8 × 16 = 2; 35% × 20 = 7 -> 9.", [6, 7, 8, 11]),
    ("0,625 × 24 − (3/5 × 10) + 1/2", 0.625 * 24 - (3/5 * 10) + 0.5, "5/8 × 24 − 6 + 0,5 = 15 − 6 + 0,5 = 9,5", "0,625 = 5/8 -> 5/8 × 24 = 15; 15 − 6 + 0,5 = 9,5.", [8.5, 9, 10, 10.5]),
    ("(1,2)² ÷ 0,36 − 50% × 4", (1.2**2) / 0.36 - 0.5 * 4, "1,44 ÷ 0,36 − 2 = 4 − 2 = 2", "144 ÷ 36 = 4, lalu 4 − 2 = 2.", [1, 1.5, 3, 4]),
    ("7/8 − 0,375 + (40% × 2,5)", 7/8 - 0.375 + 0.4 * 2.5, "7/8 − 3/8 + 1 = 4/8 + 1 = 1,5", "0,375 = 3/8 -> 7/8 − 3/8 = 0,5; 40% × 2,5 = 1 -> 1,5.", [1, 1.25, 1.75, 2]),
    ("0,75 ÷ 0,15 + (1/6 × 18) − 2", 0.75 / 0.15 + (1/6 * 18) - 2, "5 + 3 − 2 = 6", "75 ÷ 15 = 5, 18 ÷ 6 = 3 -> 5 + 3 − 2 = 6.", [4, 5, 7, 8]),
    ("(0,4)² ÷ 0,08 + 60% × 5", (0.4**2) / 0.08 + 0.6 * 5, "0,16 ÷ 0,08 + 3 = 2 + 3 = 5", "16 ÷ 8 = 2, 60% × 5 = 3 -> 2 + 3 = 5.", [3, 4, 6, 7]),
    ("3/5 + 0,4 − (2/3 × 0,75)", 3/5 + 0.4 - (2/3 * 0.75), "0,6 + 0,4 − (2/3 × 3/4) = 1 − 0,5 = 0,5", "3/5 + 0,4 = 1, lalu 2/3 × 3/4 = 1/2 -> 1 − 0,5 = 0,5.", [0.25, 0.75, 1, 1.25]),
    ("0,875 × 16 − (25% × 12) + 1", 0.875 * 16 - (0.25 * 12) + 1, "7/8 × 16 − 3 + 1 = 14 − 3 + 1 = 12", "0,875 = 7/8 -> 7/8 × 16 = 14; 14 − 3 + 1 = 12.", [10, 11, 13, 14]),
    ("(0,9)² ÷ 0,27 + 15% × 20", (0.9**2) / 0.27 + 0.15 * 20, "0,81 ÷ 0,27 + 3 = 3 + 3 = 6", "81 ÷ 27 = 3, 15% × 20 = 3 -> 6.", [4, 5, 7, 9]),
    ("5/6 × 12 + (0,125 × 24) − 4", (5/6 * 12) + (0.125 * 24) - 4, "10 + (1/8 × 24) − 4 = 10 + 3 − 4 = 9", "5/6 × 12 = 10 dan 1/8 × 24 = 3 -> 13 − 4 = 9.", [7, 8, 10, 11]),
    ("2,4 ÷ 0,6 + (30% × 15) − 0,5", 2.4 / 0.6 + 0.3 * 15 - 0.5, "4 + 4,5 − 0,5 = 8", "24 ÷ 6 = 4, 4,5 − 0,5 = 4 -> 4 + 4 = 8.", [6, 7, 8.5, 9]),
    ("(1/2)³ × 40 + (0,2 × 15)", (0.5**3) * 40 + 0.2 * 15, "1/8 × 40 + 3 = 5 + 3 = 8", "1/8 × 40 = 5, 0,2 × 15 = 3 -> 8.", [6, 7, 9, 10]),
    ("0,333... × 27 + (75% × 8) − 5", 9 + (0.75 * 8) - 5, "1/3 × 27 + 6 − 5 = 9 + 6 − 5 = 10", "0,333... = 1/3 -> 9 + 6 − 5 = 10.", [8, 9, 11, 12]),
    ("0,666... × 18 − (4/5 × 5) + 0,5", 12 - 4 + 0.5, "2/3 × 18 − 4 + 0,5 = 12 − 4 + 0,5 = 8,5", "0,666... = 2/3 -> 2/3 × 18 = 12; 12 − 4 + 0,5 = 8,5.", [7.5, 8, 9, 9.5]),
    ("(1,5)² ÷ 0,45 + 10% × 30", (1.5**2) / 0.45 + 0.1 * 30, "2,25 ÷ 0,45 + 3 = 5 + 3 = 8", "225 ÷ 45 = 5, lalu 5 + 3 = 8.", [6, 7, 9, 10]),
    ("4/7 × 21 + (0,25 × 16) − 6", (4/7 * 21) + (0.25 * 16) - 6, "12 + 4 − 6 = 10", "4 × 3 + 4 − 6 = 10.", [8, 9, 11, 12]),
    ("80% × 15 − (0,375 × 16) + 3/2", 0.8 * 15 - 0.375 * 16 + 1.5, "12 − (3/8 × 16) + 1,5 = 12 − 6 + 1,5 = 7,5", "12 − 6 + 1,5 = 7,5.", [6.5, 7, 8, 8.5]),
    ("(0,2)² × 50 + (3/8 × 24)", (0.2**2) * 50 + (3/8 * 24), "0,04 × 50 + 9 = 2 + 9 = 11", "0,04 × 50 = 2 dan 3/8 × 24 = 9 -> 11.", [9, 10, 12, 13]),
    ("1,8 ÷ 0,09 − (5/4 × 8) + 2,5", 1.8 / 0.09 - (5/4 * 8) + 2.5, "20 − 10 + 2,5 = 12,5", "180 ÷ 9 = 20, 5/4 × 8 = 10 -> 10 + 2,5 = 12,5.", [10.5, 11.5, 12, 13.5]),
    ("3/10 + 0,7 + (12,5% × 48)", 0.3 + 0.7 + 0.125 * 48, "1 + (1/8 × 48) = 1 + 6 = 7", "3/10 + 0,7 = 1, lalu 1/8 × 48 = 6 -> 7.", [5, 6, 8, 9]),
    ("(0,7)² ÷ 0,07 + (35% × 20) − 4", (0.7**2) / 0.07 + 0.35 * 20 - 4, "0,49 ÷ 0,07 + 7 − 4 = 7 + 7 − 4 = 10", "49 ÷ 7 = 7, 35% × 20 = 7 -> 14 − 4 = 10.", [8, 9, 11, 12]),
]


def main():
    with open(MEGA_BANK_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r'const rawBankJson: string = ("[\s\S]*?");', content)
    if not m:
        raise RuntimeError("Could not find rawBankJson in megaBank.ts")

    existing = json.loads(json.loads(m.group(1)))

    # Fix (0,6)2 -> (0,6)² in doc2026-tiu-8 if present
    for q in existing:
        if q["id"] == "doc2026-tiu-8":
            q["question"] = q["question"].replace("(0,6)2", "(0,6)²")

    existing_ids = {q["id"] for q in existing}
    added = []
    for idx, (expr, val, exp, hack, dists) in enumerate(PROBLEMS):
        qid = f"setara2026-tiu-{idx+1}"
        if qid in existing_ids:
            continue
        ans_str = fmt_dec(val)
        dist_strs = [fmt_dec(d) for d in dists]
        opts, key = make_opts(ans_str, dist_strs, idx)
        added.append({
            "id": qid,
            "category": "TIU",
            "subCategory": "Berhitung Cepat",
            "difficulty": "Medium",
            "question": f"Nilai yang setara dengan {expr} adalah...",
            "options": opts,
            "correctOption": key,
            "explanation": f"Sederhanakan operasi campuran:\n{exp}.\n\nKunci Jawaban: {key} ({ans_str}).",
            "trapAnalysis": "Salah mendahulukan penjumlahan/pengurangan sebelum perkalian/pembagian, atau keliru menggeser koma desimal.",
            "speedHack": hack,
            "sourceNote": "Paket Latihan Operasi Campuran & Nilai Setara 2026"
        })

    merged = existing + added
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

    print(f"Added {len(added)} Nilai Setara questions. Total in megaBank.ts: {len(merged)}")


if __name__ == "__main__":
    main()
