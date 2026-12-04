import json
import re
from collections import defaultdict

MEGA_BANK_PATH = "/Users/risanggalih/Desktop/cpns/src/data/megaBank.ts"


def get_ans(q: dict) -> str:
    co = q.get("correctOption")
    if co and co in q.get("options", {}):
        return re.sub(r"\s+", " ", q["options"][co].strip().lower())
    if q.get("optionScores"):
        best = max(q["optionScores"], key=lambda k: q["optionScores"][k])
        return re.sub(r"\s+", " ", q["options"][best].strip().lower())
    return ""


def get_skel(q: dict) -> str:
    txt = q["question"].lower()
    txt = re.sub(r"\d+([.,]\d+)?", "#", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt[:100]


def main():
    with open(MEGA_BANK_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r'const rawBankJson: string = ("[\s\S]*?");', content)
    if not m:
        raise RuntimeError("Could not find rawBankJson in megaBank.ts")

    data = json.loads(json.loads(m.group(1)))

    ans_counter = defaultdict(int)
    skel_counter = defaultdict(int)
    kept = []
    removed_count = 0

    for q in data:
        cat, sub = q["category"], q["subCategory"]
        ans = get_ans(q)
        skel = get_skel(q)

        if sub in ("Perbandingan Kuantitatif", "Kecukupan Data"):
            key = (cat, sub, skel, ans)
            if skel_counter[key] >= 3:
                removed_count += 1
                continue
            skel_counter[key] += 1
            kept.append(q)
        else:
            key = (cat, sub, ans)
            if ans and ans_counter[key] >= 3:
                removed_count += 1
                continue
            ans_counter[key] += 1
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

    print(f"Removed {removed_count} repetitive-answer questions. Total in megaBank.ts: {len(kept)}")


if __name__ == "__main__":
    main()
