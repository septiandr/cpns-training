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
      <div>
        <strong className="text-amber-900 font-mono block mb-1.5 uppercase tracking-wide">
          🎯 Bedah Kata Kunci Soal ({question.category} • {question.subCategory}):
        </strong>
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
        <div className="space-y-1.5">
          {orderedKeys.map(opt => {
            const isChosen = selectedOption === opt;
            const score = isTkp ? (question.optionScores?.[opt] ?? 1) : null;
            const isCorrectTwk = !isTkp && question.correctOption === opt;

            const badge = isTkp
              ? TKP_SCORE_BADGE[score ?? 1] || TKP_SCORE_BADGE[1]
              : isCorrectTwk
              ? { label: 'Kunci Benar (+5)', style: 'bg-emerald-100 text-emerald-800 border-emerald-300' }
              : isChosen
              ? { label: 'Pilihan Kamu (Salah)', style: 'bg-rose-100 text-rose-800 border-rose-300' }
              : { label: 'Pengecoh', style: 'bg-slate-100 text-slate-600 border-slate-200' };

            return (
              <div
                key={opt}
                className={`p-2.5 rounded-lg border bg-white/90 flex flex-col sm:flex-row sm:items-center justify-between gap-2 ${
                  (isTkp && score === 5) || isCorrectTwk
                    ? 'border-emerald-300'
                    : isChosen
                    ? 'border-amber-400'
                    : 'border-slate-200/90'
                }`}
              >
                <div className="flex items-start gap-2 flex-1">
                  <span className="font-mono font-black text-slate-900 shrink-0">{opt}.</span>
                  <span className="text-slate-700 leading-snug">{renderFormattedText(question.options[opt])}</span>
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
            );
          })}
        </div>
      </div>
    </div>
  );
};
