import React from 'react';

const SUPERSCRIPT_MAP: Record<string, string> = {
  '⁰': '0',
  '¹': '1',
  '²': '2',
  '³': '3',
  '⁴': '4',
  '⁵': '5',
  '⁶': '6',
  '⁷': '7',
  '⁸': '8',
  '⁹': '9',
  '⁺': '+',
  '⁻': '-',
  'ᵐ': 'm',
  'ⁿ': 'n',
  'ᵃ': 'a',
  'ᵇ': 'b',
  'ᶜ': 'c',
  'ˣ': 'x',
  'ʸ': 'y',
};

function renderSuperscripts(text: string, keyPrefix: string): React.ReactNode {
  const supRegex = /([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ᵐⁿᵃᵇᶜˣʸ]+)/g;
  const out: React.ReactNode[] = [];
  let last = 0;
  let m: RegExpExecArray | null;
  let i = 0;

  while ((m = supRegex.exec(text)) !== null) {
    if (m.index > last) {
      out.push(text.slice(last, m.index));
    }
    const normalized = m[1]
      .split('')
      .map(ch => SUPERSCRIPT_MAP[ch] ?? ch)
      .join('');
    out.push(
      <sup key={`${keyPrefix}-sup-${i++}`} className="text-[0.72em] font-semibold leading-none align-super ml-[0.5px]">
        {normalized}
      </sup>
    );
    last = supRegex.lastIndex;
  }

  if (last < text.length) {
    out.push(text.slice(last));
  }
  return out.length > 0 ? out : text;
}

/**
 * Safely renders inline *italic* spans (used for EYD V foreign-term italics)
 * and elevated <sup> exponents without using dangerouslySetInnerHTML
 * and without affecting math like `2 * 3`.
 */
export function renderFormattedText(text?: string): React.ReactNode {
  if (!text) return null;
  const parts: React.ReactNode[] = [];
  const regex = /\*([A-Za-zÀ-ÿ][^*\n]*?[A-Za-zÀ-ÿ0-9.)])\*/g;
  let lastIndex = 0;
  let match: RegExpExecArray | null;
  let key = 0;

  while ((match = regex.exec(text)) !== null) {
    if (match.index > lastIndex) {
      parts.push(renderSuperscripts(text.slice(lastIndex, match.index), `seg-${key}`));
    }
    parts.push(
      <em key={`em-${key++}`} className="italic">
        {renderSuperscripts(match[1], `em-${key}`)}
      </em>
    );
    lastIndex = regex.lastIndex;
  }

  if (lastIndex < text.length) {
    parts.push(renderSuperscripts(text.slice(lastIndex), `tail-${key}`));
  }

  return parts.length > 0 ? parts : renderSuperscripts(text, 'root');
}

/**
 * Formats academic & regulatory explanations into clean, multi-line readable blocks
 * instead of a single wall-of-text line, while preserving *italic* formatting.
 */
export function renderFormattedExplanation(text?: string): React.ReactNode {
  if (!text) return null;

  // Clean stray leading punctuation from PDF imports (e.g. ". Penyebaran Pembahasan: ...")
  let cleaned = text.trim().replace(/^\.\s+/, '');

  // Insert line breaks before bullets, equation labels, math step keywords, and structural markers
  cleaned = cleaned
    .replace(/\s*•\s*/g, '\n• ')
    .replace(/(\.{2,3}\s*\([ivx\d]+\))\s+/gi, '$1\n')
    .replace(
      /\s+(Kunci Jawaban:|Skor Tertinggi(?:\s*\(\d+\))?:|Pembahasan:|Kesimpulan:|Analisis:|Misal:|Diketahui:|Ditanya:|Jawab:|Substitusi\b|Eliminasi\b|Jadi\b|Maka\b|Sehingga\b|Diperoleh\b)/gi,
      '\n$1'
    )
    .replace(/\s+(Pilihan Skor \d+|Skor \d\s*:|Baris \d\s*:|Dari \(\d\)\s*:)/gi, '\n$1')
    .replace(/(\s*=\s*(?:Rp\s*)?[\d.,]+(?:%|\s*[a-zA-Z])?)\s+(?=[^\n=]{1,28}=)/g, '$1\n');

  // Split into raw lines, then break any remaining long single-line blocks (> 150 chars) at sentence boundaries
  const rawLines = cleaned.split(/\n+/).map(l => l.trim()).filter(Boolean);
  const lines: string[] = [];

  for (const line of rawLines) {
    if (line.length > 150 && !/^[-•\d]/.test(line)) {
      // Split after sentence-ending period followed by space + capital letter, avoiding common abbreviations (No., UU., dll., s.d., Hlm.)
      const sentences = line.split(/(?<!\b(?:No|Hlm|UU|PP|Pasal|Ayat|dll|dsb|dkk|s\.d|a\.n|Rp|\d))\.\s+(?=[A-Z])/);
      if (sentences.length > 1) {
        sentences.forEach((s, idx) => {
          const trimmed = s.trim();
          if (!trimmed) return;
          lines.push(idx < sentences.length - 1 && !/[.!?]$/.test(trimmed) ? `${trimmed}.` : trimmed);
        });
        continue;
      }
    }
    lines.push(line);
  }

  return (
    <div className="space-y-2">
      {lines.map((line, idx) => {
        const isAnswerKey = /^(Kunci Jawaban:|Skor Tertinggi)/i.test(line);
        const isBullet = /^([-•]|\d+[.)])\s+/.test(line);

        if (isAnswerKey) {
          return (
            <div
              key={`exp-key-${idx}`}
              className="mt-2 pt-2 border-t border-slate-200/70 font-semibold text-slate-800"
            >
              {renderFormattedText(line)}
            </div>
          );
        }

        if (isBullet) {
          return (
            <div key={`exp-b-${idx}`} className="pl-3 border-l-2 border-slate-200 text-slate-700">
              {renderFormattedText(line)}
            </div>
          );
        }

        return (
          <p key={`exp-p-${idx}`} className="leading-relaxed">
            {renderFormattedText(line)}
          </p>
        );
      })}
    </div>
  );
}

