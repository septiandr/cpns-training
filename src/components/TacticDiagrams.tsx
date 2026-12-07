import React from 'react';
import { Category } from '../types/quiz';

/**
 * Decision flowchart shown at the top of each category in Arsenal Taktik.
 */
export const CategoryFlowchart: React.FC<{ category: Category }> = ({ category }) => {
  if (category === 'TIU') {
    return (
      <div className="bg-white border border-slate-200/90 rounded-3xl p-5 md:p-6 shadow-sm space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-xs font-mono font-extrabold uppercase tracking-wider text-blue-700">
            Flowchart Eksekusi Cepat TIU (&lt; 30 Detik)
          </span>
          <span className="text-[11px] font-mono text-slate-500">Scan Pola → Kunci Rumus</span>
        </div>
        <svg viewBox="0 0 820 210" className="w-full h-auto">
          <defs>
            <marker id="arr-b" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
              <path d="M0,0 L0,6 L7,3 z" fill="#2563eb" />
            </marker>
          </defs>
          {/* Root */}
          <rect x="310" y="8" width="200" height="38" rx="10" fill="#0f172a" />
          <text x="410" y="31" textAnchor="middle" fill="#ffffff" fontSize="13" fontWeight="700">
            Baca Soal TIU (3 Detik)
          </text>

          {/* Branches */}
          <path d="M 350 46 L 85 88" stroke="#2563eb" strokeWidth="2" markerEnd="url(#arr-b)" />
          <path d="M 380 46 L 250 88" stroke="#2563eb" strokeWidth="2" markerEnd="url(#arr-b)" />
          <path d="M 410 46 L 410 88" stroke="#2563eb" strokeWidth="2" markerEnd="url(#arr-b)" />
          <path d="M 440 46 L 570 88" stroke="#2563eb" strokeWidth="2" markerEnd="url(#arr-b)" />
          <path d="M 470 46 L 735 88" stroke="#2563eb" strokeWidth="2" markerEnd="url(#arr-b)" />

          {/* Node 1 */}
          <rect x="10" y="92" width="150" height="44" rx="8" fill="#eff6ff" stroke="#3b82f6" strokeWidth="1.5" />
          <text x="85" y="111" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="700">Akar / Kuadrat</text>
          <text x="85" y="127" textAnchor="middle" fill="#475569" fontSize="10">√(a...) / a²−b²</text>
          <line x1="85" y1="136" x2="85" y2="156" stroke="#2563eb" strokeWidth="1.8" markerEnd="url(#arr-b)" />
          <rect x="10" y="160" width="150" height="40" rx="8" fill="#ecfdf5" stroke="#10b981" strokeWidth="1.5" />
          <text x="85" y="177" textAnchor="middle" fill="#065f46" fontSize="10.5" fontWeight="700">Faktor n(n+1)</text>
          <text x="85" y="192" textAnchor="middle" fill="#047857" fontSize="10">(a+b)(a−b) / Cek Satuan</text>

          {/* Node 2 */}
          <rect x="175" y="92" width="150" height="44" rx="8" fill="#eff6ff" stroke="#3b82f6" strokeWidth="1.5" />
          <text x="250" y="111" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="700">Persen / Rasio</text>
          <text x="250" y="127" textAnchor="middle" fill="#475569" fontSize="10">Diskon / Rata-rata</text>
          <line x1="250" y1="136" x2="250" y2="156" stroke="#2563eb" strokeWidth="1.8" markerEnd="url(#arr-b)" />
          <rect x="175" y="160" width="150" height="40" rx="8" fill="#ecfdf5" stroke="#10b981" strokeWidth="1.5" />
          <text x="250" y="177" textAnchor="middle" fill="#065f46" fontSize="10.5" fontWeight="700">Tukar a%×b = b%×a</text>
          <text x="250" y="192" textAnchor="middle" fill="#047857" fontSize="10">Silang Alligation</text>

          {/* Node 3 */}
          <rect x="335" y="92" width="150" height="44" rx="8" fill="#eff6ff" stroke="#3b82f6" strokeWidth="1.5" />
          <text x="410" y="111" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="700">Cerita / Proyek</text>
          <text x="410" y="127" textAnchor="middle" fill="#475569" fontSize="10">Pekerja / Kecepatan</text>
          <line x1="410" y1="136" x2="410" y2="156" stroke="#2563eb" strokeWidth="1.8" markerEnd="url(#arr-b)" />
          <rect x="335" y="160" width="150" height="40" rx="8" fill="#ecfdf5" stroke="#10b981" strokeWidth="1.5" />
          <text x="410" y="177" textAnchor="middle" fill="#065f46" fontSize="10.5" fontWeight="700">(P×Libur) ÷ Sisa</text>
          <text x="410" y="192" textAnchor="middle" fill="#047857" fontSize="10">2V₁V₂ ÷ (V₁+V₂)</text>

          {/* Node 4 */}
          <rect x="495" y="92" width="150" height="44" rx="8" fill="#eff6ff" stroke="#3b82f6" strokeWidth="1.5" />
          <text x="570" y="111" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="700">Verbal / Logika</text>
          <text x="570" y="127" textAnchor="middle" fill="#475569" fontSize="10">Silogisme / Analitis</text>
          <line x1="570" y1="136" x2="570" y2="156" stroke="#2563eb" strokeWidth="1.8" markerEnd="url(#arr-b)" />
          <rect x="495" y="160" width="150" height="40" rx="8" fill="#ecfdf5" stroke="#10b981" strokeWidth="1.5" />
          <text x="570" y="177" textAnchor="middle" fill="#065f46" fontSize="10.5" fontWeight="700">Coret Kata Tengah</text>
          <text x="570" y="192" textAnchor="middle" fill="#047857" fontSize="10">~Q → ~P | Slot Posisi</text>

          {/* Node 5 */}
          <rect x="660" y="92" width="150" height="44" rx="8" fill="#eff6ff" stroke="#3b82f6" strokeWidth="1.5" />
          <text x="735" y="111" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="700">Figural / Matriks</text>
          <text x="735" y="127" textAnchor="middle" fill="#475569" fontSize="10">Serial / Analogi / 3×3</text>
          <line x1="735" y1="136" x2="735" y2="156" stroke="#2563eb" strokeWidth="1.8" markerEnd="url(#arr-b)" />
          <rect x="660" y="160" width="150" height="40" rx="8" fill="#ecfdf5" stroke="#10b981" strokeWidth="1.5" />
          <text x="735" y="177" textAnchor="middle" fill="#065f46" fontSize="10.5" fontWeight="700">Lacak 1 Elemen</text>
          <text x="735" y="192" textAnchor="middle" fill="#047857" fontSize="10">Rotasi / XOR / Sudoku</text>
        </svg>
      </div>
    );
  }

  if (category === 'TWK') {
    return (
      <div className="bg-white border border-slate-200/90 rounded-3xl p-5 md:p-6 shadow-sm space-y-3">
        <span className="text-xs font-mono font-extrabold uppercase tracking-wider text-blue-700 block">
          Flowchart Eliminasi Cepat TWK (Anti Jebakan Moral Semu)
        </span>
        <svg viewBox="0 0 800 185" className="w-full h-auto">
          <defs>
            <marker id="arr-twk" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
              <path d="M0,0 L0,6 L7,3 z" fill="#2563eb" />
            </marker>
          </defs>
          <rect x="275" y="6" width="250" height="36" rx="10" fill="#0f172a" />
          <text x="400" y="28" textAnchor="middle" fill="#fff" fontSize="12.5" fontWeight="700">
            Baca Kalimat Pertanyaan Terakhir Dulu!
          </text>
          <path d="M 320 42 L 105 78" stroke="#2563eb" strokeWidth="2" markerEnd="url(#arr-twk)" />
          <path d="M 375 42 L 300 78" stroke="#2563eb" strokeWidth="2" markerEnd="url(#arr-twk)" />
          <path d="M 425 42 L 495 78" stroke="#2563eb" strokeWidth="2" markerEnd="url(#arr-twk)" />
          <path d="M 480 42 L 695 78" stroke="#2563eb" strokeWidth="2" markerEnd="url(#arr-twk)" />

          {[
            { x: 15, t: 'Nasionalisme vs Bela', b1: 'Persatuan = Nasionalisme', b2: 'Ancaman/Rela = Bela Negara' },
            { x: 210, t: 'Integritas & Etika', b1: 'Tolak kompromi keluarga', b2: 'Utamakan SOP & Transparan' },
            { x: 405, t: 'Pancasila & UUD 45', b1: '1:Iman 2:HAM 3:Persatuan', b2: '4:Musyawarah 5:Pemerataan' },
            { x: 600, t: 'Bahasa (EYD V)', b1: 'Coret: Bagi/Agar supaya', b2: 'Cek Baku & Huruf Miring' },
          ].map((box, idx) => (
            <g key={idx}>
              <rect x={box.x} y="82" width="180" height="92" rx="10" fill="#f8fafc" stroke="#cbd5e1" strokeWidth="1.5" />
              <rect x={box.x} y="82" width="180" height="28" rx="10" fill="#eff6ff" />
              <text x={box.x + 90} y="100" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="700">{box.t}</text>
              <text x={box.x + 90} y="128" textAnchor="middle" fill="#065f46" fontSize="10.5" fontWeight="600">{box.b1}</text>
              <text x={box.x + 90} y="152" textAnchor="middle" fill="#334155" fontSize="10">{box.b2}</text>
            </g>
          ))}
        </svg>
      </div>
    );
  }

  if (category === 'TKP') {
    return (
      <div className="bg-white border border-slate-200/90 rounded-3xl p-5 md:p-6 shadow-sm space-y-3">
        <span className="text-xs font-mono font-extrabold uppercase tracking-wider text-blue-700 block">
          Flowchart Bidik Skor 5 TKP (Eliminasi 3 Opsi dalam 5 Detik)
        </span>
        <svg viewBox="0 0 800 155" className="w-full h-auto">
          <defs>
            <marker id="arr-tkp" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
              <path d="M0,0 L0,6 L7,3 z" fill="#2563eb" />
            </marker>
          </defs>
          <rect x="10" y="32" width="165" height="72" rx="12" fill="#0f172a" />
          <text x="92" y="60" textAnchor="middle" fill="#fff" fontSize="12" fontWeight="700">1. Cek Aspek Soal</text>
          <text x="92" y="80" textAnchor="middle" fill="#94a3b8" fontSize="10">Pelayanan / TIK / Jejaring</text>

          <line x1="175" y1="68" x2="215" y2="68" stroke="#2563eb" strokeWidth="2.2" markerEnd="url(#arr-tkp)" />

          <rect x="220" y="22" width="180" height="92" rx="12" fill="#fff1f2" stroke="#f43f5e" strokeWidth="1.5" />
          <text x="310" y="46" textAnchor="middle" fill="#9f1239" fontSize="11.5" fontWeight="700">2. Coret Skor 1–2</text>
          <text x="310" y="66" textAnchor="middle" fill="#881337" fontSize="10">✕ Pasif / Lempar tugas</text>
          <text x="310" y="83" textAnchor="middle" fill="#881337" fontSize="10">✕ Emosional / Tutupi salah</text>
          <text x="310" y="100" textAnchor="middle" fill="#881337" fontSize="10">✕ Langgar SOP demi cepat</text>

          <line x1="400" y1="68" x2="440" y2="68" stroke="#2563eb" strokeWidth="2.2" markerEnd="url(#arr-tkp)" />

          <rect x="445" y="22" width="160" height="92" rx="12" fill="#eff6ff" stroke="#3b82f6" strokeWidth="1.5" />
          <text x="525" y="46" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="700">3. Bandingkan 4 vs 5</text>
          <text x="525" y="68" textAnchor="middle" fill="#1e40af" fontSize="10">Skor 4: Baik tapi pasif</text>
          <text x="525" y="86" textAnchor="middle" fill="#1e40af" fontSize="10">atau cuma menunda</text>

          <line x1="605" y1="68" x2="640" y2="68" stroke="#2563eb" strokeWidth="2.2" markerEnd="url(#arr-tkp)" />

          <rect x="645" y="22" width="145" height="92" rx="12" fill="#ecfdf5" stroke="#10b981" strokeWidth="2" />
          <text x="717" y="46" textAnchor="middle" fill="#065f46" fontSize="12" fontWeight="800">★ Pilih Skor 5</text>
          <text x="717" y="67" textAnchor="middle" fill="#047857" fontSize="10">✓ Aktif & Solutif</text>
          <text x="717" y="84" textAnchor="middle" fill="#047857" fontSize="10">✓ Kolaboratif & Jujur</text>
          <text x="717" y="101" textAnchor="middle" fill="#047857" fontSize="10">✓ Taat Aturan & Aman</text>
        </svg>
      </div>
    );
  }

  return (
    <div className="bg-white border border-slate-200/90 rounded-3xl p-5 md:p-6 shadow-sm space-y-3">
      <span className="text-xs font-mono font-extrabold uppercase tracking-wider text-blue-700 block">
        Peta Konsep Cepat SKB TI / Prakom
      </span>
      <svg viewBox="0 0 800 125" className="w-full h-auto">
        {[
          { x: 10, t: 'Jaringan CIDR', d: 'Host = 2^(32−N) − 2' },
          { x: 208, t: 'Basis Data SQL', d: '1NF Atomik • 2NF/3NF' },
          { x: 406, t: 'Keamanan & OWASP', d: 'CIA Triad • Param Query' },
          { x: 604, t: 'SPBE & UU PDP', d: 'Perpres 95/2018 • 27/2022' },
        ].map((b, i) => (
          <g key={i}>
            <rect x={b.x} y="15" width="186" height="90" rx="12" fill="#f8fafc" stroke="#cbd5e1" strokeWidth="1.5" />
            <rect x={b.x} y="15" width="186" height="34" rx="12" fill="#0f172a" />
            <text x={b.x + 93} y="37" textAnchor="middle" fill="#fff" fontSize="11.5" fontWeight="700">{b.t}</text>
            <text x={b.x + 93} y="75" textAnchor="middle" fill="#2563eb" fontSize="11.5" fontWeight="700">{b.d}</text>
          </g>
        ))}
      </svg>
    </div>
  );
};

