import React from 'react';
import { OptionKey, Question } from '../types/quiz';
import { renderFormattedText } from '../utils/formatText';

const TKP_SCORE_BADGE: Record<number, { label: string; style: string }> = {
  5: {
    label: 'Skor 5 • Paling Ideal',
    style: 'bg-emerald-100 text-emerald-800 border-emerald-300',
  },
  4: {
    label: 'Skor 4 • Baik (Belum Maksimal)',
    style: 'bg-blue-100 text-blue-800 border-blue-300',
  },
  3: {
    label: 'Skor 3 • Cukup / Moderat',
    style: 'bg-amber-100 text-amber-800 border-amber-300',
  },
  2: {
    label: 'Skor 2 • Lemah / Pasif',
    style: 'bg-orange-100 text-orange-800 border-orange-300',
  },
  1: {
    label: 'Skor 1 • Hindari',
    style: 'bg-rose-100 text-rose-800 border-rose-300',
  },
};

function extractKeywords(q: Question): string[] {
  const keywords: string[] = [];
  const text = q.question;
  const lower = text.toLowerCase();

  if (/\bkecuali\b|\bbukan\b|\byang salah\b|\btidak termasuk\b/i.test(lower)) {
    keywords.push('Kata Negatif: KECUALI / BUKAN (cari yang menyimpang)');
  }
  const pasalMatches = text.match(/\bPasal\s+\d+[A-Za-z]?(?:\s+ayat\s+\(?\d+\)?)?/gi);
  if (pasalMatches) {
    keywords.push(`Rujukan: ${Array.from(new Set(pasalMatches)).slice(0, 2).join(', ')}`);
  }
  const silaMatch = text.match(/\b[Ss]ila\s+(?:ke-?\s*)?\d+/);
  if (silaMatch) {
    keywords.push(`Fokus: ${silaMatch[0]}`);
  }
  const alineaMatch = text.match(/\balinea\s+(?:ke-?\s*)?(?:\d+|pertama|kedua|ketiga|keempat)/i);
  if (alineaMatch) {
    keywords.push(`Fokus: ${alineaMatch[0]}`);
  }

  const domainCues: Array<[RegExp, string]> = [
    [/\bfalsafah\b|\bideologi\b|\bpandangan hidup\b/i, 'Falsafah / Ideologi → Pancasila'],
    [/\bkonstitusi\b|\bhukum dasar\b|\blandasan konstitusional\b/i, 'Hukum Dasar Tertulis → UUD 1945'],
    [/\bbela negara\b|\bpengabdian\b|\bprofesi\b/i, 'Aksi & Pengabdian Profesi → Bela Negara'],
    [/\bnasionalisme\b|\bpersatuan\b|\bbhineka\b|\bbhinneka\b/i, 'Persatuan dalam Keberagaman'],
    [/\bpatriotism|\brela berkorban\b|\bpantang menyerah\b/i, 'Keberanian & Rela Berkorban → Patriotisme'],
    [/\bintegritas\b|\bkpk\b|\bkorupsi\b|\bkejujuran\b|\bsuap\b/i, '9 Nilai Integritas KPK'],
    [/\befektif\b|\bbaku\b|\bkbbi\b|\bpenulisan\b|\bejaan\b|\bimbu?han\b/i, 'Kaidah Bahasa Indonesia (EYD V & KBBI)'],
  ];

  domainCues.forEach(([re, label]) => {
    if (re.test(text) && !keywords.includes(label)) {
      keywords.push(label);
    }
  });

  if (q.category === 'TKP') {
    if (/\bpelanggan\b|\bmasyarakat\b|\btamu\b|\bpelayanan\b|\bpengaduan\b/i.test(lower)) {
      keywords.push('Konteks Layanan: Fokus pemulihan & kepuasan pihak dilayani');
    }
    if (/\brekan\b|\btim\b|\bkoordinator\b|\batasan\b|\bpimpinan\b|\bketua\b/i.test(lower)) {
      keywords.push('Konteks Tim: Padukan inisiatif solusi + koordinasi hierarki');
    }
    if (/\bteknologi\b|\bonline\b|\baplikasi\b|\bsistem\b|\bdigital\b|\bkomputer\b/i.test(lower)) {
      keywords.push('Konteks TIK: Proaktif belajar & gunakan teknologi dengan aman');
    }
    if (/\bteroris|\bradikal|\bmakar\b|\bdilarang pemerintah\b/i.test(lower)) {
      keywords.push('Konteks Anti-Radikalisme: Tolak tegas & laporkan ke pihak berwajib');
    }
  }

  if (keywords.length === 0) {
    keywords.push(`Fokus Sub-Materi: ${q.subCategory}`);
  }
  return keywords.slice(0, 4);
}