/**
 * Formats question prompts so inline numbered lists (1) ..., (1) ..., • ...),
 * premises, and trailing question sentences render on clean separate lines.
 */
export function renderFormattedQuestion(text?: string): React.ReactNode {
  if (!text) return null;

  let formatted = text
    .trim()
    .replace(/\s*•\s*/g, '\n• ')
    .replace(/(?<=[:;.!?a-zA-Z0-9])\s+-\s+(?=[A-Z][a-z])/g, '\n- ')
    .replace(/\s+(\d+\)\s+)/g, '\n$1')
    .replace(/\s+(\(\d+\)\s+(?!dan\b|atau\b|berikut\b|saja\b|cukup\b|tidak\b|yang\b|pada\b))/gi, '\n$1')
    .replace(/\s+(Premis \d+\s*:|Baris \d+\s*:|Baris Atas\s*:|Baris Bawah\s*:)/gi, '\n$1');

  // If a numbered/bulleted list item is immediately followed by a trailing question sentence, break before the question
  const lines = formatted.split(/\n+/).map(l => l.trim()).filter(Boolean);
  const finalLines: string[] = [];

  for (const line of lines) {
    if (/^(\d+\)|\(\d+\)|[-•])\s+/.test(line)) {
      const m = line.match(
        /^(.+?)\s+((?:Tata urutan|Urutan yang|Manakah|Berdasarkan|Dari (?:unsur|pernyataan|data|kalimat)|Pernyataan yang|Kesimpulan yang|Penulisan|Yang (?:termasuk|merupakan|benar|tepat)|Berapakah|Siapakah|Apakah)\b[\s\S]*)$/
      );
      if (m) {
        finalLines.push(m[1].trim());
        finalLines.push(m[2].trim());
        continue;
      }
    }
    finalLines.push(line);
  }

  // Group consecutive pipe-delimited rows into real HTML tables
  const blocks: Array<{ type: 'table'; rows: string[][] } | { type: 'line'; text: string }> = [];
  for (const line of finalLines) {
    if (line.includes('|')) {
      const cells = line.split('|').map(c => c.trim());
      if (cells.length >= 2) {
        const last = blocks[blocks.length - 1];
        if (last && last.type === 'table') {
          last.rows.push(cells);
        } else {
          blocks.push({ type: 'table', rows: [cells] });
        }
        continue;
      }
    }
    blocks.push({ type: 'line', text: line });
  }

  return (
    <div className="space-y-2.5">
      {blocks.map((block, idx) => {
        if (block.type === 'table') {
          if (block.rows.length >= 2) {
            const [header, ...body] = block.rows;
            return (
              <div key={`q-tbl-${idx}`} className="overflow-x-auto my-2">
                <table className="w-full max-w-md border-collapse text-xs sm:text-sm font-mono bg-slate-50 rounded-xl overflow-hidden border border-slate-200">
                  <thead>
                    <tr className="bg-slate-900 text-white">
                      {header.map((cell, ci) => (
                        <th key={ci} className="px-3 py-2 text-center font-bold border border-slate-700">
                          {renderFormattedText(cell)}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {body.map((row, ri) => (
                      <tr key={ri} className={ri % 2 === 0 ? 'bg-white' : 'bg-slate-50/80'}>
                        {row.map((cell, ci) => (
                          <td
                            key={ci}
                            className={`px-3 py-2 text-center border border-slate-200 ${
                              cell === 'X' || cell === '?' ? 'font-black text-blue-700 bg-blue-50' : 'text-slate-800 font-semibold'
                            }`}
                          >
                            {renderFormattedText(cell)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            );
          }
          return (
            <p key={`q-tbl1-${idx}`} className="leading-relaxed font-mono text-sm">
              {renderFormattedText(block.rows[0].join(' | '))}
            </p>
          );
        }

        const line = block.text;
        const isListItem = /^(\d+\)|\(\d+\)|[-•])\s+/.test(line);
        if (isListItem) {
          return (
            <div key={`q-li-${idx}`} className="pl-3 border-l-2 border-slate-200 text-slate-800">
              {renderFormattedText(line)}
            </div>
          );
        }
        return (
          <p key={`q-p-${idx}`} className="leading-relaxed">
            {renderFormattedText(line)}
          </p>
        );
      })}
    </div>
  );
}
