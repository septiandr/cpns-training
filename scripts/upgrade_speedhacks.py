import json
import re

MEGA_BANK_PATH = "/Users/risanggalih/Desktop/cpns/src/data/megaBank.ts"

GENERIC_PATTERNS = [
    r"^Fokus pada pola inti ",
    r"^Fokus pada kata kunci ",
    r"^Gunakan eliminasi cepat dan pola inti ",
    r"^Cari tindakan paling aktif, solutif, kolaboratif",
    r"^Cari tindakan paling aktif, kolaboratif",
]


def is_generic(sh: str) -> bool:
    s = (sh or "").strip()
    if len(s) < 20:
        return True
    return any(re.search(pat, s, re.IGNORECASE) for pat in GENERIC_PATTERNS)


def build_actionable_speedhack(q: dict) -> str:
    cat = q.get("category", "")
    sub = q.get("subCategory", "")
    text = q.get("question", "")
    low = text.lower()
    ans_key = q.get("correctOption", "")
    ans_text = q.get("options", {}).get(ans_key, "")

    if cat == "TIU":
        if sub == "Silogisme":
            if "atau" in low and ("bukan" in low or "tidak" in low):
                return "Aturan Disjungtif Kilat: 'P atau Q' + 'Bukan P' ⇒ langsung pilih 'Q' tanpa perlu menerjemahkan ulang seluruh kalimat."
            if ("jika" in low or "bila" in low) and ("tidak" in low or "bukan" in low):
                return "Modus Tollens Kilat: cari 'Jika P → Q' lalu cek premis 'Tidak Q' ⇒ coret semua opsi positif, langsung kunci 'Tidak P'."
            if "sebagian" in low or "beberapa" in low or "ada " in low:
                return "Filter Kuantor: begitu ada kata 'sebagian/beberapa' di premis, langsung coret semua opsi berawalan 'Semua/Setiap', lalu cocokkan subjek-predikatnya."
            return "Coret Kata Tengah: temukan istilah yang berulang di Premis 1 & 2, coret istilah itu, lalu baca langsung hubungan awal → akhir."

        if sub == "Penalaran Induktif":
            return "Eliminasi Kata Mutlak: langsung coret opsi yang memakai kata 'selalu', 'pasti', 'satu-satunya', atau 'hanya'. Pilih opsi bernada moderat ('berpotensi/cenderung') yang sesuai data."

        if sub == "Penalaran Analitis":
            if any(k in low for k in ["duduk", "kursi", "meja", "urutan", "peringkat", "lantai", "baris", "sebelah", "kiri", "kanan"]):
                return "Kunci Syarat Mutlak: tulis slot 1–N, masukkan posisi yang pasti lebih dulu (misal 'tepat di sebelah'), lalu langsung eliminasi opsi yang melanggar 1 syarat saja."
            return "Uji Langsung dari Opsi: catat syarat larangan (X ≠ Y / harus berdekatan), lalu cek opsi A–E satu per satu dan coret yang melanggar syarat pertama."

        if sub == "Berhitung Cepat":
            if "%" in text or "persen" in low:
                return "Konversi Persen Sakti: ubah persen ke pecahan (25%=1/4, 12,5%=1/8, 20%=1/5) atau tukar posisi (a%×b = b%×a), lalu cek digit satuan."
            if "√" in text or "akar" in low:
                return "Cek Kuadrat Terdekat & Digit Satuan: taksir akar dari kuadrat bulat terdekat dan cocokkan angka belakangnya tanpa menghitung desimal penuh."
            return "Sederhanakan Dulu (Coret/Faktorkan): jangan kalikan angka besar mentah-mentah; bagi faktor yang sama di kedua sisi atau cek angka satuan hasil kali."

        if sub == "Deret Angka":
            return "Cek 2 Selisih Awal: jika selisih tetap/berpola tambah → aritmetika; jika naik-turun → pisah larik ganjil & genap (lompat 1); jika lonjak tajam → cek kali (×) atau pangkat."

        if sub == "Perbandingan Kuantitatif":
            return "Uji 3 Angka Cepat (0, 1, -1): substitusi nilai batas ke P dan Q; jika hasil perbandingan berubah saat nilai negatif/pecahan dimasukkan, pilih 'Tidak dapat ditentukan'."

        if sub == "Soal Cerita":
            if any(k in low for k in ["pekerja", "proyek", "hari", "selesai", "terhenti", "libur"]):
                return "Rumus Proyek: Tambahan Pekerja = (Hari Terhenti × Pekerja Awal) ÷ Sisa Hari; atau pakai Total Beban = Orang × Hari."
            if any(k in low for k in ["kecepatan", "jarak", "km/jam", "berpapasan", "menyusul", "berangkat"]):
                return "Rumus Kecepatan: Papasan = Jarak ÷ (v₁ + v₂); Menyusul = Selisih Jarak ÷ (v₂ − v₁); Bolak-balik rata-rata = 2v₁v₂ ÷ (v₁ + v₂)."
            if any(k in low for k in ["keran", "pompa", "pipa", "tangki", "kolam"]):
                return "Metode KPK Tangki: ubah waktu menjadi laju liter/jam pakai KPK semua waktu, lalu jumlahkan/kurangkan lajunya."
            if any(k in low for k in ["untung", "rugi", "diskon", "harga", "persen", "bunga"]):
                return "Basis 100%: anggap Harga Beli = 100%; Untung 20% berarti Jual = 120%, Diskon 25% berarti Bayar = 75%."
            return "Ubah Kalimat ke Rasio/Persamaan Singkat: tulis variabel yang ditanya dulu, lalu masukkan angka soal pakai perbandingan senilai/berbalik nilai."

    if cat == "TWK":
        if sub == "Bahasa Indonesia":
            if any(k in low for k in ["ide pokok", "gagasan utama", "inti paragraf", "simpulan"]):
                return "Teknik Kalimat Pertama-Terakhir: baca kalimat ke-1 dan terakhir paragraf saja; langsung coret opsi yang hanya menyebut contoh atau rincian angka."
            if any(k in low for k in ["merujuk", "kata ganti", "rujukan"]):
                return "Baca 1 Kalimat Sebelumnya: kata rujukan hampir selalu mengacu pada subjek atau frasa benda di kalimat tepat sebelumnya."
            return "Scan 3 Racun Kalimat: (1) preposisi 'Bagi/Untuk' sebelum subjek, (2) pleonasme ('agar supaya', 'meskipun... tetapi', 'para ...-...'), (3) kata tidak baku KBBI."

        if sub == "Integritas":
            return "Filter SOP & Transparansi: coret semua opsi yang berkompromi demi keluarga/simpati atau melempar tugas ke bawahan; pilih opsi yang tegas menjaga aturan & deklarasi konflik kepentingan."

        if sub == "Nasionalisme":
            return "Filter Persatuan Inklusif: coret opsi etnosentris (membela 1 suku/daerah), berorientasi laba semata, atau meniru budaya luar; pilih opsi yang menyatukan keberagaman."

        if sub == "Bela Negara":
            return "Kata Kunci Ancaman & Pengorbanan: identifikasi ancaman nyata (siber, wilayah, hoaks, bencana), lalu pilih aksi rela berkorban tenaga/waktu demi kedaulatan dan keselamatan warga."

        if sub == "Empat Konsensus Kebangsaan":
            if "pasal" in low or "uud" in low:
                return "Klaster Pasal UUD 1945: kelompokkan isu soal (HAM=28A-J, Presiden=4-16, Ekonomi=33, Pendidikan=31, Pertahanan=30) lalu coret nomor pasal di luar klaster itu."
            if "sila" in low or "pancasila" in low:
                return "Kata Kunci 5 Sila: 1=Iman/Toleransi, 2=HAM/Kemanusiaan, 3=Persatuan/Rela Berkorban, 4=Musyawarah/Demokrasi, 5=Pemerataan/Keadilan Sosial."
            return "Hierarki Konstitusi: aturan adat, kesepakatan mayoritas, atau otonomi daerah tidak boleh menghapus hak dasar warga negara dalam UUD 1945 & Bhinneka Tunggal Ika."

    if cat == "TKP":
        if sub == "Pelayanan Publik":
            return "Aturan Skor 5 Pelayanan: coret opsi yang menyuruh warga pulang/menunggu lama atau melanggar SOP; pilih opsi yang langsung memberi solusi sah di tempat + ramah."
        if sub == "Jejaring Kerja":
            return "Aturan Skor 5 Jejaring: coret opsi 'putus kerja sama', 'kerjakan sendiri', atau 'teguran keras'; pilih dialog dua arah + cari akar kendala + pembagian peran kolaboratif."
        if sub == "Sosial Budaya":
            return "Aturan Skor 5 Sosbud: coret opsi yang memisahkan kelompok atau memaksakan 1 budaya; pilih opsi yang memfasilitasi dialog inklusif dan menyepakati aturan kerja bersama."
        if sub == "Adaptasi Perkembangan TIK":
            return "Aturan Skor 5 TIK: coret opsi 'tetap manual', 'ambil alih tugas rekan', atau 'biarkan saja'; pilih opsi pakai sistem digital + bimbing rekan dengan sabar + jaga keamanan data."
        if sub == "Profesionalisme":
            return "Aturan Skor 5 Profesional: coret opsi 'tutupi data', 'salahkan pihak lain', atau 'panik'; pilih akui fakta secara jujur + analisis penyebab + rencana perbaikan konkret."
        if sub == "Anti Radikalisme":
            return "Aturan Skor 5 Anti-Radikalisme: coret opsi 'diam membiarkan', 'ikut setuju', atau 'balas emosional'; pilih menengahi tegas namun bijak + tolak pemaksaan kehendak."

    return q.get("speedHack", "")


def main():
    with open(MEGA_BANK_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    m = re.search(r'const rawBankJson: string = ("[\s\S]*?");', content)
    if not m:
        raise RuntimeError("Could not find rawBankJson in megaBank.ts")

    data = json.loads(json.loads(m.group(1)))
    upgraded = 0
    for q in data:
        if is_generic(q.get("speedHack", "")):
            new_sh = build_actionable_speedhack(q)
            if new_sh and new_sh != q.get("speedHack", ""):
                q["speedHack"] = new_sh
                upgraded += 1

    new_json_str = json.dumps(json.dumps(data, ensure_ascii=False))
    header = (
        f"// Mega Question Bank - {len(data):,} Unique High-Yield CPNS 2026 Questions\n"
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

    print(f"Upgraded {upgraded} generic speedHack tips out of {len(data)} questions.")


if __name__ == "__main__":
    main()