function getSmartOptionReason(q: Question, opt: OptionKey): string {
  const custom = q.optionAnalysis?.[opt];
  if (custom) return custom;

  const optText = q.options[opt] || '';
  const optLower = optText.toLowerCase();
  const qLower = q.question.toLowerCase();
  const isNegated = /\bkecuali\b|\bbukan\b|\byang salah\b|\btidak termasuk\b/i.test(qLower);

  if (q.category === 'TKP') {
    const score = q.optionScores?.[opt] ?? 1;
    if (score === 5) {
      return `Paling tepat (Skor 5): menunjukkan sikap paling proaktif, solutif, dan selaras dengan nilai ${q.subCategory}.`;
    }
    if (score === 4) {
      return `Sudah baik (Skor 4), namun masih kurang optimal dibanding opsi skor 5 (belum menyentuh solusi/koordinasi yang paling menyeluruh).`;
    }
    if (score === 3) {
      return `Cukup/moderat (Skor 3): niatnya baik tetapi masih pasif, setengah hati, atau kurang menyelesaikan akar masalah.`;
    }
    if (score === 2) {
      return `Lemah (Skor 2): cenderung menghindar, menunda, atau melimpahkan tanggung jawab tanpa solusi konkret.`;
    }
    return `Hindari (Skor 1): sikap pasif, egois, atau bertentangan langsung dengan etika pelayanan dan ${q.subCategory}.`;
  }

  // TWK per-option diagnostic
  const isCorrect = q.correctOption === opt;
  if (isCorrect) {
    if (isNegated) {
      return `Benar: opsi ini justru yang menyimpang/tidak sesuai dengan kriteria yang diminta soal (karena soal memakai kata KECUALI/BUKAN).`;
    }
    return `Benar: paling tepat menjawab kata kunci utama pada soal (${q.subCategory}).`;
  }

  if (isNegated) {
    return `Salah sebagai jawaban karena pernyataan ini justru termasuk sikap/unsur yang benar, padahal soal meminta pengecualian (KECUALI/BUKAN).`;
  }

  if (q.subCategory === 'Bahasa Indonesia') {
    if (/\bhaturkan\b|\bterimakasih\b|\bdi\s+(?:mana|dalam|atas)\b|\bagar supaya\b/i.test(optLower)) {
      return `Salah: mengandung kata tidak baku/tidak efektif atau penulisan yang melanggar EYD V / KBBI.`;
    }
    return `Salah: belum memenuhi kaidah keefektifan kalimat, ejaan EYD V, atau maksud pertanyaan teks.`;
  }

  if (/\bpasal\b|\bayat\b|\bsila\b|\balinea\b/i.test(qLower)) {
    return `Salah: bukan rujukan pasal/ayat/sila/alinea yang sesuai dengan isi pernyataan pada soal.`;
  }

  return `Salah: kurang tepat atau tidak langsung menjawab fokus kata kunci yang ditanyakan pada soal (${q.subCategory}).`;
}