/**
 * Contextual inline visual diagram for individual tactic cards.
 */
export const TacticInlineDiagram: React.FC<{ name: string }> = ({ name }) => {
  const low = name.toLowerCase();

  // 1. Akar Perkalian Tak Hingga
  if (low.includes('akar perkalian')) {
    return (
      <svg viewBox="0 0 560 76" className="w-full max-w-xl h-auto mx-auto">
        <rect x="6" y="14" width="210" height="46" rx="10" fill="#f8fafc" stroke="#cbd5e1" strokeWidth="1.5" />
        <text x="111" y="42" textAnchor="middle" fill="#0f172a" fontSize="14" fontWeight="700">√( a √( a √( a ... )))</text>
        <path d="M 224 37 L 282 37" stroke="#2563eb" strokeWidth="2.5" />
        <polygon points="282,32 292,37 282,42" fill="#2563eb" />
        <text x="255" y="28" textAnchor="middle" fill="#2563eb" fontSize="10" fontWeight="700">1 Detik</text>
        <rect x="298" y="14" width="250" height="46" rx="10" fill="#ecfdf5" stroke="#10b981" strokeWidth="1.5" />
        <text x="423" y="42" textAnchor="middle" fill="#065f46" fontSize="14" fontWeight="800">Hasil Langsung = a</text>
      </svg>
    );
  }

  // 2. Akar Penjumlahan & Pengurangan
  if (low.includes('akar penjumlahan')) {
    return (
      <svg viewBox="0 0 580 118" className="w-full max-w-xl h-auto mx-auto">
        <rect x="10" y="34" width="150" height="48" rx="10" fill="#0f172a" />
        <text x="85" y="55" textAnchor="middle" fill="#fff" fontSize="12" fontWeight="700">Faktorkan Angka</text>
        <text x="85" y="72" textAnchor="middle" fill="#93c5fd" fontSize="11">a = n × (n + 1)</text>
        <path d="M 164 46 L 235 28" stroke="#10b981" strokeWidth="2" />
        <path d="M 164 70 L 235 88" stroke="#f43f5e" strokeWidth="2" />
        <rect x="240" y="8" width="325" height="42" rx="10" fill="#ecfdf5" stroke="#10b981" strokeWidth="1.5" />
        <text x="402" y="34" textAnchor="middle" fill="#065f46" fontSize="12" fontWeight="700">Tanda (+) → Ambil Faktor BESAR (n + 1)</text>
        <rect x="240" y="68" width="325" height="42" rx="10" fill="#fff1f2" stroke="#f43f5e" strokeWidth="1.5" />
        <text x="402" y="94" textAnchor="middle" fill="#9f1239" fontSize="12" fontWeight="700">Tanda (−) → Ambil Faktor KECIL (n)</text>
      </svg>
    );
  }

  // 3. Diskon Berganda
  if (low.includes('diskon')) {
    return (
      <svg viewBox="0 0 580 95" className="w-full max-w-xl h-auto mx-auto">
        <rect x="10" y="12" width="160" height="36" rx="8" fill="#eff6ff" stroke="#3b82f6" />
        <text x="90" y="34" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="700">Harga Awal 100%</text>
        <text x="184" y="35" textAnchor="middle" fill="#475569" fontSize="14" fontWeight="700">→</text>
        <rect x="200" y="12" width="160" height="36" rx="8" fill="#fff1f2" stroke="#f43f5e" />
        <text x="280" y="34" textAnchor="middle" fill="#9f1239" fontSize="11.5" fontWeight="700">− (d₁ + d₂ − d₁d₂/100)%</text>
        <text x="374" y="35" textAnchor="middle" fill="#475569" fontSize="14" fontWeight="700">→</text>
        <rect x="390" y="12" width="180" height="36" rx="8" fill="#ecfdf5" stroke="#10b981" />
        <text x="480" y="34" textAnchor="middle" fill="#065f46" fontSize="11.5" fontWeight="700">Bayar = (100 − Total)%</text>
        <text x="290" y="75" textAnchor="middle" fill="#b91c1c" fontSize="11" fontWeight="600">⚠ Jebakan: Diskon 40% + 20% BUKAN 60%, melainkan 52% (Bayar 48%)</text>
      </svg>
    );
  }

  // 4. Alligation / Silang
  if (low.includes('alligation') || low.includes('rata-rata gabungan')) {
    return (
      <svg viewBox="0 0 520 130" className="w-full max-w-lg h-auto mx-auto">
        <rect x="20" y="8" width="110" height="34" rx="8" fill="#eff6ff" stroke="#3b82f6" />
        <text x="75" y="29" textAnchor="middle" fill="#1e3a8a" fontSize="12" fontWeight="700">Kelas A (x̄A)</text>
        <rect x="390" y="8" width="110" height="34" rx="8" fill="#eff6ff" stroke="#3b82f6" />
        <text x="445" y="29" textAnchor="middle" fill="#1e3a8a" fontSize="12" fontWeight="700">Kelas B (x̄B)</text>

        <rect x="195" y="48" width="130" height="34" rx="8" fill="#0f172a" />
        <text x="260" y="69" textAnchor="middle" fill="#fff" fontSize="12" fontWeight="700">Gabungan (x̄G)</text>

        <line x1="130" y1="36" x2="195" y2="56" stroke="#2563eb" strokeWidth="2" />
        <line x1="390" y1="36" x2="325" y2="56" stroke="#2563eb" strokeWidth="2" />
        <line x1="195" y1="74" x2="130" y2="96" stroke="#10b981" strokeWidth="2" />
        <line x1="325" y1="74" x2="390" y2="96" stroke="#10b981" strokeWidth="2" />

        <rect x="20" y="90" width="130" height="32" rx="8" fill="#ecfdf5" stroke="#10b981" />
        <text x="85" y="110" textAnchor="middle" fill="#065f46" fontSize="11.5" fontWeight="700">Porsi A = |x̄G − x̄B|</text>
        <rect x="370" y="90" width="130" height="32" rx="8" fill="#ecfdf5" stroke="#10b981" />
        <text x="435" y="110" textAnchor="middle" fill="#065f46" fontSize="11.5" fontWeight="700">Porsi B = |x̄A − x̄G|</text>
      </svg>
    );
  }

  // 5. Proyek Pekerja Terhenti
  if (low.includes('pekerja terhenti')) {
    return (
      <svg viewBox="0 0 580 100" className="w-full max-w-xl h-auto mx-auto">
        <rect x="10" y="15" width="150" height="36" rx="6" fill="#e2e8f0" stroke="#94a3b8" />
        <text x="85" y="37" textAnchor="middle" fill="#334155" fontSize="11" fontWeight="700">Sudah Dikerjakan</text>
        <rect x="165" y="15" width="150" height="36" rx="6" fill="#fff1f2" stroke="#f43f5e" />
        <text x="240" y="37" textAnchor="middle" fill="#9f1239" fontSize="11" fontWeight="700">Terhenti (Libur)</text>
        <rect x="320" y="15" width="250" height="36" rx="6" fill="#ecfdf5" stroke="#10b981" />
        <text x="445" y="37" textAnchor="middle" fill="#065f46" fontSize="11" fontWeight="700">Sisa Hari = Total − Jalan − Libur</text>
        <rect x="90" y="62" width="400" height="30" rx="8" fill="#eff6ff" stroke="#3b82f6" />
        <text x="290" y="81" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="800">
          Tambahan Pekerja = (Pekerja Awal × Hari Libur) ÷ Sisa Hari
        </text>
      </svg>
    );
  }

  // 6. Kecepatan
  if (low.includes('kecepatan') || low.includes('papasan') || low.includes('menyusul')) {
    return (
      <svg viewBox="0 0 580 95" className="w-full max-w-xl h-auto mx-auto">
        <rect x="10" y="12" width="175" height="70" rx="10" fill="#eff6ff" stroke="#3b82f6" />
        <text x="97" y="34" textAnchor="middle" fill="#1e3a8a" fontSize="11.5" fontWeight="700">Bolak-Balik</text>
        <text x="97" y="54" textAnchor="middle" fill="#0f172a" fontSize="11" fontWeight="700">2V₁V₂ ÷ (V₁ + V₂)</text>
        <text x="97" y="70" textAnchor="middle" fill="#b91c1c" fontSize="9.5">Bukan (V₁+V₂)/2</text>

        <rect x="202" y="12" width="175" height="70" rx="10" fill="#ecfdf5" stroke="#10b981" />
        <text x="289" y="34" textAnchor="middle" fill="#065f46" fontSize="11.5" fontWeight="700">Berpapasan (→ ←)</text>
        <text x="289" y="54" textAnchor="middle" fill="#0f172a" fontSize="11" fontWeight="700">t = Jarak ÷ (V₁ + V₂)</text>
        <text x="289" y="70" textAnchor="middle" fill="#047857" fontSize="9.5">Kecepatan Dijumlah</text>

        <rect x="394" y="12" width="175" height="70" rx="10" fill="#fefce8" stroke="#eab308" />
        <text x="481" y="34" textAnchor="middle" fill="#854d0e" fontSize="11.5" fontWeight="700">Menyusul (→ →)</text>
        <text x="481" y="54" textAnchor="middle" fill="#0f172a" fontSize="11" fontWeight="700">t = ΔJarak ÷ (V₂ − V₁)</text>
        <text x="481" y="70" textAnchor="middle" fill="#a16207" fontSize="9.5">Kecepatan Dikurang</text>
      </svg>
    );
  }

  return null;
};
