import React, { useState, useMemo } from 'react';
import { 
  Question, 
  Category, 
  OptionKey 
} from '../types/quiz';
import { 
  Compass, 
  Target, 
  BookOpen, 
  CheckCircle2, 
  AlertCircle, 
  Clock, 
  Zap, 
  ArrowLeft, 
  ChevronRight, 
  Search, 
  Sparkles, 
  ShieldCheck, 
  Flame,
  CheckCheck,
  RotateCcw,
  FileText,
  Bookmark,
  BookmarkCheck,
  GraduationCap,
  Layers,
  FolderOpen
} from 'lucide-react';
import { toggleBookmark, getBookmarkedIds, recordDrillAnswer } from '../utils/storage';
import { renderFormattedText, renderFormattedExplanation, renderFormattedQuestion } from '../utils/formatText';

export interface KisiKisiTopic {
  id: string;
  category: Category;
  title: string;
  officialScope: string;
  sourceDoc: string;
  competencyDesc: string;
  theoryPoints: string[];
  speedHack: string;
  matchingSubCategories: string[];
}

export const COMPREHENSIVE_KISI_KISI: KisiKisiTopic[] = [
  // ==========================================
  // TWK — KEPMENPAN-RB NO. 674 TAHUN 2026 (5 MATERI RESMI)
  // ==========================================
  {
    id: 'twk-nasionalisme',
    category: 'TWK',
    title: 'Nasionalisme: Identitas Nasional, Keberagaman & Persatuan',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Aktualisasi Cinta Tanah Air & Persatuan Bangsa',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TWK/TWK Nasionalisme.pdf',
    competencyDesc: 'Mengukur kemampuan memahami, menghayati, dan mengaktualisasikan nilai nasionalisme melalui sikap cinta tanah air, kesadaran berbangsa dan bernegara, penghargaan keberagaman, serta mempertahankan identitas nasional.',
    theoryPoints: [
      'Cinta Tanah Air: Memprioritaskan produk dalam negeri (TKDN), melestarikan budaya lokal, dan menjaga nama baik bangsa.',
      'Kesadaran Berbangsa & Bernegara: Menempatkan kepentingan persatuan nasional di atas kepentingan daerah, suku, atau golongan.',
      'Identitas Nasional: Bahasa Indonesia, Bendera Merah Putih, Lagu Indonesia Raya, dan Garuda Pancasila sebagai simbol pemersatu.'
    ],
    speedHack: 'Nasionalisme 2026 bukan hafalan tahun perang, melainkan studi kasus cinta tanah air + penghargaan keberagaman tanpa etnosentrisme/chauvinisme.',
    matchingSubCategories: ['Nasionalisme']
  },
  {
    id: 'twk-integritas',
    category: 'TWK',
    title: 'Integritas: Kejujuran, Tanggung Jawab, Konsistensi & Moral',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Keselarasan Pikiran, Perkataan, Sikap & Tindakan',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TWK/Materi TWK Integritas.pdf',
    competencyDesc: 'Mengukur kemampuan menerapkan nilai integritas berupa kejujuran, tanggung jawab, konsistensi, keteguhan moral, penolakan gratifikasi, serta komitmen terhadap kepentingan bangsa dan negara.',
    theoryPoints: [
      'Kejujuran & Akuntabilitas: Mengembalikan sisa dana dinas dan tidak memanipulasi laporan maupun data audit.',
      'Konsistensi & Keteguhan Moral: Patuh jam kerja dan SOP baik diawasi maupun tidak, serta menolak gratifikasi/suap melalui UPG.',
      'Tanggung Jawab: Berani mengakui kekeliruan sendiri dan menyelesaikannya tuntas tanpa menyalahkan pihak lain.'
    ],
    speedHack: 'Di soal Integritas: Tolak semua bentuk kompromi kekeluargaan/parsel, akui kesalahan sendiri, dan selalu pilih kepatuhan pada SOP.',
    matchingSubCategories: ['Integritas']
  },
  {
    id: 'twk-bela-negara',
    category: 'TWK',
    title: 'Bela Negara: 5 Unsur Dasar & Kedaulatan Sesuai UU',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Pasal 27 ayat (3) & Pasal 30 UUD 1945',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TWK/TWK Bela Negara.pdf',
    competencyDesc: 'Mengukur aktualisasi nilai bela negara: kecintaan tanah air, kesadaran berbangsa & bernegara, kesetiaan Pancasila, kerelaan berkorban, dan kemampuan awal bela negara menjaga kedaulatan serta keselamatan bangsa.',
    theoryPoints: [
      'Cinta Tanah Air & Sadar Berbangsa: Menggunakan produk lokal, taat hukum/pajak, dan menjaga kelestarian lingkungan.',
      'Setia Pancasila & Rela Berkorban: Menolak ideologi anti-Pancasila dan siap bertugas di wilayah bencana/3T demi rakyat.',
      'Kemampuan Awal Bela Negara: Kebugaran fisik, ketahanan mental, serta keahlian profesional (termasuk pertahanan siber/digital).'
    ],
    speedHack: 'Produk lokal = Cinta Tanah Air; Taat pajak/hukum = Sadar Berbangsa; Tugas bencana = Rela Berkorban; Keahlian profesi & fisik = Kemampuan Awal.',
    matchingSubCategories: ['Bela Negara']
  },
  {
    id: 'twk-konsensus-pancasila',
    category: 'TWK',
    title: 'Empat Konsensus Kebangsaan: Implementasi Pancasila Sila 1–5',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Pancasila sebagai Dasar & Ideologi Negara',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TWK/SOAL PENGAMALAN PANCASILA.pdf',
    competencyDesc: 'Menganalisis dan menerapkan nilai-nilai Pancasila dalam kehidupan bermasyarakat, berbangsa, dan bernegara serta pelayanan birokrasi modern.',
    theoryPoints: [
      'Sila 1 & 2: Kebebasan beribadah tanpa perundungan (Sila 1) dan kesetaraan derajat/akses disabilitas & HAM (Sila 2).',
      'Sila 3 & 4: Persatuan konektivitas antarpulau NKRI (Sila 3) dan musyawarah mufakat tanpa paksaan kehendak (Sila 4).',
      'Sila 5: Pemerataan keadilan sosial, subsidi tepat sasaran, menjaga fasilitas umum, dan gaya hidup sederhana.'
    ],
    speedHack: 'Ibadah = Sila 1; HAM/Disabilitas = Sila 2; Persatuan wilayah = Sila 3; Musyawarah = Sila 4; Pemerataan ekonomi/anti-mewah = Sila 5.',
    matchingSubCategories: ['Empat Konsensus Kebangsaan']
  },
  {
    id: 'twk-konsensus-uud-nkri',
    category: 'TWK',
    title: 'Empat Konsensus Kebangsaan: UUD 1945, NKRI & Bhinneka Tunggal Ika',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Hukum Dasar Tertulis, Bentuk Negara & Semboyan',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TWK/Tabel Praktis UUD 1945.pdf',
    competencyDesc: 'Menguasai wewenang lembaga negara (MK, MA, DPR, BPK, KY), hak prerogatif Presiden (Pasal 14), batas perubahan UUD (Pasal 37 ayat 5), Wawasan Nusantara (NKRI), dan inklusivitas Bhinneka Tunggal Ika.',
    theoryPoints: [
      'Uji Materiil: MK menguji UU terhadap UUD 1945 (Pasal 24C); MA menguji peraturan di bawah UU terhadap UU (Pasal 24A).',
      'Pasal 14 & Pasal 20A: Grasi/Rehabilitasi (pertimbangan MA); Amnesti/Abolisi (pertimbangan DPR). Hak DPR: Interpelasi, Angket, Menyatakan Pendapat.',
      'Pasal 37 ayat (5) & NKRI: Bentuk NKRI tidak dapat diubah; Wawasan Nusantara menyatukan darat, laut, udara; Bhinneka Tunggal Ika menuntut kebijakan inklusif.'
    ],
    speedHack: 'Uji UU = MK; Uji PP/Permen = MA; Grasi-Rehab = MA; Amnesti-Abolisi = DPR; Bentuk NKRI = Tidak dapat diubah.',
    matchingSubCategories: ['Empat Konsensus Kebangsaan']
  },
  {
    id: 'twk-bahasa-indonesia',
    category: 'TWK',
    title: 'Bahasa Indonesia: Kebahasaan, EYD V & Evaluasi Informasi',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Bahasa Nasional & Bahasa Negara',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TWK/BAHASA INDONESIA.pdf',
    competencyDesc: 'Menilai pengetahuan kebahasaan (kalimat efektif, huruf kapital, gelar, kata baku, konjungsi antarkalimat) serta kemampuan memahami, menggunakan, mengevaluasi, dan merefleksi informasi paragraf.',
    theoryPoints: [
      'Kalimat Efektif: Wajib punya Subjek & Predikat jelas (hindari preposisi Bagi/Kepada di awal subjek) dan bebas pleonasme (Meskipun... tetapi, Para ...-...).',
      'EYD V & Konjungsi: Konjungsi antarkalimat (Oleh karena itu, Namun) diawali huruf kapital setelah titik dan diikuti tanda koma (,).',
      'Kata Baku & Gagasan Utama: Gunakan bentuk baku (standardisasi, efektivitas, konkret, kualitas, hierarki, analisis) dan rangkum ide pokok secara proporsional.'
    ],
    speedHack: 'Coret opsi dengan: 1) Bagi/Untuk di awal subjek, 2) Meskipun... tetapi, 3) Para peserta-peserta, 4) standarisasi/analisa/hirarki.',
    matchingSubCategories: ['Bahasa Indonesia']
  },

  // ==========================================
  // TIU — KEPMENPAN-RB NO. 674 TAHUN 2026 (VERBAL, NUMERIK, FIGURAL)
  // ==========================================
  {
    id: 'tiu-verbal-silogisme',
    category: 'TIU',
    title: 'Verbal: Silogisme Deduktif & Penarikan Kesimpulan Sah',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Verbal: Silogisme',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/PENALARAN LOGIS.pdf',
    competencyDesc: 'Mengukur kemampuan bernalar secara deduktif dengan menghubungkan premis-premis yang diberikan untuk menarik satu kesimpulan logis yang pasti benar tanpa menambahkan asumsi di luar informasi.',
    theoryPoints: [
      'Kuantor Universal: Jika Semua A adalah B dan X adalah A, maka X pasti B.',
      'Modus Tollens: Jika p -> q dan terjadi ~q, maka kesimpulan pasti adalah ~p.',
      'Silogisme Hipotesis & Kontraposisi: (p -> q, q -> r) => p -> r; serta p -> q ekivalen mutlak dengan ~q -> ~p.'
    ],
    speedHack: 'Jangan pernah menambah asumsi di luar premis! Kontraposisi (p -> q ≡ ~q -> ~p): balik posisi lalu negasikan keduanya.',
    matchingSubCategories: ['Silogisme']
  },
  {
    id: 'tiu-verbal-induktif',
    category: 'TIU',
    title: 'Verbal: Penalaran Induktif (Pola, Tren & Generalisasi)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Verbal: Penalaran Induktif',
    sourceDoc: 'KepmenPAN-RB 674/2026 — Materi Baru SKD TA 2026',
    competencyDesc: 'Mengukur kemampuan mengidentifikasi pola hubungan, tren, atau prinsip umum dari serangkaian informasi terpisah untuk merumuskan generalisasi, penjelasan, atau perkiraan yang paling berpeluang benar.',
    theoryPoints: [
      'Generalisasi Proporsional: Temukan benang merah dari beberapa fakta/kasus nyata tanpa melompat ke klaim mutlak (selalu, pasti seluruhnya).',
      'Analisis Tren Data: Amati arah perubahan antar-periode (naik vs turun) dan identifikasi variabel pembeda antara kasus berhasil dan gagal.',
      'Prinsip Umum: Perhatikan kasus pengecualian untuk merumuskan kesimpulan yang mencakup seluruh fakta secara akurat.'
    ],
    speedHack: 'Waspada kata ekstrem (selalu, satu-satunya, menjamin selamanya)! Pilih kesimpulan yang merangkum pola data secara proporsional.',
    matchingSubCategories: ['Penalaran Induktif']
  },
  {
    id: 'tiu-verbal-analitis',
    category: 'TIU',
    title: 'Verbal: Penalaran Analitis (Baris, Meja Bundar & Jadwal)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Verbal: Analitis',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/TIU SUB ANALITIS.pdf',
    competencyDesc: 'Mengukur kemampuan mengurai informasi kompleks, memetakan struktur hubungan antar variabel, serta menyusun atau mengevaluasi kombinasi keputusan valid berdasarkan syarat dan batasan.',
    theoryPoints: [
      'Posisi Sebaris & Peringkat: Gunakan slot angka 1..6 atau garis vertikal (> / <) dan kunci terlebih dahulu syarat yang posisinya mutlak.',
      'Meja Bundar Simetris: Gambar lingkaran berarah jam (12, 2, 4, 6, 8, 10) untuk menentukan posisi berhadapan langsung dan kanan/kiri.',
      'Penjadwalan Berbatasan: Ikat blok pasangan yang harus bersebelahan sebelum mengisi slot bebas.'
    ],
    speedHack: 'Kunci syarat paling pasti terlebih dahulu (ujung kanan/kiri atau hari pasti), ikat blok bersebelahan, lalu cek jawaban.',
    matchingSubCategories: ['Penalaran Analitis']
  },
  {
    id: 'tiu-numerik-berhitung',
    category: 'TIU',
    title: 'Numerik: Berhitung Cepat (Akar, Kuadrat & Pecahan Sakti)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Numerik: Berhitung',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/RUMUS SERBA CEPAT.pdf',
    competencyDesc: 'Mengukur kecepatan dan ketepatan operasi hitung sederhana maupun penyederhanaan bentuk akar berulang, aljabar selisih kuadrat, dan konversi pecahan desimal.',
    theoryPoints: [
      'Akar Tak Hingga: Kali √(a√(a...)) = a; Tambah √(a+√(a+...)) = faktor terbesar n(n+1); Kurang = faktor terkecil n(n+1).',
      'Selisih Kuadrat: a² - b² = (a + b)(a - b) — selesaikan perkalian besar dalam 5 detik tanpa mengkuadratkan manual.',
      'Pecahan Sakti: 0,125=1/8; 0,375=3/8; 0,625=5/8; 0,875=7/8; 0,1667=1/6; 0,8333=5/6.'
    ],
    speedHack: 'Jangan hitung manual! Ubah desimal ke pecahan sakti, faktorkan akar tak hingga, dan gunakan (a+b)(a-b) untuk kuadrat.',
    matchingSubCategories: ['Berhitung Cepat']
  },
  {
    id: 'tiu-numerik-deret',
    category: 'TIU',
    title: 'Numerik: Deret Angka (Selisih Ganda, Fibonacci & Dua Larik)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Numerik: Deret Angka',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/BARIS DERET TIU.pdf',
    competencyDesc: 'Mengukur kemampuan melihat pola hubungan antar-bilangan pada deret selisih bertingkat/ganda, multiplikasi, Fibonacci, kuadrat bergeser, dan pola dua larik berseling.',
    theoryPoints: [
      'Cek Selisih & Rasio: Jika lonjakan membesar cepat, uji pola kali 2 (±c) atau rasio selisih berlipat ganda.',
      'Fibonacci & Kuadrat: Uji apakah suku ke-3 = suku 1 + suku 2, atau apakah selisihnya mendekati bilangan kuadrat (1, 4, 9, 16, 25).',
      'Dua Larik Berseling: Jika angka naik-turun bergantian, pisahkan suku ganjil (1,3,5,7) dan suku genap (2,4,6).'
    ],
    speedHack: 'Naik-turun = Dua Larik; Melonjak tajam = Kali 2 (±c); Cek jumlah 2 angka sebelumnya = Fibonacci.',
    matchingSubCategories: ['Deret Angka']
  },
  {
    id: 'tiu-numerik-perbandingan',
    category: 'TIU',
    title: 'Numerik: Perbandingan Kuantitatif (Hubungan P & Q)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Numerik: Perbandingan Kuantitatif',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/PERBANDINGAN TIU.pdf',
    competencyDesc: 'Mengukur kemampuan menarik kesimpulan hubungan (P > Q, P < Q, P = Q, atau informasi tidak cukup) berdasarkan dua atau tiga data kuantitatif.',
    theoryPoints: [
      'Penyederhanaan Aljabar: Gunakan identitas (a+b)(a-b) = a² - b² atau faktor persekutuan sebelum menghitung angka besar.',
      'Waspada Solusi Ganda: Jika diketahui x² = k, maka x bisa +√k atau -√k — jika dibandingkan dengan bilangan positif, hubungan bisa berubah (Informasi tidak cukup).',
      'Konversi Satuan & Pecahan: Samakan satuan (jam vs menit, persen vs desimal) sebelum menyimpulkan P vs Q.'
    ],
    speedHack: 'Selalu cek apakah variabel punya tanda negatif/nol yang bisa membalik tanda pertidaksamaan -> jika iya, jawab Informasi tidak cukup.',
    matchingSubCategories: ['Perbandingan Kuantitatif']
  },
  {
    id: 'tiu-numerik-cerita',
    category: 'TIU',
    title: 'Numerik: Soal Cerita (Proyek, Laju Kerja, Kecepatan & Untung)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Numerik: Soal Cerita',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/SOAL CERITA.pdf',
    competencyDesc: 'Mengukur kemampuan melakukan analisis kuantitatif dari informasi naratif: proyek terhenti, pipa gabungan, kecepatan berpapasan/menyusul/bolak-balik, dan aritmatika sosial.',
    theoryPoints: [
      'Proyek Terhenti: Pekerja tambahan = (Hari Libur × Pekerja Awal) / Sisa Hari Tersedia.',
      'Laju Kerja Gabungan: T = (t1 × t2) / (t1 + t2).',
      'Kecepatan: Papasan = Jarak / (V1 + V2); Menyusul = Selisih Jarak / (V2 - V1); Bolak-balik = 2V1V2 / (V1 + V2).'
    ],
    speedHack: 'Jangan hitung rata-rata kecepatan bolak-balik dengan (V1+V2)/2! Gunakan rumus harmonik 2ab/(a+b).',
    matchingSubCategories: ['Soal Cerita']
  },
  {
    id: 'tiu-numerik-kecukupan-data',
    category: 'TIU',
    title: 'Numerik: Kecukupan Data (Pernyataan 1 & Pernyataan 2)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Numerik: Kecukupan Data',
    sourceDoc: 'KepmenPAN-RB 674/2026 & Kisi-Kisi SKD CPNS 2026',
    competencyDesc: 'Mengukur kemampuan mengevaluasi apakah informasi pada Pernyataan (1) dan Pernyataan (2) cukup secara tunggal atau bersama-sama untuk menjawab pertanyaan kuantitatif.',
    theoryPoints: [
      'Uji Pernyataan (1) secara terpisah terlebih dahulu (abaikan Pernyataan 2). Jika menghasilkan jawaban tunggal pasti, kandidatnya A atau D.',
      'Uji Pernyataan (2) secara terpisah (abaikan Pernyataan 1). Jika (1) saja tidak cukup dan (2) saja cukup, jawab B; jika keduanya cukup sendiri-sendiri, jawab D.',
      'Jika masing-masing tidak cukup, gabungkan (1) + (2): cukup bersama-sama = C; tetap ambigu/multi-solusi = E.'
    ],
    speedHack: 'Jangan hitung nilai akhirnya sampai tuntas jika tidak perlu! Cukup pastikan apakah persamaan menghasilkan SATU nilai tunggal yang unik.',
    matchingSubCategories: ['Kecukupan Data']
  },
  {
    id: 'tiu-figural-serial',
    category: 'TIU',
    title: 'Figural: Serial Gambar (Pola Rotasi & Pergerakan Berurutan)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Figural: Serial',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/TIU SUB DERET GAMBAR.pdf',
    competencyDesc: 'Mengukur kemampuan melihat pola perubahan dan pergerakan elemen secara berurutan dalam bentuk gambar untuk memprediksi gambar berikutnya.',
    theoryPoints: [
      'Lacak Satu Elemen: Fokus pada satu penanda (arah panah atau titik warna), hitung besar sudut rotasinya antar-kotak (+45°, +90°, +135°).',
      'Arah Putaran: Pastikan apakah elemen berputar searah jarum jam (CW) atau berlawanan arah jarum jam (CCW).'
    ],
    speedHack: 'Hitung sudut rotasi dari kotak 1 ke 2, lalu tambahkan sudut yang sama dari kotak 3 untuk mengunci posisi kotak 4.',
    matchingSubCategories: ['Figural (Serial)']
  },
  {
    id: 'tiu-figural-analogi',
    category: 'TIU',
    title: 'Figural: Analogi Gambar (Perbandingan Pola A : B = C : ?)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Figural: Analogi',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/FIGURAL.pdf',
    competencyDesc: 'Mengukur kemampuan bernalar melalui perbandingan dua gambar yang memiliki aturan transformasi tertentu lalu menerapkan konsep hubungan yang sama pada situasi lain.',
    theoryPoints: [
      'Identifikasi Aturan Transformasi: Cek perubahan jumlah sisi (+1 atau -1), perubahan warna/arsiran (kosong <-> terisi penuh), dan rotasi.',
      'Terapkan Simetris: Terapkan aturan yang identik dari pasangan kiri (A -> B) ke pasangan kanan (C -> D).'
    ],
    speedHack: 'Pisahkan 2 aturan: jumlah sisi dan warna isi. Eliminasi opsi yang hanya benar salah satu sifatnya.',
    matchingSubCategories: ['Figural (Analogi)']
  },
  {
    id: 'tiu-figural-matriks',
    category: 'TIU',
    title: 'Figural: Penalaran Matriks 3×3 (Perspektif Baris & Kolom)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Figural: Penalaran Matriks',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/FIGURAL.pdf',
    competencyDesc: 'Mengukur kemampuan memahami pola gambar melalui perspektif baris dan kolom pada matriks 3×3 untuk menentukan elemen yang melengkapi petak kosong.',
    theoryPoints: [
      'Baca Per Kolom (Vertikal): Pastikan bentuk dasar bangun yang konsisten pada kolom ke-3.',
      'Baca Per Baris (Horizontal): Cek atribut gaya (hitam penuh vs garis tepi, ada/tidaknya titik penanda) yang berlaku pada baris ke-3.'
    ],
    speedHack: 'Gunakan aturan silang: bentuk dari Kolom 3 + warna/atribut dari Baris 3 = Jawaban Mutlak.',
    matchingSubCategories: ['Figural (Penalaran Matriks)']
  },

  // ==========================================
  // TKP — KEPMENPAN-RB NO. 674 TAHUN 2026 (6 ASPEK RESMI)
  // ==========================================
  {
    id: 'tkp-pelayanan-publik',
    category: 'TKP',
    title: 'Pelayanan Publik: Ramah, Cekatan, Tanpa Pamrih & Perbaikan',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Aspek TKP 1: Pelayanan Publik',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TKP/TKP Pelayanan Publik.pdf',
    competencyDesc: 'Menilai kemampuan memberikan pelayanan terbaik kepada publik melalui sikap ramah, respons cekatan, pelayanan tanpa pamrih (anti-suap), dan perbaikan kualitas berkelanjutan.',
    theoryPoints: [
      'Prioritas Pemohon & Kendala Teknis: Beri solusi nyata (antrean cadangan, pendampingan lansia/disabilitas) daripada sekadar menyuruh menunggu.',
      'Tanpa Pamrih: Tolak halus namun tegas segala bentuk uang terima kasih atau gratifikasi layanan.'
    ],
    speedHack: 'Skor 5 Pelayanan Publik = Turun tangan langsung mendampingi/memberi solusi darurat + ramah + tolak imbalan.',
    matchingSubCategories: ['Pelayanan Publik']
  },
  {
    id: 'tkp-jejaring-kerja',
    category: 'TKP',
    title: 'Jejaring Kerja: Kolaborasi Internal, Eksternal & Mediasi',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Aspek TKP 2: Jejaring Kerja',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TKP/TKP Jejaring Kerja.pdf',
    competencyDesc: 'Menilai kemampuan membangun dan memelihara kolaborasi internal serta eksternal yang mendorong peran aktif berbagai pihak demi tujuan organisasi.',
    theoryPoints: [
      'Rekan Tim Pasif: Ajak berdiskusi empat mata secara empatik, cari kendalanya, dan dampingi tanpa mengambil alih seluruh tanggung jawabnya.',
      'Konflik Rapat: Jadilah mediator netral yang merumuskan titik temu sinergi bagi target instansi.'
    ],
    speedHack: 'Skor 5 Jejaring Kerja = Ajak bicara empat mata / mediasi netral / petakan kompetensi bersama.',
    matchingSubCategories: ['Jejaring Kerja']
  },
  {
    id: 'tkp-sosial-budaya',
    category: 'TKP',
    title: 'Sosial Budaya: Hubungan Sosial Positif & Inklusivitas',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Aspek TKP 3: Sosial Budaya',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TKP/TKP Sosial Budaya.pdf',
    competencyDesc: 'Menilai kemampuan membangun hubungan sosial positif berlandaskan penghargaan terhadap keragaman latar belakang sosial budaya untuk mewujudkan komunitas harmonis.',
    theoryPoints: [
      'Mutasi Daerah Baru/3T: Terbuka mempelajari adat/bahasa lokal dan bersilaturahmi dengan masyarakat tanpa mengisolasi diri.',
      'Inklusivitas Kerja: Merangkul rekan kerja minoritas atau pegawai baru agar tercipta ruang kerja hangat.'
    ],
    speedHack: 'Skor 5 Sosial Budaya = Aktif berbaur, menghargai tradisi setempat, dan merangkul semua kalangan tanpa eksklusivitas.',
    matchingSubCategories: ['Sosial Budaya']
  },
  {
    id: 'tkp-adaptasi-tik',
    category: 'TKP',
    title: 'Adaptasi Perkembangan TIK: Digitalisasi Etis & Keamanan',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Aspek TKP 4: Adaptasi Perkembangan TIK',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TKP/TKP TIK.pdf',
    competencyDesc: 'Menilai kemampuan menyesuaikan diri terhadap perkembangan TIK melalui pemanfaatan teknologi secara bijak untuk mempermudah tugas dengan tetap mematuhi prinsip etis dan keamanan.',
    theoryPoints: [
      'Transformasi Digital: Buat panduan ringkas dan latih rekan senior alih-alih mengerjakan terus untuk mereka atau membiarkan cara manual.',
      'Etika & Keamanan Siber: Jangan klik tautan phishing, amankan kredensial, dan laporkan ke Tim CSIRT / IT dinas.'
    ],
    speedHack: 'Skor 5 Adaptasi TIK = Antusias adopsi teknologi + mengajari rekan + patuh etika & keamanan data (CSIRT).',
    matchingSubCategories: ['Adaptasi Perkembangan TIK']
  },
  {
    id: 'tkp-profesionalisme',
    category: 'TKP',
    title: 'Profesionalisme: Keahlian, Akuntabilitas, Integritas & Efisiensi',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Aspek TKP 5: Profesionalisme',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TKP/TKP Profesionalisme.pdf',
    competencyDesc: 'Menilai kemampuan menampilkan keahlian bidang, mengedepankan akuntabilitas serta integritas, dan menunjukkan komitmen perbaikan kinerja dalam organisasi.',
    theoryPoints: [
      'Manajemen Prioritas: Analisis urgensi tugas, komunikasikan tenggat secara sopan, dan tuntaskan semua amanah tanpa mengorbankan kualitas.',
      'Inovasi Prosedur: Usulkan penyederhanaan alur kerja terukur kepada pimpinan alih-alih memangkas verifikasi sepihak.'
    ],
    speedHack: 'Skor 5 Profesionalisme = Fokus solusi terukur + komunikasi transparan + patuh SOP + tuntaskan tanggung jawab.',
    matchingSubCategories: ['Profesionalisme']
  },
  {
    id: 'tkp-anti-radikalisme',
    category: 'TKP',
    title: 'Anti Radikalisme: Tolak Kekerasan, Pemaksaan & Jaga Kebangsaan',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Aspek TKP 6: Anti Radikalisme',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TKP/TKP Anti Radikalisme.pdf',
    competencyDesc: 'Menilai kemampuan berpikir dan bertindak bijak, menolak segala bentuk kekerasan dan pemaksaan kehendak atas keyakinan pribadi, serta menerima perbedaan dalam bingkai ideologi bangsa.',
    theoryPoints: [
      'Provokasi Grup Kerja: Sikapi tenang, jangan sebarkan ulang, ingatkan netralitas & Pancasila, lalu laporkan melalui jalur resmi/inspektorat.',
      'Tolak Eksklusivisme Tim: Tegaskan prinsip persatuan dan profesionalitas pelayanan publik tanpa membeda-bedakan keyakinan.'
    ],
    speedHack: 'Skor 5 Anti Radikalisme = Tegas & tenang + tidak ikut emosi/diam saja + lapor jalur resmi + jaga persatuan.',
    matchingSubCategories: ['Anti Radikalisme']
  },

  // ==========================================
  // SKB TI / PRANATA KOMPUTER (TAHAP SKB — BOBOT 60% PERMENPAN-RB 18/2026)
  // ==========================================
  {
    id: 'skb-subnetting-cidr',
    category: 'SKB_TI',
    title: 'SKB TI: Jaringan Komputer & Subnetting IPv4 CIDR',
    officialScope: 'PermenPAN-RB No. 18/2026 — Materi SKB Jabatan Fungsional Pranata Komputer',
    sourceDoc: 'PermenPAN-RB 18/2026 & Materi SKB TI / Prakom',
    competencyDesc: 'Menghitung alokasi IP jaringan dinas, jumlah host valid, subnet mask desimal, serta segmen VLAN pada infrastruktur jaringan pemerintahan.',
    theoryPoints: [
      'Rumus Host Valid: 2^(32 - prefix) - 2 (dikurangi Network ID dan Broadcast ID).',
      'Subnet Mask: /24 (.0), /25 (.128), /26 (.192), /27 (.224), /28 (.240), /29 (.248), /30 (.252).'
    ],
    speedHack: 'Hafalkan /27 = 30 host (.224); /28 = 14 host (.240); /29 = 6 host (.248); /30 = 2 host (.252).',
    matchingSubCategories: ['Jaringan Komputer & Subnetting CIDR']
  },
  {
    id: 'skb-keamanan-siber',
    category: 'SKB_TI',
    title: 'SKB TI: Keamanan Informasi, Kriptografi & OWASP',
    officialScope: 'PermenPAN-RB No. 18/2026 — Pengamanan Sistem Informasi SPBE',
    sourceDoc: 'PermenPAN-RB 18/2026 & Materi SKB TI / Prakom',
    competencyDesc: 'Menguasai pilar CIA Triad, standar ISO/IEC 27001, kriptografi asimetris, Zero Trust Architecture, serta mitigasi SQL Injection dan XSS.',
    theoryPoints: [
      'CIA Triad: Confidentiality (enkripsi), Integrity (hashing SHA-256), Availability (anti-DDoS & failover).',
      'Mitigasi OWASP: SQL Injection -> Prepared Statements; XSS -> Output Encoding & CSP.'
    ],
    speedHack: 'Enkripsi = Confidentiality; Hash = Integrity; Prepared Statements = Anti SQLi; Never Trust Always Verify = Zero Trust.',
    matchingSubCategories: ['Keamanan Informasi & Kriptografi SPBE']
  },
  {
    id: 'skb-basis-data',
    category: 'SKB_TI',
    title: 'SKB TI: Basis Data Relasional, Normalisasi & SQL',
    officialScope: 'PermenPAN-RB No. 18/2026 — Perancangan & Optimasi Basis Data',
    sourceDoc: 'PermenPAN-RB 18/2026 & Materi SKB TI / Prakom',
    competencyDesc: 'Menguasai normalisasi 1NF-3NF, properti transaksi ACID, indeks B-Tree, operasi JOIN, dan integritas referensial Foreign Key.',
    theoryPoints: [
      'Normalisasi: 1NF (atomik), 2NF (bebas partial dependency), 3NF (bebas transitive dependency).',
      'ACID & Indexing: Atomicity (All-or-Nothing) dan B-Tree untuk mempercepat pencarian WHERE/RANGE.'
    ],
    speedHack: '1NF = Atomik; 2NF = Bebas Parsial; 3NF = Bebas Transitif; ACID Atomicity = Rollback penuh jika gagal.',
    matchingSubCategories: ['Basis Data Relasional & Normalisasi SQL']
  },
  {
    id: 'skb-rpl-devops',
    category: 'SKB_TI',
    title: 'SKB TI: Rekayasa Perangkat Lunak, REST API & DevOps',
    officialScope: 'PermenPAN-RB No. 18/2026 — Pengembangan & Deployment Aplikasi',
    sourceDoc: 'PermenPAN-RB 18/2026 & Materi SKB TI / Prakom',
    competencyDesc: 'Menguasai status kode HTTP (401 vs 403), Agile Scrum, Docker containerization, CI/CD pipeline, Git workflow, dan arsitektur Microservices.',
    theoryPoints: [
      'HTTP Auth: 401 Unauthorized (belum login/token invalid) vs 403 Forbidden (sudah login tapi tidak punya izin role).',
      'DevOps: Docker mengisolasi aplikasi + dependensi; CI/CD mengotomasi pengujian & rilis.'
    ],
    speedHack: '401 = Belum login; 403 = Dilarang akses role; PUT/DELETE = Idempotent.',
    matchingSubCategories: ['Rekayasa Perangkat Lunak & DevOps']
  },
  {
    id: 'skb-spbe-regulasi',
    category: 'SKB_TI',
    title: 'SKB TI: Tata Kelola SPBE, Satu Data & UU PDP',
    officialScope: 'PermenPAN-RB No. 18/2026 — Regulasi TIK Pemerintahan Nasional',
    sourceDoc: 'PermenPAN-RB 18/2026 & Perpres 95/2018, Perpres 39/2019, UU 27/2022',
    competencyDesc: 'Menguasai payung hukum SPBE (Perpres 95/2018), Satu Data Indonesia (Perpres 39/2019), Pelindungan Data Pribadi (UU 27/2022), Manajemen Risiko SPBE, CSIRT, dan SLA.',
    theoryPoints: [
      'Regulasi Inti: Perpres 95/2018 (SPBE), Perpres 39/2019 (Satu Data), UU 27/2022 (UU PDP), PermenPANRB 5/2020 (Manajemen Risiko).',
      'Operasional: Interoperabilitas data antar-instansi dan CSIRT untuk respons insiden siber.'
    ],
    speedHack: '95/2018 = SPBE; 39/2019 = Satu Data; UU 27/2022 = Data Pribadi; 5/2020 = Manajemen Risiko.',
    matchingSubCategories: ['Tata Kelola SPBE & Regulasi TIK Nasional']
  },
  {
    id: 'tiu-verbal-disjungtif',
    category: 'TIU',
    title: 'Verbal: Silogisme Disjungtif & Implikasi Negatif (HOTS)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Pengembangan Logika Deduktif',
    sourceDoc: 'KepmenPAN-RB 674/2026 & Riset HOTS CAT BKN Terbaru',
    competencyDesc: 'Menguji penarikan kesimpulan dari premis pengandaian disjungtif ("A atau B") ketika salah satu syarat terbukti tidak terpenuhi.',
    theoryPoints: [
      'Bentuk Umum: Jika P maka (A atau B). Fakta menunjukkan subjek adalah P dan bukan B (~B).',
      'Kesimpulan Mutlak: Agar aturan tetap sah, subjek pasti wajib memenuhi A.'
    ],
    speedHack: 'P -> (A atau B), ternyata Bukan B -> Kesimpulan pasti: Wajib A!',
    matchingSubCategories: ['Silogisme']
  },
  {
    id: 'tiu-numerik-pencacahan-peluang',
    category: 'TIU',
    title: 'Numerik: Kaidah Pencacahan (Permutasi, Kombinasi & Peluang)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Soal Cerita Kuantitatif Lanjutan',
    sourceDoc: 'KepmenPAN-RB 674/2026 & /doc/MATERI TIU/TIU SUB PELUANG.pdf',
    competencyDesc: 'Membedakan penyusunan jabatan berurutan (Permutasi), pembentukan tim tanpa urutan (Kombinasi), dan peluang pengambilan objek acak.',
    theoryPoints: [
      'Permutasi P(n, r) = n! / (n - r)! untuk jabatan berbeda (Ketua, Sekretaris, Bendahara).',
      'Kombinasi C(n, r) = n! / [r!(n - r)!] untuk memilih anggota kelompok/sub-tim atau bola acak.'
    ],
    speedHack: 'Jabatan berbeda = Permutasi (kali berurutan); Tim tanpa jabatan = Kombinasi; Kata hubung DAN = KALI.',
    matchingSubCategories: ['Soal Cerita']
  },
  {
    id: 'tiu-numerik-kecukupan-data',
    category: 'TIU',
    title: 'Numerik: Kecukupan Data (Pernyataan 1 & Pernyataan 2)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Kemampuan Numerik: Kecukupan Data',
    sourceDoc: 'KepmenPAN-RB 674/2026 & Kisi-Kisi SKD CPNS 2026',
    competencyDesc: 'Mengukur kemampuan mengevaluasi apakah informasi pada Pernyataan (1) dan Pernyataan (2) cukup secara tunggal atau bersama-sama untuk menjawab pertanyaan kuantitatif.',
    theoryPoints: [
      'Uji Pernyataan (1) secara terpisah terlebih dahulu (abaikan Pernyataan 2). Jika menghasilkan jawaban tunggal pasti, kandidatnya A atau D.',
      'Uji Pernyataan (2) secara terpisah (abaikan Pernyataan 1). Jika (1) saja tidak cukup dan (2) saja cukup, jawab B; jika keduanya cukup sendiri-sendiri, jawab D.',
      'Jika masing-masing tidak cukup, gabungkan (1) + (2): cukup bersama-sama = C; tetap ambigu/multi-solusi = E.'
    ],
    speedHack: 'Jangan hitung nilai akhirnya sampai tuntas jika tidak perlu! Cukup pastikan apakah persamaan menghasilkan SATU nilai tunggal yang unik.',
    matchingSubCategories: ['Kecukupan Data']
  },
  {
    id: 'tiu-numerik-rasio-tiga',
    category: 'TIU',
    title: 'Numerik: Perbandingan Rasio 3 Variabel Bertingkat (A:B & B:C)',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Perbandingan Kuantitatif & Soal Cerita',
    sourceDoc: 'KepmenPAN-RB 674/2026 & Riset Soal Cerita HOTS',
    competencyDesc: 'Menyatukan dua perbandingan terpisah melalui variabel penghubung yang sama untuk mencari selisih atau jumlah keseluruhan.',
    theoryPoints: [
      'Samakan angka rasio variabel penghubung (B) menggunakan KPK sebelum menjumlah atau mengurangkan bagian.',
      'Gunakan nilai selisih nyata dibagi selisih rasio untuk menemukan nilai 1 bagian.'
    ],
    speedHack: 'Kunci variabel tengah (samakan B), gabung A:B:C, lalu kalikan 1 bagian dengan total rasio.',
    matchingSubCategories: ['Soal Cerita', 'Perbandingan Kuantitatif']
  },
  {
    id: 'twk-bela-negara-digital',
    category: 'TWK',
    title: 'Bela Negara Digital: Perlindungan Data Warga & Anti-Hoaks',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Bela Negara Kontekstual Ruang Siber',
    sourceDoc: 'KepmenPAN-RB 674/2026 & Riset TWK Penalaran Terbaru',
    competencyDesc: 'Mengukur kesiapan bela negara non-militer dalam mengamankan kebocoran data publik (NIK/bansos) serta melawan cyber warfare hoaks adu domba.',
    theoryPoints: [
      'Kebocoran Data Publik: Jangan menyebarkan tangkapan layar tautan terbuka; segera lapor instansi berwenang untuk menutup akses.',
      'Perang Informasi: Lawan disinformasi SARA dengan literasi digital (saring sebelum sharing) dan konten persatuan.'
    ],
    speedHack: 'Celah data -> Lapor & tutup akses (jangan diviralkan!); Hoaks -> Literasi digital & klarifikasi fakta.',
    matchingSubCategories: ['Bela Negara']
  },
  {
    id: 'twk-nasionalisme-global',
    category: 'TWK',
    title: 'Nasionalisme Era Globalisasi: Adaptasi Budaya & Identitas',
    officialScope: 'KepmenPAN-RB No. 674/2026 — Aktualisasi Nasionalisme Modern',
    sourceDoc: 'KepmenPAN-RB 674/2026 & Riset TWK HOTS Terbaru',
    competencyDesc: 'Menilai kemampuan menjaga jati diri bangsa dan seni/bahasa daerah secara kreatif di tengah arus budaya pop global tanpa bersikap anti-asing ekstrem.',
    theoryPoints: [
      'Inovasi Kebudayaan: Kolaborasi seniman tradisi dan kreator digital muda agar budaya lokal diminati lintas generasi.',
      'Kedaulatan Bahasa: Mengutamakan Bahasa Indonesia baku pada papan layanan publik dan tata naskah resmi.'
    ],
    speedHack: 'Tolak opsi ekstrem ("blokir total internet/bahasa asing") dan opsi pasif; pilih inovasi pelestarian adaptif.',
    matchingSubCategories: ['Nasionalisme']
  }
];

