import React, { useMemo, useState } from 'react';
import { Category, OptionKey, Question, QuizResult } from '../types/quiz';
import { renderFormattedExplanation, renderFormattedQuestion } from '../utils/formatText';
import { 
  TrendingUp, 
  Target, 
  Skull, 
  Award, 
  CheckCircle2, 
  AlertTriangle, 
  Clock, 
  Zap, 
  BookOpen, 
  ArrowUpRight,
  ShieldCheck
} from 'lucide-react';

interface AnalyticsViewProps {
  results: QuizResult[];
  questions: Question[];
  onStartExam: () => void;
  onPracticeKisiKisi?: (category: Category, subCategory: string) => void;
}

type KisiTrendStatus = 'NEW_THREAT' | 'STILL_BAD' | 'IMPROVED' | 'STABLE_OK';

interface KisiProgressItem {
  category: string;
  subCategory: string;
  latestWrong: number;
  latestTotal: number;
  latestErrorRate: number;
  prevWrong: number;
  prevTotal: number;
  prevErrorRate: number | null;
  deltaRate: number | null; // latestErrorRate - prevErrorRate (negative = improved)
  avgTimeSec: number | null;
  status: KisiTrendStatus;
}

export const AnalyticsView: React.FC<AnalyticsViewProps> = ({ results, questions, onStartExam, onPracticeKisiKisi }) => {
  const [modeFilter, setModeFilter] = useState<'CAT_FULL_110' | 'MEDIUM_CAT_60' | 'MINI_CAT_30'>(() =>
    results[0]?.mode === 'MINI_CAT_30'
      ? 'MINI_CAT_30'
      : results[0]?.mode === 'MEDIUM_CAT_60'
      ? 'MEDIUM_CAT_60'
      : 'CAT_FULL_110'
  );
  const [wrongCatFilter, setWrongCatFilter] = useState<'ALL' | 'TWK' | 'TIU' | 'TKP'>('ALL');
  const [showAllWrongCat, setShowAllWrongCat] = useState(false);
  const [expandedWrongKeys, setExpandedWrongKeys] = useState<Record<string, boolean>>({});

  // Extract individual wrong / suboptimal CAT questions across all CAT sessions
  const wrongCatHistory = useMemo(() => {
    const qMap = new Map<string, Question>();
    questions.forEach(q => qMap.set(q.id, q));

    const items: Array<{
      key: string;
      sessionId: string;
      sessionDate: number;
      mode: QuizResult['mode'];
      question: Question;
      selectedOption: OptionKey | undefined;
      timeSpentSeconds: number;
      tkpScore?: number;
      bestOption: OptionKey;
    }> = [];

    results.forEach(r => {
      Object.values(r.answers || {}).forEach(rec => {
        const q = qMap.get(rec.questionId);
        if (!q) return;

        const isTkp = q.category === 'TKP';
        if (isTkp) {
          const pts = rec.selectedOption ? (q.optionScores?.[rec.selectedOption] ?? 1) : 0;
          if (pts < 5) {
            const bestEntry = Object.entries(q.optionScores || {}).sort((a, b) => b[1] - a[1])[0];
            const bestOpt = (bestEntry?.[0] as OptionKey) || 'A';
            items.push({
              key: `${r.id}-${q.id}`,
              sessionId: r.id,
              sessionDate: r.timestamp,
              mode: r.mode,
              question: q,
              selectedOption: rec.selectedOption,
              timeSpentSeconds: rec.timeSpentSeconds,
              tkpScore: pts,
              bestOption: bestOpt
            });
          }
        } else if (rec.selectedOption !== q.correctOption) {
          items.push({
            key: `${r.id}-${q.id}`,
            sessionId: r.id,
            sessionDate: r.timestamp,
            mode: r.mode,
            question: q,
            selectedOption: rec.selectedOption,
            timeSpentSeconds: rec.timeSpentSeconds,
            bestOption: (q.correctOption as OptionKey) || 'A'
          });
        }
      });
    });

    return items;
  }, [results, questions]);

  // Compare latest CAT test (results[0]) against the previous 2 CAT tests (results[1], results[2])
  const kisiProgress = useMemo(() => {
    const qMap = new Map<string, Question>();
    questions.forEach(q => qMap.set(q.id, q));

    const latestExam = results[0] || null;
    const prevExams = results.slice(1, 3); // Strictly 2 previous tests

    const map = new Map<
      string,
      {
        category: string;
        subCategory: string;
        latestTotal: number;
        latestWrong: number;
        prevTotal: number;
        prevWrong: number;
        timeSec: number;
        timed: number;
      }
    >();

    const collectExam = (res: QuizResult, isLatest: boolean) => {
      Object.values(res.answers || {}).forEach(ans => {
        const q = qMap.get(ans.questionId);
        if (!q) return;
        const key = `${q.category}::${q.subCategory}`;
        const cur = map.get(key) || {
          category: q.category,
          subCategory: q.subCategory,
          latestTotal: 0,
          latestWrong: 0,
          prevTotal: 0,
          prevWrong: 0,
          timeSec: 0,
          timed: 0,
        };

        let isWrong = false;
        if (q.category === 'TKP') {
          const score = ans.selectedOption ? (q.optionScores?.[ans.selectedOption] ?? 1) : 0;
          isWrong = score < 5;
        } else {
          isWrong = ans.selectedOption !== q.correctOption;
        }

        if (isLatest) {
          cur.latestTotal += 1;
          if (isWrong) cur.latestWrong += 1;
          if (typeof ans.timeSpentSeconds === 'number' && ans.timeSpentSeconds > 0) {
            cur.timeSec += ans.timeSpentSeconds;
            cur.timed += 1;
          }
        } else {
          cur.prevTotal += 1;
          if (isWrong) cur.prevWrong += 1;
        }
        map.set(key, cur);
      });
    };

    if (latestExam) collectExam(latestExam, true);
    prevExams.forEach(ex => collectExam(ex, false));

    const items: KisiProgressItem[] = [];
    map.forEach(s => {
      if (s.latestTotal === 0) return; // Only track kisi-kisi tested in the latest exam
      const latestErrorRate = Math.round((s.latestWrong / s.latestTotal) * 100);
      const prevErrorRate = s.prevTotal > 0 ? Math.round((s.prevWrong / s.prevTotal) * 100) : null;
      const deltaRate = prevErrorRate !== null ? latestErrorRate - prevErrorRate : null;

      let status: KisiTrendStatus = 'STABLE_OK';
      if (prevErrorRate === null) {
        status = latestErrorRate >= 30 ? 'NEW_THREAT' : 'STABLE_OK';
      } else if (
        (prevErrorRate < 25 && latestErrorRate >= 30) ||
        (deltaRate !== null && deltaRate >= 20 && latestErrorRate >= 25)
      ) {
        status = 'NEW_THREAT';
      } else if (latestErrorRate >= 30 && prevErrorRate >= 30 && (deltaRate === null || deltaRate > -10)) {
        status = 'STILL_BAD';
      } else if (deltaRate !== null && deltaRate <= -10) {
        status = 'IMPROVED';
      } else if (latestErrorRate > 0 && deltaRate !== null && deltaRate > 0) {
        status = 'NEW_THREAT';
      } else if (latestErrorRate >= 35) {
        status = 'STILL_BAD';
      }

      // Skip topics that were 0% wrong both before and now to keep focus on meaningful changes/issues
      if (s.latestWrong === 0 && (s.prevWrong === 0 || prevErrorRate === null)) {
        return;
      }

      items.push({
        category: s.category,
        subCategory: s.subCategory,
        latestWrong: s.latestWrong,
        latestTotal: s.latestTotal,
        latestErrorRate,
        prevWrong: s.prevWrong,
        prevTotal: s.prevTotal,
        prevErrorRate,
        deltaRate,
        avgTimeSec: s.timed > 0 ? Math.round(s.timeSec / s.timed) : null,
        status,
      });
    });

    const priority: Record<KisiTrendStatus, number> = {
      NEW_THREAT: 0,
      STILL_BAD: 1,
      IMPROVED: 2,
      STABLE_OK: 3,
    };

    items.sort(
      (a, b) =>
        priority[a.status] - priority[b.status] ||
        b.latestErrorRate - a.latestErrorRate ||
        b.latestWrong - a.latestWrong
    );

    return {
      latestExam,
      prevCount: prevExams.length,
      items,
      newThreats: items.filter(i => i.status === 'NEW_THREAT'),
      stillBad: items.filter(i => i.status === 'STILL_BAD'),
      improved: items.filter(i => i.status === 'IMPROVED'),
    };
  }, [results, questions]);
  if (results.length === 0) {
    return (
      <div className="max-w-3xl mx-auto py-20 px-6 text-center bg-white border border-slate-200/90 rounded-3xl space-y-5 shadow-sm">
        <div className="w-16 h-16 rounded-2xl bg-blue-50 text-blue-600 flex items-center justify-center mx-auto shadow-inner">
          <Target className="w-8 h-8 stroke-[2.5]" />
        </div>
        <h3 className="text-2xl font-black text-slate-900 tracking-tight">Belum Ada Rekam Jejak Ujian</h3>
        <p className="text-slate-600 text-sm md:text-base max-w-md mx-auto leading-relaxed">
          Anda belum pernah menuntaskan simulasi CAT BKN. Jangan berasumsi Anda sudah siap sebelum diuji dengan batas waktu 54 detik per soal.
        </p>
        <button
          onClick={onStartExam}
          className="mt-4 px-6 py-3.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-extrabold text-sm shadow-sm shadow-blue-600/30 transition-all cursor-pointer flex items-center gap-2 mx-auto"
        >
          <Zap className="w-4 h-4" /> Mulai Uji Nyali Sekarang (Simulasi CAT)
        </button>
      </div>
    );
  }

  const isMiniView = modeFilter === 'MINI_CAT_30';
  const isMediumView = modeFilter === 'MEDIUM_CAT_60';
  const fullResults = results.filter(r => r.mode === 'CAT_FULL_110');
  const mediumResults = results.filter(r => r.mode === 'MEDIUM_CAT_60');
  const miniResults = results.filter(r => r.mode === 'MINI_CAT_30');
  const filteredResults = isMiniView ? miniResults : isMediumView ? mediumResults : fullResults;

  const targetThreshold = isMiniView ? 115 : isMediumView ? 240 : 440;
  const pgTotalThreshold = isMiniView ? 85 : isMediumView ? 175 : 311;
  const twkMin = isMiniView ? 20 : isMediumView ? 35 : 65;
  const twkMax = isMiniView ? 40 : isMediumView ? 80 : 150;
  const tiuMin = isMiniView ? 25 : isMediumView ? 45 : 80;
  const tiuMax = isMiniView ? 50 : isMediumView ? 95 : 175;
  const tkpMin = isMiniView ? 40 : isMediumView ? 95 : 166;
  const tkpMax = isMiniView ? 60 : isMediumView ? 125 : 225;

  const totalExams = filteredResults.length;
  const highestScore = totalExams > 0 ? Math.max(...filteredResults.map(r => r.totalScore)) : 0;
  const avgScore = totalExams > 0 ? Math.round(filteredResults.reduce((acc, r) => acc + r.totalScore, 0) / totalExams) : 0;
  const passedPassingGradeCount = filteredResults.filter(r => r.passingGradeStatus.overall).length;
  const passedRankingTargetCount = filteredResults.filter(r => r.passingGradeStatus.targetRankingAchieved).length;

  // Calculate pillar averages from strictly the last 3 tests of the selected mode
  const recentThreeResults = filteredResults.slice(0, 3);
  const recentThreeCount = recentThreeResults.length;
  const avgTWK = recentThreeCount > 0 ? Math.round(recentThreeResults.reduce((acc, r) => acc + (r.scoreBreakdown.TWK || 0), 0) / recentThreeCount) : 0;
  const avgTIU = recentThreeCount > 0 ? Math.round(recentThreeResults.reduce((acc, r) => acc + (r.scoreBreakdown.TIU || 0), 0) / recentThreeCount) : 0;
  const avgTKP = recentThreeCount > 0 ? Math.round(recentThreeResults.reduce((acc, r) => acc + (r.scoreBreakdown.TKP || 0), 0) / recentThreeCount) : 0;

  let zoneColor = 'text-rose-950 border-rose-300 bg-rose-50/80';
  let zoneTitle = 'ZONA GUGUR PASSING GRADE';
  let zoneBadge = 'RISIKO TINGGI ELIMINASI';
  let zoneDescription = 'Nilai Anda belum konsisten menembus ambang batas minimal ketiga pilar SKD. Jika tes diadakan hari ini, Anda langsung tereliminasi pada pengumuman sesi.';

  if (totalExams === 0) {
    zoneColor = 'text-slate-900 border-slate-300 bg-slate-50/90';
    zoneTitle = isMiniView
      ? 'BELUM ADA SESI MINI-CAT 30 SOAL'
      : isMediumView
      ? 'BELUM ADA SESI MEDIUM-CAT 60 SOAL'
      : 'BELUM ADA SESI FULL CAT 110 SOAL';
    zoneBadge = 'SIAP DIUJI';
    zoneDescription = isMiniView
      ? 'Anda belum memiliki riwayat simulasi Mini-CAT (30 soal, target aman ≥ 115 poin). Mulai latihan refleks cepat untuk melihat statistik di sini.'
      : isMediumView
      ? 'Anda belum memiliki riwayat simulasi Medium-CAT (60 soal, target aman ≥ 240 poin). Mulai latihan menengah untuk menguji transisi fokus antar pilar.'
      : 'Anda belum memiliki riwayat simulasi Full CAT (110 soal, target aman ≥ 440 poin). Mulai simulasi penuh untuk menguji ketahanan stamina dan perang ranking.';
  } else if (highestScore >= targetThreshold) {
    zoneColor = 'text-emerald-950 border-emerald-300 bg-emerald-50/80';
    zoneTitle = 'ZONA KURSI PNS (TOP TIER)';
    zoneBadge = 'KOMPETITIF 3X FORMASI';
    zoneDescription = `Skor Anda sudah menembus target aman ${targetThreshold} poin (${isMiniView ? 'Mini-CAT' : isMediumView ? 'Medium-CAT' : 'Full CAT'}). Untuk formasi Pranata Komputer / TI, perolehan ini menempatkan Anda di peringkat atas untuk melaju ke tahap SKB!`;
  } else if (highestScore >= (isMiniView ? 95 : isMediumView ? 200 : 360)) {
    zoneColor = 'text-amber-950 border-amber-300 bg-amber-50/80';
    zoneTitle = 'ZONA REMAH RENGGINANG (RAWAN GUGUR RANKING)';
    zoneBadge = 'LOLOS PG RAWAN RANKING';
    zoneDescription = 'Lolos passing grade tetapi rawan tersingkir dari kuota 3x formasi. Selisih beberapa poin di TIU atau TKP akan membuat posisi Anda tergeser oleh peserta lain.';
  }

  // Reverse list for recent charts (show up to last 10)
  const recentResults = [...filteredResults].slice(0, 10).reverse();
  const maxChartScore = isMiniView ? 150 : isMediumView ? 300 : Math.max(500, highestScore + 20);

  return (
    <div className="w-full space-y-8 pb-20 animate-fade-in">
      {/* Mode Switcher: Full CAT vs Medium-CAT vs Mini-CAT */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white border border-slate-200/90 rounded-2xl p-3 shadow-xs">
        <div className="text-xs font-mono text-slate-600 font-semibold px-2">
          Pilih Mode Evaluasi Target:
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setModeFilter('CAT_FULL_110')}
            className={`px-3.5 py-2 rounded-xl text-xs font-mono font-bold transition-all cursor-pointer ${
              modeFilter === 'CAT_FULL_110'
                ? 'bg-blue-600 text-white shadow-xs'
                : 'bg-slate-100 text-slate-700 hover:bg-slate-200 border border-slate-200'
            }`}
          >
            Full CAT 110 ({fullResults.length}) • Target ≥ 440
          </button>
          <button
            type="button"
            onClick={() => setModeFilter('MEDIUM_CAT_60')}
            className={`px-3.5 py-2 rounded-xl text-xs font-mono font-bold transition-all cursor-pointer ${
              isMediumView
                ? 'bg-blue-600 text-white shadow-xs'
                : 'bg-slate-100 text-slate-700 hover:bg-slate-200 border border-slate-200'
            }`}
          >
            Medium-CAT 60 ({mediumResults.length}) • Target ≥ 240
          </button>
          <button
            type="button"
            onClick={() => setModeFilter('MINI_CAT_30')}
            className={`px-3.5 py-2 rounded-xl text-xs font-mono font-bold transition-all cursor-pointer ${
              isMiniView
                ? 'bg-blue-600 text-white shadow-xs'
                : 'bg-slate-100 text-slate-700 hover:bg-slate-200 border border-slate-200'
            }`}
          >
            Mini-CAT 30 ({miniResults.length}) • Target ≥ 115
          </button>
        </div>
      </div>

      {/* Top Banner Status (Clean Light Style) */}
      <div className={`p-6 md:p-8 rounded-3xl border ${zoneColor} space-y-4 shadow-sm`}>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2 font-mono text-xs font-bold uppercase tracking-wider">
            <Skull className="w-4 h-4 text-rose-600 shrink-0" />
            <span>DIAGNOSA KELAYAKAN FORMASI ({isMiniView ? 'MINI-CAT 30 SOAL' : 'FULL CAT 110 SOAL'})</span>
          </div>
          <span className="text-xs font-mono font-bold px-3 py-1 rounded-full bg-white/80 border border-slate-300 text-slate-800 w-fit">
            {zoneBadge}
          </span>
        </div>

        <div>
          <h2 className="text-2xl md:text-3xl font-black text-slate-900 tracking-tight">
            {zoneTitle}
          </h2>
          <p className="text-xs md:text-sm text-slate-700 leading-relaxed max-w-3xl mt-2 font-medium">
            {zoneDescription}
          </p>
        </div>

        <div className="pt-2 flex flex-wrap items-center gap-4 text-xs font-mono text-slate-600 border-t border-slate-200/60">
          <span>🎯 Target Minimal Perang Ranking: <strong>{targetThreshold} Pts</strong></span>
          <span>•</span>
          <span>🏆 Skor Terbaik Anda: <strong>{highestScore} Pts</strong></span>
          <span>•</span>
          <span>📊 Rata-rata: <strong>{avgScore} Pts</strong></span>
        </div>
      </div>

      {/* Metric Cards Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="p-5 md:p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-2">
          <span className="text-[11px] font-mono text-slate-500 uppercase font-semibold">Skor Tertinggi</span>
          <div className="text-3xl font-black text-blue-700 font-mono tracking-tight">
            {highestScore}
          </div>
          <div className="text-[11px] text-slate-500 flex items-center gap-1 font-mono">
            Target 3x: <span className="font-bold text-slate-800">≥ {targetThreshold}</span>
          </div>
        </div>

        <div className="p-5 md:p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-2">
          <span className="text-[11px] font-mono text-slate-500 uppercase font-semibold">Rata-Rata Skor</span>
          <div className="text-3xl font-black text-slate-900 font-mono tracking-tight">
            {avgScore}
          </div>
          <div className="text-[11px] text-slate-500 font-mono">
            Dari total {totalExams} sesi tryout
          </div>
        </div>

        <div className="p-5 md:p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-2">
          <span className="text-[11px] font-mono text-slate-500 uppercase font-semibold">Lolos Passing Grade</span>
          <div className="text-3xl font-black text-emerald-600 font-mono tracking-tight">
            {totalExams > 0 ? Math.round((passedPassingGradeCount / totalExams) * 100) : 0}%
          </div>
          <div className="text-[11px] text-slate-500 font-mono">
            {passedPassingGradeCount} dari {totalExams} kali lolos
          </div>
        </div>

        <div className="p-5 md:p-6 rounded-2xl bg-white border border-slate-200/90 shadow-xs space-y-2">
          <span className="text-[11px] font-mono text-slate-500 uppercase font-semibold">Lolos Ranking (≥{targetThreshold})</span>
          <div className={`text-3xl font-black font-mono tracking-tight ${passedRankingTargetCount > 0 ? 'text-emerald-600' : 'text-rose-600'}`}>
            {passedRankingTargetCount} <span className="text-xs text-slate-400 font-normal">kali</span>
          </div>
          <div className="text-[11px] text-slate-500 font-mono">
            Peluang melaju ke SKB TI
          </div>
        </div>
      </div>

      {/* Visual Chart of Recent Sessions */}
      <div className="bg-white border border-slate-200/90 rounded-3xl p-6 md:p-8 space-y-6 shadow-sm">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 pb-4">
          <div>
            <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-blue-600" /> Trajektori Skor Terkini
            </h3>
            <p className="text-xs text-slate-500 font-mono mt-0.5">
              Grafik 10 sesi terakhir terhadap garis target aman perang ranking ({targetThreshold} Poin)
            </p>
          </div>
          <div className="flex items-center gap-4 text-xs font-mono">
            <span className="flex items-center gap-1.5 text-emerald-600 font-bold">
              <span className="w-3 h-0.5 bg-emerald-500" /> Target {targetThreshold}
            </span>
            <span className="flex items-center gap-1.5 text-blue-600 font-bold">
              <span className="w-2.5 h-2.5 rounded-sm bg-blue-600" /> Skor Anda
            </span>
          </div>
        </div>

        {/* SVG/CSS Bar Chart */}
        <div className="h-56 w-full flex items-end gap-2 sm:gap-4 pt-6 pb-2 px-2 border-b border-slate-200 relative">
          {/* Target Line */}
          <div 
            className="absolute left-0 right-0 border-b-2 border-dashed border-emerald-400 z-10 flex items-center justify-end pr-2 pointer-events-none"
            style={{ bottom: `${(targetThreshold / maxChartScore) * 100}%` }}
          >
            <span className="text-[10px] font-mono font-extrabold text-emerald-700 bg-emerald-50 px-1.5 py-0.5 rounded shadow-xs">
              Target {targetThreshold}
            </span>
          </div>

          {/* Ambang Batas Line */}
          <div 
            className="absolute left-0 right-0 border-b border-dashed border-amber-300 z-10 flex items-center justify-end pr-2 pointer-events-none"
            style={{ bottom: `${(pgTotalThreshold / maxChartScore) * 100}%` }}
          >
            <span className="text-[9px] font-mono font-bold text-amber-700 bg-amber-50 px-1.5 py-0.5 rounded">
              PG {pgTotalThreshold}
            </span>
          </div>

          {recentResults.map((r, i) => {
            const heightPct = Math.max(10, Math.min(100, (r.totalScore / maxChartScore) * 100));
            const isSafe = r.totalScore >= targetThreshold;
            const isPassing = r.passingGradeStatus.overall;

            return (
              <div key={r.id} className="flex-1 flex flex-col items-center h-full justify-end group relative">
                {/* Tooltip on hover */}
                <div className="absolute -top-12 opacity-0 group-hover:opacity-100 transition-opacity bg-slate-900 text-white text-[10px] font-mono py-1 px-2 rounded-lg whitespace-nowrap shadow-lg pointer-events-none z-30">
                  {r.totalScore} Pts ({new Date(r.timestamp).toLocaleDateString('id-ID')})
                </div>

                <div 
                  className={`w-full max-w-[48px] rounded-t-xl transition-all duration-300 flex items-center justify-center font-mono text-[10px] font-bold text-white shadow-xs ${
                    isSafe ? 'bg-emerald-600 hover:bg-emerald-500' : isPassing ? 'bg-blue-600 hover:bg-blue-500' : 'bg-rose-500 hover:bg-rose-400'
                  }`}
                  style={{ height: `${heightPct}%` }}
                >
                  <span className="hidden sm:inline">{r.totalScore}</span>
                </div>
                <span className="text-[10px] font-mono text-slate-500 mt-2">
                  #{i + 1}
                </span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Pillar Breakdown & Weakness Diagnosis */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Pillar Progress (Left 2 cols) */}
        <div className="lg:col-span-2 bg-white border border-slate-200/90 rounded-3xl p-6 md:p-8 space-y-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <Award className="w-5 h-5 text-blue-600" /> Rata-Rata Perolehan Pilar SKD
            </h3>
            <span className="text-[11px] font-mono font-bold px-2.5 py-1 rounded-xl bg-blue-50 text-blue-700 border border-blue-200">
              {recentThreeCount > 0 ? `Dari ${recentThreeCount} Tes Terakhir` : 'Belum ada data'}
            </span>
          </div>

          <div className="space-y-5">
            {/* TWK */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="font-bold text-slate-900">Tes Wawasan Kebangsaan (TWK)</span>
                <span className="text-slate-600">Rata-rata: <b className={avgTWK >= twkMin ? 'text-emerald-600 font-extrabold' : 'text-rose-600 font-extrabold'}>{avgTWK}</b> / {twkMax} (Min {twkMin})</span>
              </div>
              <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden relative">
                <div 
                  className={`h-full transition-all duration-500 ${avgTWK >= twkMin ? 'bg-emerald-500' : 'bg-rose-500'}`}
                  style={{ width: `${Math.min(100, (avgTWK / twkMax) * 100)}%` }}
                />
              </div>
              <p className="text-[11px] text-slate-500">
                Ambang batas {isMiniView ? 'Mini-CAT' : 'BKN'}: {twkMin} poin ({isMiniView ? '4 nomor benar dari 8 soal' : '13 nomor benar dari 30 soal'}).
              </p>
            </div>

            {/* TIU */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="font-bold text-slate-900">Tes Inteligensia Umum (TIU)</span>
                <span className="text-slate-600">Rata-rata: <b className={avgTIU >= tiuMin ? 'text-emerald-600 font-extrabold' : 'text-rose-600 font-extrabold'}>{avgTIU}</b> / {tiuMax} (Min {tiuMin})</span>
              </div>
              <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden relative">
                <div 
                  className={`h-full transition-all duration-500 ${avgTIU >= tiuMin ? 'bg-emerald-500' : 'bg-rose-500'}`}
                  style={{ width: `${Math.min(100, (avgTIU / tiuMax) * 100)}%` }}
                />
              </div>
              <p className="text-[11px] text-slate-500">
                Ambang batas {isMiniView ? 'Mini-CAT' : 'BKN'}: {tiuMin} poin ({isMiniView ? '5 nomor benar dari 10 soal' : '16 nomor benar dari 35 soal'}). Wajib kuasai trik eliminasi silogisme & selisih kuadrat.
              </p>
            </div>

            {/* TKP */}
            <div className="space-y-2">
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="font-bold text-slate-900">Tes Karakteristik Pribadi (TKP)</span>
                <span className="text-slate-600">Rata-rata: <b className={avgTKP >= tkpMin ? 'text-emerald-600 font-extrabold' : 'text-rose-600 font-extrabold'}>{avgTKP}</b> / {tkpMax} (Min {tkpMin})</span>
              </div>
              <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden relative">
                <div 
                  className={`h-full transition-all duration-500 ${avgTKP >= tkpMin ? 'bg-emerald-500' : 'bg-rose-500'}`}
                  style={{ width: `${Math.min(100, (avgTKP / tkpMax) * 100)}%` }}
                />
              </div>
              <p className="text-[11px] text-slate-500">
                Ambang batas {isMiniView ? 'Mini-CAT' : 'BKN'}: {tkpMin} poin dari {isMiniView ? '12 soal (rata-rata minimal 3.3 poin per soal)' : '45 soal (rata-rata minimal 3.7 poin per soal)'}.
              </p>
            </div>
          </div>
        </div>

        {/* Tactical Recommendation Card (Right 1 col) */}
        <div className="bg-white border border-slate-200/90 rounded-3xl p-6 md:p-8 space-y-4 shadow-sm flex flex-col justify-between">
          <div className="space-y-3">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-50 border border-blue-200 text-blue-700 text-xs font-mono font-bold uppercase">
              <ShieldCheck className="w-3.5 h-3.5" /> Rekomendasi Taktis
            </div>
            <h4 className="text-base font-bold text-slate-900">
              Langkah Selanjutnya untuk Amankan Ranking:
            </h4>
            <ul className="text-xs text-slate-600 space-y-2 leading-relaxed">
              {kisiProgress.newThreats.length > 0 || kisiProgress.stillBad.length > 0 ? (
                <li className="flex items-start gap-2">
                  <span className="text-rose-600 font-bold">•</span>
                  <span>
                    {kisiProgress.newThreats[0] ? (
                      <>
                        Waspadai momok baru pada tes terakhir:{' '}
                        <strong className="text-rose-700">{kisiProgress.newThreats[0].subCategory}</strong> ({kisiProgress.newThreats[0].latestErrorRate}% salah).
                      </>
                    ) : (
                      <>
                        Prioritas utama perbaiki kisi-kisi yang masih lemah:{' '}
                        <strong className="text-rose-700">{kisiProgress.stillBad[0].subCategory}</strong> ({kisiProgress.stillBad[0].latestErrorRate}% salah).
                      </>
                    )}
                  </span>
                </li>
              ) : (
                <li className="flex items-start gap-2">
                  <span className="text-blue-600 font-bold">•</span>
                  <span>Fokus drill kilat pada <strong>Hitung Cepat &amp; Deret Angka</strong> untuk memotong waktu berpikir menjadi di bawah 30 detik.</span>
                </li>
              )}
              <li className="flex items-start gap-2">
                <span className="text-blue-600 font-bold">•</span>
                <span>Buka tab <strong>Kisi-Kisi SKD</strong> dan <strong>Arsenal Taktik</strong> untuk melatih subkategori yang tingkat kesalahannya masih tinggi.</span>
              </li>
              <li className="flex items-start gap-2">
                <span className="text-blue-600 font-bold">•</span>
                <span>Lakukan 1 sesi <strong>Full CAT 100 Menit</strong> minimal 2 kali seminggu untuk membangun daya tahan konsentrasi.</span>
              </li>
            </ul>
          </div>

          <button
            onClick={onStartExam}
            className="w-full py-3 bg-slate-900 hover:bg-slate-800 text-white font-bold text-xs rounded-xl shadow-xs active:scale-[0.96] transition-transform cursor-pointer flex items-center justify-center gap-1.5"
          >
            <span>Mulai Ujian Sekarang</span>
            <ArrowUpRight className="w-4 h-4 stroke-[2.2]" />
          </button>
        </div>
      </div>

      {/* Kisi-Kisi Progress Tracker: Latest Test vs 2 Previous Tests */}
      <div className="bg-white border border-slate-200/90 rounded-3xl p-6 md:p-8 space-y-5 shadow-sm">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
          <div>
            <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-blue-600" /> Tracking Perkembangan Kisi-Kisi (Tes Terakhir vs 2 Tes Sebelumnya)
            </h3>
            <p className="text-xs text-slate-500 mt-0.5">
              {kisiProgress.prevCount > 0
                ? `Membandingkan tes terakhir (${kisiProgress.latestExam?.mode}) dengan ${kisiProgress.prevCount} tes sebelumnya untuk melihat mana yang membaik, tetap jelek, atau jadi momok baru.`
                : 'Baru ada 1 riwayat tes. Selesaikan tes berikutnya agar tren perbaikan per kisi-kisi bisa dibandingkan.'}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-mono font-bold">
            <span className="px-2.5 py-1 rounded-xl bg-emerald-50 text-emerald-700 border border-emerald-200">
              Membaik: {kisiProgress.improved.length}
            </span>
            <span className="px-2.5 py-1 rounded-xl bg-rose-50 text-rose-700 border border-rose-200">
              Tetap Jelek: {kisiProgress.stillBad.length}
            </span>
            <span className="px-2.5 py-1 rounded-xl bg-amber-50 text-amber-800 border border-amber-300">
              Momok Baru: {kisiProgress.newThreats.length}
            </span>
          </div>
        </div>

        {kisiProgress.items.length === 0 ? (
          <div className="p-5 rounded-2xl bg-emerald-50/70 border border-emerald-200 text-xs text-emerald-900 flex items-center gap-2.5">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>Semua kisi-kisi pada tes terakhir bersih tanpa kesalahan (0% salah). Pertahankan!</span>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3.5">
            {kisiProgress.items.map(item => {
              const statusBadge =
                item.status === 'NEW_THREAT'
                  ? { label: '🚨 Momok Baru', cls: 'bg-amber-100 text-amber-900 border-amber-300' }
                  : item.status === 'STILL_BAD'
                  ? { label: '🔴 Tetap Jelek', cls: 'bg-rose-100 text-rose-800 border-rose-300' }
                  : item.status === 'IMPROVED'
                  ? { label: '📈 Membaik', cls: 'bg-emerald-100 text-emerald-800 border-emerald-300' }
                  : { label: '• Stabil', cls: 'bg-slate-100 text-slate-700 border-slate-200' };

              return (
                <div
                  key={`${item.category}-${item.subCategory}`}
                  className="p-4 rounded-2xl bg-slate-50/80 border border-slate-200/90 space-y-2.5"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className={`text-[10px] font-mono font-extrabold px-2 py-0.5 rounded border ${statusBadge.cls}`}>
                          {statusBadge.label}
                        </span>
                        <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
                          {item.category}
                        </span>
                        {item.avgTimeSec !== null && (
                          <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded border bg-white text-slate-600 border-slate-200">
                            ⏱️ {item.avgTimeSec}s/soal
                          </span>
                        )}
                      </div>
                      <div className="text-sm font-bold text-slate-900">{item.subCategory}</div>
                    </div>

                    <div className="text-right shrink-0 font-mono">
                      <div className={`text-sm font-black ${item.status === 'IMPROVED' ? 'text-emerald-700' : 'text-rose-600'}`}>
                        {item.latestErrorRate}% salah
                      </div>
                      <div className="text-[10px] text-slate-500">
                        Terakhir: {item.latestWrong}/{item.latestTotal} soal
                      </div>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono bg-white px-3 py-1.5 rounded-xl border border-slate-200/80">
                    <span className="text-slate-600">
                      2 Tes Sebelumnya:{' '}
                      {item.prevErrorRate !== null ? (
                        <strong className="text-slate-900">
                          {item.prevErrorRate}% ({item.prevWrong}/{item.prevTotal})
                        </strong>
                      ) : (
                        <span className="text-slate-400">Belum muncul</span>
                      )}
                    </span>
                    {item.deltaRate !== null && (
                      <span
                        className={`font-extrabold ${
                          item.deltaRate < 0
                            ? 'text-emerald-700'
                            : item.deltaRate > 0
                            ? 'text-rose-700'
                            : 'text-slate-600'
                        }`}
                      >
                        {item.deltaRate < 0
                          ? `↓ Turun ${Math.abs(item.deltaRate)}%`
                          : item.deltaRate > 0
                          ? `↑ Naik +${item.deltaRate}%`
                          : 'Tetap 0%'}
                      </span>
                    )}
                  </div>

                  {onPracticeKisiKisi && (
                    <div className="pt-0.5 flex justify-end">
                      <button
                        onClick={() => onPracticeKisiKisi(item.category as Category, item.subCategory)}
                        className="px-3 py-1.5 rounded-xl bg-white hover:bg-blue-600 text-blue-700 hover:text-white border border-blue-200 hover:border-blue-600 text-[11px] font-mono font-bold transition-colors cursor-pointer flex items-center gap-1 shadow-2xs"
                      >
                        <BookOpen className="w-3.5 h-3.5" />
                        <span>Latih Kisi-Kisi Ini</span>
                        <ArrowUpRight className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* History of Individual Wrong CAT Questions */}
      {(() => {
        const twkWrongItems = wrongCatHistory.filter(i => i.question.category === 'TWK');
        const tiuWrongItems = wrongCatHistory.filter(i => i.question.category === 'TIU');
        const tkpWrongItems = wrongCatHistory.filter(i => i.question.category === 'TKP');
        const filteredWrong = wrongCatFilter === 'ALL'
          ? wrongCatHistory
          : wrongCatHistory.filter(i => i.question.category === wrongCatFilter);
        const visibleWrong = showAllWrongCat ? filteredWrong : filteredWrong.slice(0, 10);

        return (
          <div className="bg-white border border-slate-200/90 rounded-3xl p-6 md:p-8 space-y-5 shadow-sm">
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 border-b border-slate-100 pb-4">
              <div>
                <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                  <AlertTriangle className="w-5 h-5 text-rose-600" /> Riwayat Soal Salah CAT ({wrongCatHistory.length})
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Daftar soal dari semua sesi Simulasi CAT/Mini-CAT yang jawabannya salah (TWK/TIU) atau belum skor 5 (TKP).
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-1.5 bg-slate-100 p-1 rounded-xl border border-slate-200 w-fit">
                {([
                  { id: 'ALL', label: `Semua (${wrongCatHistory.length})` },
                  { id: 'TWK', label: `TWK (${twkWrongItems.length})` },
                  { id: 'TIU', label: `TIU (${tiuWrongItems.length})` },
                  { id: 'TKP', label: `TKP <5 (${tkpWrongItems.length})` }
                ] as const).map(tab => (
                  <button
                    key={tab.id}
                    type="button"
                    onClick={() => {
                      setWrongCatFilter(tab.id);
                      setShowAllWrongCat(false);
                    }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-mono font-bold transition-all cursor-pointer ${
                      wrongCatFilter === tab.id
                        ? 'bg-white text-blue-700 shadow-xs border border-slate-200'
                        : 'text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>
            </div>

            {filteredWrong.length === 0 ? (
              <div className="p-5 rounded-2xl bg-emerald-50/70 border border-emerald-200 text-xs text-emerald-900 flex items-center gap-2.5">
                <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                <span>Belum ada soal salah pada kategori ini. Pertahankan akurasi Anda!</span>
              </div>
            ) : (
              <div className="space-y-4">
                {visibleWrong.map((item, idx) => {
                  const q = item.question;
                  const isExpanded = Boolean(expandedWrongKeys[item.key]);
                  const userOptionText = item.selectedOption ? q.options[item.selectedOption] : 'Tidak dijawab (Kosong)';
                  const bestOptionText = q.options[item.bestOption];

                  return (
                    <div key={item.key} className="p-5 rounded-2xl bg-slate-50/80 border border-slate-200/90 space-y-3">
                      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200/70 pb-2.5">
                        <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-mono">
                          <span className="px-2 py-0.5 rounded bg-slate-900 text-white font-bold">#{idx + 1}</span>
                          <span className="px-2 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200 font-bold">
                            {q.category} • {q.subCategory}
                          </span>
                          <span className="px-2 py-0.5 rounded bg-white text-slate-600 border border-slate-200">
                            {item.mode === 'MINI_CAT_30' ? 'Mini-CAT' : item.mode === 'MEDIUM_CAT_60' ? 'Medium-CAT' : 'Full CAT'} • {new Date(item.sessionDate).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' })}
                          </span>
                          <span className="px-2 py-0.5 rounded bg-white text-slate-600 border border-slate-200">
                            ⏱️ {item.timeSpentSeconds}s
                          </span>
                        </div>

                        <span className="text-[11px] font-mono font-bold px-2.5 py-0.5 rounded-lg bg-rose-50 text-rose-700 border border-rose-200">
                          {q.category === 'TKP' ? `Skor Kamu: ${item.tkpScore ?? 0}/5` : 'Salah (0 Poin)'}
                        </span>
                      </div>

                      <div className="text-xs md:text-sm text-slate-900 leading-relaxed font-medium">
                        {renderFormattedQuestion(q.question)}
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5 text-xs">
                        <div className="p-3 rounded-xl bg-rose-50/80 border border-rose-200 text-rose-900">
                          <span className="font-mono font-bold text-[10px] uppercase text-rose-700 block mb-0.5">
                            Jawaban Kamu {item.selectedOption ? `(${item.selectedOption})` : ''}
                          </span>
                          <span>{userOptionText}</span>
                        </div>
                        <div className="p-3 rounded-xl bg-emerald-50/80 border border-emerald-200 text-emerald-900">
                          <span className="font-mono font-bold text-[10px] uppercase text-emerald-700 block mb-0.5">
                            {q.category === 'TKP' ? `Opsi Skor 5 (${item.bestOption})` : `Kunci Benar (${item.bestOption})`}
                          </span>
                          <span>{bestOptionText}</span>
                        </div>
                      </div>

                      <div className="flex items-center justify-between pt-1">
                        <button
                          type="button"
                          onClick={() => setExpandedWrongKeys(prev => ({ ...prev, [item.key]: !prev[item.key] }))}
                          className="text-xs font-mono font-bold text-blue-700 hover:text-blue-800 cursor-pointer flex items-center gap-1"
                        >
                          <BookOpen className="w-3.5 h-3.5" />
                          {isExpanded ? 'Tutup Pembahasan' : 'Lihat Pembahasan'}
                        </button>
                      </div>

                      {isExpanded && (
                        <div className="p-4 rounded-xl bg-white border border-slate-200 space-y-2 text-xs text-slate-700">
                          <div className="font-mono font-bold text-[11px] text-slate-900 uppercase">Pembahasan:</div>
                          <div className="leading-relaxed">{renderFormattedExplanation(q.explanation)}</div>
                          {q.speedHack && (
                            <div className="pt-2 border-t border-slate-100 text-[11px] text-blue-800">
                              <strong>⚡ Speed Hack:</strong> {q.speedHack}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  );
                })}

                {filteredWrong.length > 10 && (
                  <div className="pt-2 flex justify-center">
                    <button
                      type="button"
                      onClick={() => setShowAllWrongCat(prev => !prev)}
                      className="px-4 py-2 rounded-xl bg-slate-100 hover:bg-slate-200 text-slate-800 border border-slate-200 text-xs font-mono font-bold cursor-pointer transition-colors"
                    >
                      {showAllWrongCat
                        ? 'Tampilkan 10 Terbaru Saja'
                        : `Tampilkan Semua (${filteredWrong.length} Soal Salah)`}
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        );
      })()}

      {/* History Log Table */}
      <div className="bg-white border border-slate-200/90 rounded-3xl p-6 md:p-8 space-y-5 shadow-sm">
        <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
          <Clock className="w-5 h-5 text-blue-600" /> Riwayat Rekam Jejak Ujian
        </h3>

        <div className="divide-y divide-slate-100 overflow-x-auto">
          {results.map((r, i) => (
            <div key={r.id} className="py-4 flex items-center justify-between gap-4 text-xs font-mono hover:bg-slate-50/60 px-2 rounded-xl transition-colors">
              <div>
                <span className="font-bold text-slate-900 text-sm">Sesi #{results.length - i} • {r.mode}</span>
                <div className="text-slate-500 text-[11px] mt-0.5">
                  {new Date(r.timestamp).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' })} • Durasi {Math.round(r.totalDurationSeconds / 60)} menit
                </div>
              </div>

              <div className="flex items-center gap-4 sm:gap-6">
                <div className="hidden sm:flex items-center gap-4 text-slate-600 text-xs">
                  <span>TWK: <b className={r.passingGradeStatus.TWK ? 'text-emerald-600 font-bold' : 'text-rose-600 font-bold'}>{r.scoreBreakdown.TWK}</b></span>
                  <span>TIU: <b className={r.passingGradeStatus.TIU ? 'text-emerald-600 font-bold' : 'text-rose-600 font-bold'}>{r.scoreBreakdown.TIU}</b></span>
                  <span>TKP: <b className={r.passingGradeStatus.TKP ? 'text-emerald-600 font-bold' : 'text-rose-600 font-bold'}>{r.scoreBreakdown.TKP}</b></span>
                </div>

                <div className="text-right">
                  <div className="text-lg font-black text-blue-700 font-mono">{r.totalScore} Pts</div>
                  <div>
                    {r.passingGradeStatus.targetRankingAchieved ? (
                      <span className="text-emerald-600 text-[10px] font-extrabold uppercase px-2 py-0.5 rounded-full bg-emerald-50 border border-emerald-200">
                        Top Ranking
                      </span>
                    ) : r.passingGradeStatus.overall ? (
                      <span className="text-amber-600 text-[10px] font-bold uppercase px-2 py-0.5 rounded-full bg-amber-50 border border-amber-200">
                        Lolos PG
                      </span>
                    ) : (
                      <span className="text-rose-600 text-[10px] font-bold uppercase px-2 py-0.5 rounded-full bg-rose-50 border border-rose-200">
                        Gagal PG
                      </span>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
