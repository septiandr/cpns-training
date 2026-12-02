import React from 'react';

/**
 * Safely renders inline *italic* spans (used for EYD V foreign-term italics)
 * without using dangerouslySetInnerHTML and without affecting math like `2 * 3`.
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
      parts.push(text.slice(lastIndex, match.index));
    }
    parts.push(
      <em key={`em-${key++}`} className="italic">
        {match[1]}
      </em>
    );
    lastIndex = regex.lastIndex;
  }

  if (lastIndex < text.length) {
    parts.push(text.slice(lastIndex));
  }

  return parts.length > 0 ? parts : text;
}