interface KisiKisiViewProps {
  questions: Question[];
  onStartDrill?: (category: Category) => void;
  initialDrillTarget?: { category: Category; subCategory: string } | null;
  onConsumedInitialTarget?: () => void;
}

const KISI_DRILL_SESSIONS_KEY = 'cpns_kisi_drill_sessions_v1';
const KISI_ACTIVE_TOPIC_KEY = 'cpns_kisi_active_topic_v1';

interface KisiDrillSession {
  queueIds: string[];
  currentIndex: number;
  streak: number;
  scoreTotal: number;
}

function loadKisiSessions(): Record<string, KisiDrillSession> {
  try {
    const raw = localStorage.getItem(KISI_DRILL_SESSIONS_KEY);
    return raw ? (JSON.parse(raw) as Record<string, KisiDrillSession>) : {};
  } catch {
    return {};
  }
}

export const KisiKisiView: React.FC<KisiKisiViewProps> = ({
  questions,
  initialDrillTarget,
  onConsumedInitialTarget,
}) => {
  const [selectedPillar, setSelectedPillar] = useState<'ALL' | Category>('ALL');
  const [searchQuery, setSearchQuery] = useState('');
  const [activeDrillTopic, setActiveDrillTopic] = useState<KisiKisiTopic | null>(null);
  const [savedSessions, setSavedSessions] = useState<Record<string, KisiDrillSession>>(() => loadKisiSessions());
  const hasRestoredTopicRef = React.useRef(false);

  // Drill State for in-view targeted practice
  const [drillQuestions, setDrillQuestions] = useState<Question[]>([]);
  const [drillIndex, setDrillIndex] = useState(0);
  const [drillSelectedOption, setDrillSelectedOption] = useState<OptionKey | null>(null);
  const [drillAnswered, setDrillAnswered] = useState(false);
  const [drillSeconds, setDrillSeconds] = useState(0);
  const [drillBookmarkedIds, setDrillBookmarkedIds] = useState<string[]>(getBookmarkedIds());
  const [drillStreak, setDrillStreak] = useState(0);
  const [drillScoreTotal, setDrillScoreTotal] = useState(0);

  // Filter topics based on pillar and search query
  const filteredTopics = useMemo(() => {
    return COMPREHENSIVE_KISI_KISI.filter(topic => {
      const matchPillar = selectedPillar === 'ALL' || topic.category === selectedPillar;
      if (!matchPillar) return false;

      if (!searchQuery.trim()) return true;
      const q = searchQuery.toLowerCase();
      return (
        topic.title.toLowerCase().includes(q) ||
        topic.competencyDesc.toLowerCase().includes(q) ||
        topic.officialScope.toLowerCase().includes(q) ||
        topic.speedHack.toLowerCase().includes(q) ||
        topic.sourceDoc.toLowerCase().includes(q) ||
        topic.theoryPoints.some(tp => tp.toLowerCase().includes(q))
      );
    });
  }, [selectedPillar, searchQuery]);

  // Pillar counts
  const pillarCounts = useMemo(() => {
    const counts: Record<string, number> = { ALL: COMPREHENSIVE_KISI_KISI.length, TWK: 0, TIU: 0, TKP: 0, SKB_TI: 0 };
    COMPREHENSIVE_KISI_KISI.forEach(t => {
      counts[t.category] = (counts[t.category] || 0) + 1;
    });
    return counts;
  }, []);

  // Count questions in vault for each topic
  const getQuestionCountForTopic = (topic: KisiKisiTopic) => {
    return questions.filter(q => 
      q.category === topic.category && 
      topic.matchingSubCategories.includes(q.subCategory)
    ).length;
  };

  // Launch or resume targeted drill for this topic
  const handleLaunchDrill = (topic: KisiKisiTopic, forceRestart = false) => {
    const matched = questions.filter(q => 
      q.category === topic.category && 
      topic.matchingSubCategories.includes(q.subCategory)
    );

    const pool = matched.length > 0 ? matched : questions.filter(q => q.category === topic.category);
    const existing = !forceRestart ? savedSessions[topic.id] : undefined;

    let queue: Question[] = [];
    let startIdx = 0;
    let startStreak = 0;
    let startScore = 0;

    if (existing && existing.queueIds.length > 0) {
      const qMap = new Map(pool.map(q => [q.id, q]));
      const restored = existing.queueIds
        .map(id => qMap.get(id))
        .filter((q): q is Question => Boolean(q));
      if (restored.length > 0) {
        queue = restored;
        startIdx = existing.currentIndex % restored.length;
        startStreak = existing.streak;
        startScore = existing.scoreTotal;
      }
    }

    if (queue.length === 0) {
      queue = [...pool].sort(() => Math.random() - 0.5);
    }

    setDrillQuestions(queue);
    setDrillIndex(startIdx);
    setDrillSelectedOption(null);
    setDrillAnswered(false);
    setDrillSeconds(0);
    setDrillStreak(startStreak);
    setDrillScoreTotal(startScore);
    setActiveDrillTopic(topic);
    try {
      localStorage.setItem(KISI_ACTIVE_TOPIC_KEY, topic.id);
    } catch {}
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleCloseDrill = () => {
    setActiveDrillTopic(null);
    setDrillQuestions([]);
    try {
      localStorage.removeItem(KISI_ACTIVE_TOPIC_KEY);
    } catch {}
  };

  // Auto-resume active Kisi-Kisi drill on mount (e.g. after tab switch or page refresh)
  React.useEffect(() => {
    if (questions.length === 0 || hasRestoredTopicRef.current) return;
    hasRestoredTopicRef.current = true;
    if (initialDrillTarget) return;
    try {
      const activeId = localStorage.getItem(KISI_ACTIVE_TOPIC_KEY);
      if (activeId) {
        const topic = COMPREHENSIVE_KISI_KISI.find(t => t.id === activeId);
        if (topic) {
          handleLaunchDrill(topic, false);
        }
      }
    } catch {}
  }, [questions]);

  // Launch targeted drill directly when navigated from Radar weakness card
  React.useEffect(() => {
    if (!initialDrillTarget || questions.length === 0) return;
    const matchedTopic = COMPREHENSIVE_KISI_KISI.find(
      t =>
        t.category === initialDrillTarget.category &&
        t.matchingSubCategories.includes(initialDrillTarget.subCategory)
    );
    if (matchedTopic) {
      handleLaunchDrill(matchedTopic, false);
    } else {
      setActiveDrillTopic(null);
      setSelectedPillar(initialDrillTarget.category);
      setSearchQuery(initialDrillTarget.subCategory);
    }
    onConsumedInitialTarget?.();
  }, [initialDrillTarget, questions]);

  // Persist per-topic drill progress whenever index/streak/score changes
  React.useEffect(() => {
    if (!activeDrillTopic || drillQuestions.length === 0) return;
    const updated: Record<string, KisiDrillSession> = {
      ...savedSessions,
      [activeDrillTopic.id]: {
        queueIds: drillQuestions.map(q => q.id),
        currentIndex: drillIndex,
        streak: drillStreak,
        scoreTotal: drillScoreTotal,
      },
    };
    setSavedSessions(updated);
    try {
      localStorage.setItem(KISI_DRILL_SESSIONS_KEY, JSON.stringify(updated));
    } catch {}
  }, [activeDrillTopic, drillQuestions, drillIndex, drillStreak, drillScoreTotal]);

  // Timer for active drill
  React.useEffect(() => {
    let timer: any = null;
    if (activeDrillTopic && !drillAnswered) {
      timer = setInterval(() => {
        setDrillSeconds(s => s + 1);
      }, 1000);
    }
    return () => clearInterval(timer);
  }, [activeDrillTopic, drillAnswered]);

  const currentDrillQ = drillQuestions[drillIndex];

  const handleDrillSelectOption = (opt: OptionKey) => {
    if (drillAnswered || !currentDrillQ) return;
    setDrillSelectedOption(opt);
    setDrillAnswered(true);

    const isTkp = currentDrillQ.category === 'TKP';
    let isCorrect = false;
    let earned = 0;
    if (isTkp) {
      earned = currentDrillQ.optionScores?.[opt] || 0;
      isCorrect = earned === 5;
    } else {
      isCorrect = opt === currentDrillQ.correctOption;
      earned = isCorrect ? 5 : 0;
    }

    if (isCorrect) {
      setDrillStreak(s => s + 1);
    } else {
      setDrillStreak(0);
    }
    setDrillScoreTotal(s => s + earned);

    // Persist to history
    recordDrillAnswer(currentDrillQ.id, isCorrect, opt);
  };

  const handleDrillNext = () => {
    setDrillAnswered(false);
    setDrillSelectedOption(null);
    setDrillSeconds(0);
    setDrillIndex(prev => (prev + 1) % Math.max(1, drillQuestions.length));
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleToggleBookmark = (id: string) => {
    const updated = toggleBookmark(id);
    setDrillBookmarkedIds(updated);
  };

  // RENDER: If Active Drill Mode is active, show Focused Drill View
  if (activeDrillTopic && currentDrillQ) {
    const isTkp = currentDrillQ.category === 'TKP';
    const isBookmarked = drillBookmarkedIds.includes(currentDrillQ.id);
    const selectedScore = drillSelectedOption && isTkp ? (currentDrillQ.optionScores?.[drillSelectedOption] ?? 0) : 0;
    const isCorrectChoice = isTkp ? selectedScore === 5 : drillSelectedOption === currentDrillQ.correctOption;

    return (
      <div className="w-full space-y-6 pb-20 animate-fade-in">
        {/* Header Bar: Topic and Back Button */}
        <div className="bg-white border border-slate-200/90 rounded-2xl p-4 flex flex-wrap items-center justify-between gap-3 shadow-xs">
          <div className="flex items-center gap-2.5">
            <button
              onClick={handleCloseDrill}
              className="px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 text-xs font-bold flex items-center gap-1.5 transition-all active:scale-[0.96] cursor-pointer"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>Kembali ke Katalog Kisi-Kisi</span>
            </button>
            <div className="hidden sm:block text-slate-300">|</div>
            <div>
              <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded bg-blue-50 text-blue-700 font-extrabold border border-blue-200 mr-2">
                {activeDrillTopic.category}
              </span>
              <span className="text-xs font-bold text-slate-800">
                {activeDrillTopic.title}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2 font-mono text-xs font-bold">
            <div className="px-2.5 py-1 rounded-lg bg-slate-100 border border-slate-200 text-slate-700">
              Soal {drillIndex + 1} / {drillQuestions.length}
            </div>
            {drillStreak > 1 && (
              <div className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-amber-50 border border-amber-200 text-amber-900">
                <Flame className="w-3.5 h-3.5 fill-current text-amber-500" />
                <span>{drillStreak} Streak</span>
              </div>
            )}
          </div>
        </div>

        {/* Question Card */}
        <div className="bg-white border border-slate-200/90 rounded-3xl p-6 md:p-8 space-y-6 shadow-sm relative">
          <div className="flex items-center justify-between gap-4 border-b border-slate-100 pb-4">
            <div className="flex items-center gap-2">
              <span className="text-xs font-bold text-slate-600">
                {currentDrillQ.subCategory}
              </span>
              <span className="text-[11px] font-mono text-slate-400 hidden sm:inline">
                • {activeDrillTopic.sourceDoc}
              </span>
            </div>

            <div className="flex items-center gap-2">
              <div className={`flex items-center gap-1.5 px-3 py-1 rounded-xl font-mono text-xs font-bold ${
                drillSeconds > 54 ? 'bg-rose-50 text-rose-700 border border-rose-300' : 'bg-slate-100 text-slate-700'
              }`}>
                <Clock className="w-3.5 h-3.5" />
                <span>{drillSeconds}s</span>
              </div>
              <button
                onClick={() => handleToggleBookmark(currentDrillQ.id)}
                className={`p-2 rounded-xl border transition-all cursor-pointer ${
                  isBookmarked
                    ? 'bg-amber-50 border-amber-300 text-amber-600'
                    : 'bg-slate-50 border-slate-200 text-slate-400 hover:text-slate-700'
                }`}
                title="Tandai Soal (Bookmark)"
              >
                {isBookmarked ? <BookmarkCheck className="w-4 h-4" /> : <Bookmark className="w-4 h-4" />}
              </button>
            </div>
          </div>

          {/* Question Text */}
          <div className="text-[15px] md:text-[17px] text-slate-800 font-medium leading-[1.7]">
            {renderFormattedQuestion(currentDrillQ.question)}
          </div>

          {currentDrillQ.figuralSvg && (
            <div
              className="figural-canvas p-4 rounded-2xl bg-slate-50 border border-slate-200/90 flex items-center justify-center"
              dangerouslySetInnerHTML={{ __html: currentDrillQ.figuralSvg }}
            />
          )}

          {/* Options */}
          <div className="space-y-2.5 pt-2">
            {(['A', 'B', 'C', 'D', 'E'] as const).map(opt => {
              const optText = currentDrillQ.options[opt];
              if (!optText) return null;

              let style = 'bg-slate-50/70 border-slate-200/80 hover:bg-slate-100/90 hover:border-slate-300 text-slate-800';

              if (drillAnswered) {
                if (isTkp) {
                  const score = currentDrillQ.optionScores?.[opt] ?? 0;
                  if (opt === drillSelectedOption) {
                    style = score === 5
                      ? 'bg-emerald-50 border-emerald-400 text-emerald-950 ring-2 ring-emerald-500/20'
                      : 'bg-amber-50 border-amber-300 text-amber-950 ring-2 ring-amber-500/20';
                  } else if (score === 5) {
                    style = 'bg-emerald-50/70 border-emerald-300 text-emerald-900 border-dashed';
                  } else {
                    style = 'opacity-50 border-slate-200 text-slate-600';
                  }
                } else {
                  if (opt === currentDrillQ.correctOption) {
                    style = 'bg-emerald-50 border-emerald-400 text-emerald-950 font-semibold ring-2 ring-emerald-500/20';
                  } else if (opt === drillSelectedOption) {
                    style = 'bg-rose-50 border-rose-300 text-rose-950 ring-2 ring-rose-500/20';
                  } else {
                    style = 'opacity-40 border-slate-200 text-slate-600';
                  }
                }
              }

              return (
                <button
                  key={opt}
                  onClick={() => handleDrillSelectOption(opt)}
                  disabled={drillAnswered}
                  className={`w-full text-left p-4 rounded-2xl border text-sm flex items-start gap-3.5 transition-all duration-150 active:scale-[0.99] cursor-pointer ${style}`}
                >
                  <span className="w-7 h-7 rounded-lg bg-white border border-slate-200 flex items-center justify-center font-mono font-bold text-xs shrink-0 text-slate-700 shadow-2xs">
                    {opt}
                  </span>
                  <div className="flex-1 leading-[1.6] pt-0.5 flex items-center gap-3">
                    {currentDrillQ.optionSvgs?.[opt] && (
                      <span
                        className="figural-canvas w-12 h-12 rounded-xl border border-slate-200 bg-white p-1 shrink-0 inline-flex items-center justify-center"
                        dangerouslySetInnerHTML={{ __html: currentDrillQ.optionSvgs[opt] }}
                      />
                    )}
                    <span>{renderFormattedText(optText)}</span>
                  </div>
                  {drillAnswered && isTkp && (
                    <span className="px-2 py-0.5 rounded font-mono font-extrabold text-xs bg-slate-100 text-slate-700 border border-slate-200 shrink-0">
                      Skor {currentDrillQ.optionScores?.[opt] ?? 0}
                    </span>
                  )}
                </button>
              );
            })}
          </div>

          {/* Explanation Drawer */}
          {drillAnswered && (
            <div className="pt-4 border-t border-slate-100 space-y-4 animate-fade-in">
              <div className={`p-4 rounded-2xl border flex items-start gap-3 ${
                isCorrectChoice ? 'bg-emerald-50 border-emerald-200 text-emerald-950' : 'bg-rose-50 border-rose-200 text-rose-950'
              }`}>
                {isCorrectChoice ? (
                  <CheckCheck className="w-5 h-5 text-emerald-600 shrink-0 mt-0.5" />
                ) : (
                  <AlertCircle className="w-5 h-5 text-rose-600 shrink-0 mt-0.5" />
                )}
                <div>
                  <h4 className="font-bold text-sm">
                    {isCorrectChoice ? 'Jawaban Tepat! Refleks Analisis Akurat.' : 'Jawaban Kurang Tepat!'}
                  </h4>
                  <p className="text-xs mt-1 leading-relaxed">
                    {isTkp
                      ? `Anda memilih opsi ${drillSelectedOption} dengan Skor ${selectedScore}/5.`
                      : `Kunci jawaban resmi adalah ${currentDrillQ.correctOption}.`}
                  </p>
                </div>
              </div>

              {/* Full Discussion */}
              <div className="bg-slate-50/80 border border-slate-200/80 rounded-2xl p-5 space-y-3">
                <div className="flex items-center justify-between text-xs font-mono text-slate-500 border-b border-slate-200/60 pb-2">
                  <span className="font-bold uppercase tracking-wider">Pembahasan Sesuai Dokumen Vault</span>
                  <span>{activeDrillTopic.sourceDoc}</span>
                </div>
                <div className="text-sm text-slate-800 font-normal">
                  {renderFormattedExplanation(currentDrillQ.explanation)}
                </div>

                {currentDrillQ.trapAnalysis && (
                  <div className="p-3 bg-amber-50 border border-amber-200/80 rounded-xl text-xs text-amber-900 leading-relaxed">
                    <strong>⚠️ Jebakan Pengecoh BKN:</strong> {currentDrillQ.trapAnalysis}
                  </div>
                )}

                {currentDrillQ.speedHack && (
                  <div className="p-3 bg-blue-50 border border-blue-200/80 rounded-xl text-xs text-blue-900 leading-relaxed">
                    <strong>⚡ Rumus Kilat & Trik Taktis:</strong> {currentDrillQ.speedHack}
                  </div>
                )}
              </div>

          {/* Next Button */}
              <div className="flex items-center justify-end gap-3 pt-2">
                <button
                  onClick={handleDrillNext}
                  className="px-6 py-3 rounded-2xl bg-slate-900 hover:bg-slate-800 text-white font-bold text-sm flex items-center gap-2 shadow-xs active:scale-[0.96] transition-all cursor-pointer"
                >
                  <span>Lanjut Soal Berikutnya</span>
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Mobile Sticky Quick Next Bar in Kisi-Kisi Drill */}
        {drillAnswered && (
          <div className="fixed bottom-14 left-0 right-0 z-30 lg:hidden bg-white/95 backdrop-blur-md border-t border-slate-200/90 p-3 px-4 flex items-center justify-between shadow-xl animate-fade-in pb-safe">
            <div className="flex items-center gap-2">
              <span className={`text-xs font-mono font-bold px-2.5 py-1 rounded-lg ${
                isTkp
                  ? selectedScore === 5 ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-amber-50 text-amber-700 border border-amber-200'
                  : isCorrectChoice ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-rose-50 text-rose-700 border border-rose-200'
              }`}>
                {isTkp ? `Skor ${selectedScore}/5` : isCorrectChoice ? 'Benar (+5)' : 'Salah (0)'}
              </span>
              <span className="text-xs font-mono text-slate-500">
                {drillSeconds}s
              </span>
            </div>

            <button
              onClick={handleDrillNext}
              className="px-4 py-2.5 rounded-xl bg-slate-900 active:bg-slate-800 text-white font-bold text-xs flex items-center gap-1.5 shadow-md active:scale-[0.96] transition-transform cursor-pointer"
            >
              <span>Lanjut Soal</span>
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>
    );
  }

  // RENDER: Catalog of Official Kisi-Kisi
  return (
    <div className="w-full space-y-6 pb-20 animate-fade-in">
      {/* Editorial Header Banner */}
      <div className="bg-white border border-slate-200/90 rounded-3xl p-6 sm:p-8 space-y-4 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-500" />
              <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-500">
                Kisi-Kisi Resmi {COMPREHENSIVE_KISI_KISI.length} Topik — KepmenPAN-RB No. 674/2026 & PermenPAN-RB No. 18/2026
              </span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
              Katalog Lengkap Kisi-Kisi & Silabus SKD / SKB 2026
            </h1>
            <p className="text-sm text-slate-500 max-w-2xl leading-relaxed">
              Diselaraskan 100% dengan KepmenPAN-RB No. 674 Tahun 2026 (Materi SKD & Nilai Ambang Batas) dan PermenPAN-RB No. 18 Tahun 2026. Materi tidak sesuai telah dihapus; ditambah Penalaran Induktif, Perbandingan Kuantitatif (P vs Q), dan Figural Visual.
            </p>
          </div>

          {/* Quick Stats Pill */}
          <div className="flex items-center gap-3 bg-slate-50 border border-slate-200/80 p-3 rounded-2xl">
            <div className="text-center px-2">
              <div className="text-xs text-slate-400 font-mono">Passing Grade Resmi</div>
              <div className="text-sm font-extrabold text-slate-900 font-mono">TWK 65 • TIU 80 • TKP 166</div>
            </div>
            <div className="w-px h-8 bg-slate-200" />
            <div className="text-center px-2">
              <div className="text-xs text-slate-400 font-mono">Target Aman Ranking</div>
              <div className="text-sm font-extrabold text-emerald-600 font-mono">≥ 440 Poin</div>
            </div>
          </div>
        </div>

        {/* Filter and Search Controls */}
        <div className="pt-2 flex flex-col md:flex-row items-stretch md:items-center justify-between gap-3 border-t border-slate-100">
          {/* Segmented Category Filter with dynamic counts */}
          <div className="flex items-center gap-1 bg-slate-100/80 p-1 rounded-xl border border-slate-200/60 overflow-x-auto scrollbar-none max-w-full">
            {(['ALL', 'TWK', 'TIU', 'TKP', 'SKB_TI'] as const).map(cat => {
              const isActive = selectedPillar === cat;
              return (
                <button
                  key={cat}
                  onClick={() => setSelectedPillar(cat)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold whitespace-nowrap shrink-0 transition-all duration-150 ease-out cursor-pointer active:scale-[0.96] flex items-center gap-1.5 ${
                    isActive
                      ? 'bg-white text-slate-900 shadow-tab-active border border-slate-200/40'
                      : 'text-slate-500 hover:text-slate-900 hover:bg-white/50'
                  }`}
                >
                  <span>{cat === 'ALL' ? 'Semua Kisi-Kisi' : cat === 'SKB_TI' ? 'SKB TI' : cat}</span>
                  <span className={`text-[10px] font-mono px-1.5 py-0.2 rounded font-bold ${
                    isActive ? 'bg-slate-900 text-white' : 'bg-slate-200/80 text-slate-600'
                  }`}>
                    {pillarCounts[cat] || 0}
                  </span>
                </button>
              );
            })}
          </div>

          {/* Search Box */}
          <div className="relative w-full md:w-auto md:min-w-[280px]">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              type="text"
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              placeholder="Cari indikator, kausa, silogisme, CIDR, dokumen..."
              className="w-full pl-10 pr-4 py-2 bg-slate-50 hover:bg-white focus:bg-white border border-slate-200 rounded-xl text-xs text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-400 transition-all"
            />
          </div>
        </div>
      </div>

      {/* Grid of Official Kisi-Kisi Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
        {filteredTopics.map(topic => {
          const count = getQuestionCountForTopic(topic);
          return (
            <div
              key={topic.id}
              className="bg-white border border-slate-200/90 rounded-3xl p-6 space-y-4 shadow-sm hover:border-slate-300 transition-all flex flex-col justify-between group"
            >
              <div className="space-y-3">
                {/* Header Tag, Source Document & Available Questions Badge */}
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <div className="flex items-center gap-1.5 flex-wrap">
                    <span className={`px-2.5 py-1 rounded-md text-[10px] font-mono font-extrabold uppercase tracking-wide border ${
                      topic.category === 'TWK' 
                        ? 'bg-rose-50 text-rose-700 border-rose-200' 
                        : topic.category === 'TIU'
                          ? 'bg-blue-50 text-blue-700 border-blue-200'
                          : topic.category === 'TKP'
                            ? 'bg-amber-50 text-amber-700 border-amber-200'
                            : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                    }`}>
                      {topic.category}
                    </span>

                    <span className="text-[10px] font-mono text-slate-500 bg-slate-100 px-2 py-0.5 rounded border border-slate-200/80 flex items-center gap-1">
                      <FolderOpen className="w-3 h-3 text-slate-400" />
                      <span className="truncate max-w-[190px]" title={topic.sourceDoc}>{topic.sourceDoc.split('/').pop()}</span>
                    </span>
                  </div>

                  <span className="text-[11px] font-mono text-slate-600 font-bold flex items-center gap-1 bg-slate-50 px-2 py-0.5 rounded-md border border-slate-200/80">
                    <FileText className="w-3 h-3 text-blue-600" />
                    <span>{count} Soal di Vault</span>
                  </span>
                </div>

                {/* Topic Title */}
                <div>
                  <h3 className="text-lg font-bold text-slate-900 group-hover:text-blue-600 transition-colors leading-snug">
                    {topic.title}
                  </h3>
                  <div className="text-[11px] font-mono text-slate-400 mt-0.5">
                    {topic.officialScope}
                  </div>
                </div>

                {/* Competency Description */}
                <p className="text-xs text-slate-600 leading-relaxed">
                  {topic.competencyDesc}
                </p>

                {/* Key Theory Bullet Points */}
                <div className="bg-slate-50/70 border border-slate-200/70 rounded-2xl p-3.5 space-y-1.5">
                  <div className="text-[10px] font-mono uppercase tracking-wider font-extrabold text-slate-500">
                    Poin Kunci Materi
                  </div>
                  <ul className="space-y-1 text-xs text-slate-700">
                    {topic.theoryPoints.map((point, idx) => (
                      <li key={idx} className="flex items-start gap-2 leading-relaxed">
                        <span className="w-1.5 h-1.5 rounded-full bg-slate-400 shrink-0 mt-1.5" />
                        <span>{point}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                {/* Tactical Speed Hack */}
                <div className="p-3 rounded-xl bg-blue-50/60 border border-blue-200/70 text-xs text-blue-950 leading-relaxed">
                  <div className="font-bold flex items-center gap-1.5 text-blue-900 text-[11px] font-mono uppercase mb-0.5">
                    <Zap className="w-3.5 h-3.5 fill-current text-blue-600" />
                    <span>Speed Hack / Trik Kilat</span>
                  </div>
                  <div>{topic.speedHack}</div>
                </div>
              </div>

              {/* Bottom Action: Practice Button */}
              <div className="pt-3 border-t border-slate-100 flex items-center justify-between gap-3 flex-wrap">
                <span className="text-[11px] text-slate-400 font-mono">
                  {topic.matchingSubCategories.length} Sub-kategori Terhubung
                </span>

                <div className="flex items-center gap-2">
                  {savedSessions[topic.id] && savedSessions[topic.id].currentIndex > 0 && (
                    <button
                      onClick={() => handleLaunchDrill(topic, true)}
                      title="Ulangi topik ini dari soal #1"
                      className="p-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-600 border border-slate-200 active:scale-[0.96] transition-all cursor-pointer"
                    >
                      <RotateCcw className="w-3.5 h-3.5" />
                    </button>
                  )}
                  <button
                    onClick={() => handleLaunchDrill(topic)}
                    className="px-4 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold flex items-center gap-1.5 shadow-xs active:scale-[0.96] transition-all cursor-pointer"
                  >
                    <Target className="w-3.5 h-3.5" />
                    <span>
                      {savedSessions[topic.id] && savedSessions[topic.id].currentIndex > 0
                        ? `Lanjutkan (#${(savedSessions[topic.id].currentIndex % Math.max(1, count)) + 1}/${count})`
                        : `Latihan Soal Kisi-Kisi Ini (${count})`}
                    </span>
                  </button>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {filteredTopics.length === 0 && (
        <div className="bg-white border border-slate-200/90 rounded-3xl p-12 text-center max-w-md mx-auto space-y-3">
          <BookOpen className="w-10 h-10 text-slate-400 mx-auto stroke-[1.8]" />
          <h3 className="font-bold text-slate-900 text-base">Tidak ada kisi-kisi yang cocok</h3>
          <p className="text-xs text-slate-500">Coba gunakan kata kunci pencarian yang berbeda atau pilih pilar materi lain.</p>
          <button
            onClick={() => { setSearchQuery(''); setSelectedPillar('ALL'); }}
            className="px-4 py-2 rounded-xl bg-slate-100 text-slate-700 text-xs font-bold hover:bg-slate-200 active:scale-[0.96] transition-transform cursor-pointer"
          >
            Tampilkan Semua Kisi-Kisi
          </button>
        </div>
      )}
    </div>
  );
};