interface QuestionOptionBreakdownProps {
  question: Question;
  selectedOption?: OptionKey;
}

export const QuestionOptionBreakdown: React.FC<QuestionOptionBreakdownProps> = ({
  question,
  selectedOption,
}) => {
  if (question.category !== 'TWK' && question.category !== 'TKP') {
    return null;
  }

  const isTkp = question.category === 'TKP';
  const keywords = extractKeywords(question);
  const optionKeys: OptionKey[] = ['A', 'B', 'C', 'D', 'E'];

  const orderedKeys = isTkp
    ? [...optionKeys].sort((a, b) => (question.optionScores?.[b] ?? 0) - (question.optionScores?.[a] ?? 0))
    : optionKeys;

  return (
    <div className="p-3.5 rounded-xl bg-amber-50/60 border border-amber-200/90 text-slate-800 space-y-3 text-xs">
      <div className="space-y-1.5">
        <strong className="text-amber-900 font-mono block uppercase tracking-wide">
          🎯 Bedah Kata Kunci Soal ({question.category} • {question.subCategory}):
        </strong>
        {question.keywordNote && (
          <div className="p-2.5 rounded-lg bg-white border border-amber-300 text-amber-950 font-medium leading-relaxed">
            <strong>Kata Kunci Terlewat:</strong> {question.keywordNote}
          </div>
        )}
        <div className="flex flex-wrap gap-1.5">
          {keywords.map((kw, i) => (
            <span
              key={i}
              className="px-2.5 py-1 rounded-lg bg-white border border-amber-200 text-amber-950 font-semibold text-[11px]"
            >
              {kw}
            </span>
          ))}
        </div>
      </div>

      <div className="pt-2 border-t border-amber-200/70 space-y-1.5">
        <strong className="text-slate-900 font-mono block uppercase tracking-wide">
          🔍 Bedah Tiap Pilihan (A–E):
        </strong>
        <div className="space-y-2">
          {orderedKeys.map(opt => {
            const isChosen = selectedOption === opt;
            const score = isTkp ? (question.optionScores?.[opt] ?? 1) : null;
            const isCorrectTwk = !isTkp && question.correctOption === opt;
            const reason = getSmartOptionReason(question, opt);

            const badge = isTkp
              ? TKP_SCORE_BADGE[score ?? 1] || TKP_SCORE_BADGE[1]
              : isCorrectTwk
              ? { label: 'Kunci Benar (+5)', style: 'bg-emerald-100 text-emerald-800 border-emerald-300' }
              : isChosen
              ? { label: 'Pilihan Kamu (Salah)', style: 'bg-rose-100 text-rose-800 border-rose-300' }
              : { label: 'Salah / Pengecoh', style: 'bg-slate-100 text-slate-600 border-slate-200' };

            return (
              <div
                key={opt}
                className={`p-2.5 rounded-lg border bg-white/95 space-y-1 ${
                  (isTkp && score === 5) || isCorrectTwk
                    ? 'border-emerald-300'
                    : isChosen
                    ? 'border-amber-400'
                    : 'border-slate-200/90'
                }`}
              >
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  <div className="flex items-start gap-2 flex-1">
                    <span className="font-mono font-black text-slate-900 shrink-0">{opt}.</span>
                    <span className="text-slate-800 font-semibold leading-snug">
                      {renderFormattedText(question.options[opt])}
                    </span>
                  </div>
                  <div className="flex items-center gap-1.5 shrink-0">
                    {isChosen && (
                      <span className="px-2 py-0.5 rounded bg-blue-600 text-white font-mono text-[10px] font-bold">
                        Dipilih
                      </span>
                    )}
                    <span className={`px-2 py-0.5 rounded border font-mono text-[10px] font-bold ${badge.style}`}>
                      {badge.label}
                    </span>
                  </div>
                </div>
                <p className="text-[11px] text-slate-600 pl-5 leading-relaxed">
                  → {reason}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
