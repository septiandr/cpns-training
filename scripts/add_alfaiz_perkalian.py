import json
import re

MEGA_BANK_PATH = "/Users/risanggalih/Desktop/cpns/src/data/megaBank.ts"

ALFAIZ_QUESTIONS = [
    {
        "id": "faiz2026-tiu-1",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Easy",
        "question": "Operasi perkalian yang hasilnya sama dengan 4 × 6 adalah...",
        "options": {
            "A": "3 × 6",
            "B": "2 × 10",
            "C": "3 × 8",
            "D": "4 × 7",
            "E": "5 × 4"
        },
        "correctOption": "C",
        "explanation": "4 × 6 = 24. Di antara pilihan yang tersedia, 3 × 8 = 24.\n\nKunci Jawaban: C (3 × 8).",
        "trapAnalysis": "Menghitung terburu-buru pada opsi A (18) atau B (20).",
        "speedHack": "Sederhanakan: 4 × 6 -> (4÷2) × (6×2) = 2 × 12, atau (4×2) × (6÷2) = 8 × 3.",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-2",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Easy",
        "question": "Diketahui persamaan 8 × 5 = 4 × □. Berapakah angka yang tepat untuk mengisi kotak (□) tersebut?",
        "options": {
            "A": "8",
            "B": "10",
            "C": "12",
            "D": "15",
            "E": "20"
        },
        "correctOption": "B",
        "explanation": "Sederhanakan kedua ruas dengan membagi 4: (8 ÷ 4) × 5 = (4 ÷ 4) × □ -> 2 × 5 = □ -> □ = 10.\n\nKunci Jawaban: B (10).",
        "trapAnalysis": "Mengalikan 8 × 5 = 40 lalu salah membagi 4.",
        "speedHack": "Coret 8 dengan 4 (sisa 2), lalu 2 × 5 = 10.",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-3",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Easy",
        "question": "Operasi perkalian yang hasilnya sama dengan 0,5 × 18 adalah...",
        "options": {
            "A": "1/4 × 36",
            "B": "1/3 × 24",
            "C": "25% × 32",
            "D": "0,2 × 50",
            "E": "1/5 × 40"
        },
        "correctOption": "A",
        "explanation": "0,5 × 18 = 1/2 × 18 = 9. Pada opsi A, 1/4 × 36 = 9.\n\nKunci Jawaban: A (1/4 × 36).",
        "trapAnalysis": "Opsi B, C, dan E bernilai 8, sedangkan opsi D bernilai 10.",
        "speedHack": "Ubah 0,5 jadi 1/2: 18 ÷ 2 = 9. Cari opsi yang hasilnya 9 (36 ÷ 4 = 9).",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-4",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Easy",
        "question": "Operasi perkalian yang hasilnya sama dengan 1/4 × 32 adalah...",
        "options": {
            "A": "0,5 × 12",
            "B": "25% × 48",
            "C": "0,4 × 40",
            "D": "20% × 50",
            "E": "0,2 × 40"
        },
        "correctOption": "E",
        "explanation": "1/4 × 32 = 8. Pada opsi E, 0,2 × 40 = 1/5 × 40 = 8.\n\nKunci Jawaban: E (0,2 × 40).",
        "trapAnalysis": "Opsi A = 6, B = 12, C = 16, D = 10.",
        "speedHack": "32 ÷ 4 = 8. Lalu cek opsi E: 0,2 × 40 = 2 × 4 = 8.",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-5",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Easy",
        "question": "Operasi perkalian yang hasilnya sama dengan 25% × 48 adalah...",
        "options": {
            "A": "0,5 × 20",
            "B": "1/3 × 42",
            "C": "1/5 × 60",
            "D": "40% × 25",
            "E": "0,2 × 45"
        },
        "correctOption": "C",
        "explanation": "25% × 48 = 1/4 × 48 = 12. Pada opsi C, 1/5 × 60 = 12.\n\nKunci Jawaban: C (1/5 × 60).",
        "trapAnalysis": "Opsi A = 10, B = 14, D = 10, E = 9.",
        "speedHack": "25% = 1/4 -> 48 ÷ 4 = 12. Cari yang hasilnya 12 (60 ÷ 5 = 12).",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-6",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Easy",
        "question": "Operasi perkalian yang hasilnya sama dengan 12% × 50 adalah...",
        "options": {
            "A": "25% × 20",
            "B": "50% × 12",
            "C": "40% × 20",
            "D": "15% × 30",
            "E": "10% × 80"
        },
        "correctOption": "B",
        "explanation": "Gunakan sifat komutatif persentase: a% × b = b% × a. Jadi 12% × 50 = 50% × 12 = 1/2 × 12 = 6.\n\nKunci Jawaban: B (50% × 12).",
        "trapAnalysis": "Menghitung 12/100 × 50 secara manual.",
        "speedHack": "Trik tukar persen: geser tanda % ke angka di sebelahnya -> 12% × 50 = 50% × 12.",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-7",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Easy",
        "question": "Operasi perkalian yang hasilnya sama dengan 0,4 × 15 adalah...",
        "options": {
            "A": "0,4 × 25",
            "B": "1,5 × 5",
            "C": "0,3 × 15",
            "D": "4 × 1,5",
            "E": "0,5 × 16"
        },
        "correctOption": "D",
        "explanation": "Dengan trik geser koma (mengalikan 10 pada satu faktor dan membagi 10 pada faktor lainnya): 0,4 × 15 = (0,4 × 10) × (15 ÷ 10) = 4 × 1,5 = 6.\n\nKunci Jawaban: D (4 × 1,5).",
        "trapAnalysis": "Menggeser koma tanpa menyeimbangkan faktor pasangannya.",
        "speedHack": "Geser koma ke kanan pada 0,4 (-> 4), geser koma ke kiri pada 15 (-> 1,5).",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-8",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Medium",
        "question": "Operasi perkalian yang hasilnya sama dengan 16 × 25 adalah...",
        "options": {
            "A": "8 × 50",
            "B": "8 × 25",
            "C": "16 × 50",
            "D": "4 × 50",
            "E": "25 × 40"
        },
        "correctOption": "A",
        "explanation": "Pecah 16 = 8 × 2, lalu pindahkan faktor 2 ke 25: 16 × 25 = 8 × (2 × 25) = 8 × 50 = 400.\n\nKunci Jawaban: A (8 × 50).",
        "trapAnalysis": "Opsi B (8 × 25) dan E (25 × 40) langsung gugur karena salah satu faktornya sama (25) sedangkan faktor lainnya berbeda dengan 16.",
        "speedHack": "Eliminasi opsi dengan faktor 25 selain 16, lalu geser faktor 2 dari 16 ke 25 -> 8 × 50.",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-9",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Medium",
        "question": "Operasi perkalian yang hasilnya sama dengan 24 × 35 adalah...",
        "options": {
            "A": "24 × 30",
            "B": "24 × 70",
            "C": "25 × 32",
            "D": "20 × 40",
            "E": "28 × 30"
        },
        "correctOption": "E",
        "explanation": "Eliminasi A dan B karena mengandung faktor 24 dengan pasangan bukan 35. Cek E dengan penyederhanaan: 24 × 35 vs 28 × 30 -> bagi 4 (6 × 35 vs 7 × 30) -> bagi 5 (6 × 7 vs 7 × 6) -> 42 = 42 (setara, bernilai 840).\n\nKunci Jawaban: E (28 × 30).",
        "trapAnalysis": "Menghitung manual 24 × 35 = 840 lalu menguji satu per satu opsi secara penuh.",
        "speedHack": "Buang opsi dengan faktor 24, lalu sederhanakan (÷4 dan ÷5): 24×35 -> 6×7 = 42; 28×30 -> 7×6 = 42.",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-10",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "Medium",
        "question": "Operasi perkalian yang hasilnya sama dengan 48 × 125 adalah...",
        "options": {
            "A": "24 × 125",
            "B": "12 × 250",
            "C": "24 × 250",
            "D": "36 × 250",
            "E": "16 × 250"
        },
        "correctOption": "C",
        "explanation": "Pecah 48 = 24 × 2, lalu kalikan 2 ke 125: 48 × 125 = 24 × (2 × 125) = 24 × 250 = 6.000.\n\nKunci Jawaban: C (24 × 250).",
        "trapAnalysis": "Mengira 48 × 125 setara dengan 12 × 250 (membagi 4 alih-alih membagi 2).",
        "speedHack": "125 × 2 = 250, maka 48 harus dibagi 2 = 24 -> 24 × 250.",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
    },
    {
        "id": "faiz2026-tiu-11",
        "category": "TIU",
        "subCategory": "Berhitung Cepat",
        "difficulty": "HOTS / Hard",
        "question": "Sebuah toko kue menyimpan beberapa pilihan pengemasan. Setiap pilihan ditentukan oleh jumlah kotak dan jumlah kue dalam setiap kotak. Jika paket standar terdiri atas 28 kotak dengan 45 kue di setiap kotak, pilihan pengemasan lain yang menghasilkan jumlah kue yang sama adalah...",
        "options": {
            "A": "16 kotak × 45 kue",
            "B": "24 kotak × 25 kue",
            "C": "35 kotak × 28 kue",
            "D": "42 kotak × 30 kue",
            "E": "25 kotak × 48 kue"
        },
        "correctOption": "D",
        "explanation": "Bandingkan 28 × 45 dengan 42 × 30 menggunakan penyederhanaan:\n- Bagi 7 pada faktor pertama: 28 ÷ 7 = 4 dan 42 ÷ 7 = 6.\n- Bagi 5 pada faktor kedua: 45 ÷ 5 = 9 dan 30 ÷ 5 = 6.\nDiperoleh 4 × 9 = 36 dan 6 × 6 = 36 (sama-sama bernilai 1.260 kue).\n\nKunci Jawaban: D (42 kotak × 30 kue).",
        "trapAnalysis": "Opsi A dan C langsung gugur karena salah satu faktornya sama (45 atau 28) dengan pasangan berbeda; opsi E bernilai 1.200 (bukan 1.260).",
        "speedHack": "Sederhanakan 28×45 vs 42×30 (÷7 dan ÷5) -> 4×9 = 36 dan 6×6 = 36. Sama!",
        "sourceNote": "Privat Al Faiz - Kesetaraan Perkalian (e9j253X5tRc)"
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

    to_add = [q for q in ALFAIZ_QUESTIONS if q["id"] not in existing_ids]
    if not to_add:
        print("All 11 questions already present. Nothing to add.")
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
