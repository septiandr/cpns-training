import React, { useState, useEffect } from 'react';
import { 
  Zap, 
  Target, 
  BookOpen, 
  Layers, 
  BarChart3, 
  Terminal,
  FileText,
  ShieldCheck,
  Sparkles,
  Compass,
  Menu,
  X,
  ChevronRight,
  Moon,
  Sun,
  Calendar,
  AlertTriangle,
  CheckCircle2
} from 'lucide-react';
import { getStoredQuestionsAsync, getStoredResults } from './utils/storage';
import { Category, Question, QuizResult } from './types/quiz';
import { QuickDrill } from './components/QuickDrill';
import { CatSimulator } from './components/CatSimulator';
import { KisiKisiView } from './components/KisiKisiView';
import { TacticGuides } from './components/TacticGuides';
import { QuestionManager } from './components/QuestionManager';
import { AnalyticsView } from './components/AnalyticsView';
import { OfficialDocModule } from './components/OfficialDocModule';
import {
  ExamScheduleModal,
  ExamScheduleConfig,
  getCountdownParts,
  loadExamSchedule,
  saveExamSchedule,
  toggleCompletedPhase,
} from './components/ExamScheduleModal';
import {
  getDaysRemainingInclusive,
  getLocalTodayYmd,
  getOfficialPhaseSummary,
} from './data/schedulePhases';

type Tab = 'DRILL' | 'SIMULASI' | 'KISI_KISI' | 'DOC_2026' | 'TAKTIK' | 'BANK_SOAL' | 'RADAR';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<Tab>('DRILL');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [comfortDark, setComfortDark] = useState<boolean>(() => {
    try {
      return localStorage.getItem('cpns_comfort_dark') === 'true';
    } catch {
      return false;
    }
  });
  const [questions, setQuestions] = useState<Question[]>([]);
  const [isLoadingBank, setIsLoadingBank] = useState<boolean>(true);
  const [results, setResults] = useState<QuizResult[]>([]);
  const [kisiTarget, setKisiTarget] = useState<{ category: Category; subCategory: string } | null>(null);
  const [examSchedule, setExamSchedule] = useState<ExamScheduleConfig>(() => loadExamSchedule());
  const [scheduleModalOpen, setScheduleModalOpen] = useState<boolean>(false);
  const [nowMs, setNowMs] = useState<number>(() => Date.now());

  useEffect(() => {
    const id = setInterval(() => setNowMs(Date.now()), 30000);
    return () => clearInterval(id);
  }, []);

  const handleUpdateSchedule = (next: ExamScheduleConfig) => {
    setExamSchedule(next);
    saveExamSchedule(next);
  };

  const countdown = getCountdownParts(examSchedule.examDate, examSchedule.examTime, nowMs);
  const todayYmd = getLocalTodayYmd(nowMs);
  const phaseSummary = getOfficialPhaseSummary(todayYmd, examSchedule.completedPhaseIds);

  useEffect(() => {
    let mounted = true;
    setResults(getStoredResults());
    getStoredQuestionsAsync()
      .then(loaded => {
        if (mounted) setQuestions(loaded);
      })
      .finally(() => {
        if (mounted) setIsLoadingBank(false);
      });
    return () => {
      mounted = false;
    };
  }, []);

  useEffect(() => {
    const root = document.documentElement;
    if (comfortDark) {
      root.classList.add('dark-comfort');
    } else {
      root.classList.remove('dark-comfort');
    }
    try {
      localStorage.setItem('cpns_comfort_dark', String(comfortDark));
    } catch {}
  }, [comfortDark]);

  const handleQuestionsUpdated = (updated: Question[]) => {
    setQuestions(updated);
  };

  const highestScore = results.length > 0 ? Math.max(...results.map(r => r.totalScore)) : 0;

  const navItems = [
    { id: 'DRILL' as Tab, label: 'Drill Kilat', icon: Zap },
    { id: 'KISI_KISI' as Tab, label: 'Kisi-Kisi', icon: Compass },
    { id: 'SIMULASI' as Tab, label: 'Simulasi CAT', icon: Target },
    { id: 'DOC_2026' as Tab, label: 'Modul Dokumen', icon: FileText },
    { id: 'TAKTIK' as Tab, label: 'Arsenal Taktis', icon: BookOpen },
    { id: 'BANK_SOAL' as Tab, label: 'Bank Soal', icon: Layers },
    { id: 'RADAR' as Tab, label: 'Radar', icon: BarChart3 },
  ];

  const secondaryNavItems = [
    { id: 'TAKTIK' as Tab, label: 'Arsenal Taktis', desc: 'Rumus Kilat, Kausa Pancasila & Logika Silogisme', icon: BookOpen },
    { id: 'BANK_SOAL' as Tab, label: `Bank Soal ${questions.length ? questions.length.toLocaleString('id-ID') : '2.679'}`, desc: 'Audit, Search & Manajemen Vault Soal', icon: Layers, badge: `${questions.length || 2679}` },
    { id: 'RADAR' as Tab, label: 'Radar Evaluasi', desc: 'Analisis Passing Grade & Prediksi Ranking 3x', icon: BarChart3 },
  ];

  const handleSelectTab = (tab: Tab) => {
    setActiveTab(tab);
    setMobileMenuOpen(false);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div className="min-h-screen bg-[#F4F4F2] text-slate-800 flex flex-col font-sans selection:bg-slate-900 selection:text-white">
      {/* Top Editorial Navigation Bar */}
      <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-slate-200/80 transition-colors">
        <div className="max-w-[1600px] w-full mx-auto px-3 sm:px-6 lg:px-8 min-h-14 sm:min-h-16 py-2 flex items-center justify-between gap-2 sm:gap-4">
          
          {/* Brand & Monogram */}
          <div 
            className="flex items-center gap-2 sm:gap-2.5 cursor-pointer select-none group min-w-0"
            onClick={() => handleSelectTab('DRILL')}
          >
            <div className="w-8 h-8 rounded-lg bg-slate-900 text-white flex items-center justify-center font-bold shadow-xs group-hover:bg-slate-800 transition-colors shrink-0">
              <Terminal className="w-4 h-4 stroke-[2.2]" />
            </div>
            <div className="flex items-center gap-1.5 sm:gap-2 min-w-0">
              <span className="font-bold text-sm tracking-tight text-slate-900 truncate">
                CPNS Tactical
              </span>
              <span className="hidden sm:inline-flex text-[10px] font-mono font-medium px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 border border-slate-200/80 shrink-0">
                2026
              </span>
            </div>
          </div>

          {/* Concentric Segmented Tab Navigation (Desktop >= lg) */}
          <nav className="hidden lg:flex items-center gap-1 bg-slate-100/80 border border-slate-200/70 p-1 rounded-xl overflow-x-auto scrollbar-none">
            {navItems.map(item => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => handleSelectTab(item.id)}
                  className={`px-3 py-1.5 rounded-lg text-xs flex items-center gap-1.5 whitespace-nowrap shrink-0 cursor-pointer select-none transition-colors duration-150 ease-out active:scale-[0.96] ${
                    isActive
                      ? 'bg-white text-slate-900 font-semibold shadow-tab-active border border-slate-200/50'
                      : 'text-slate-500 hover:text-slate-900 hover:bg-white/50 font-medium'
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 stroke-[2] shrink-0 ${isActive ? 'text-slate-900' : 'text-slate-400'}`} />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right Action Elements */}
          <div className="flex items-center gap-1.5 sm:gap-2 shrink-0">
            {/* Live Exam Countdown & Schedule Button */}
            <button
              onClick={() => setScheduleModalOpen(true)}
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg border border-blue-200 bg-blue-50 hover:bg-blue-100 text-blue-800 text-xs font-mono font-bold active:scale-[0.96] transition-colors cursor-pointer shrink-0 whitespace-nowrap"
              title="Lihat Countdown & Atur Jadwal Tes CPNS"
            >
              <Calendar className="w-3.5 h-3.5 text-blue-600 shrink-0" />
              {countdown.isPast ? (
                <span>Jadwal Tes</span>
              ) : (
                <span>
                  H-{countdown.days}
                  <span className="hidden xl:inline text-blue-600 font-normal"> • {String(countdown.hours).padStart(2, '0')}j</span>
                </span>
              )}
            </button>

            {/* Eye-Comfort Mode Toggle (Warm Light / Low-Glare Night) */}
            <button
              onClick={() => setComfortDark(d => !d)}
              className="p-2 rounded-lg border border-slate-200/80 bg-slate-50 hover:bg-slate-100 text-slate-600 hover:text-slate-900 active:scale-[0.95] transition-colors cursor-pointer shrink-0"
              title={comfortDark ? 'Beralih ke Mode Kertas Hangat (Terang)' : 'Beralih ke Mode Malam Nyaman (Anti Silau)'}
              aria-label="Toggle Eye-Comfort Mode"
            >
              {comfortDark ? <Sun className="w-4 h-4 text-amber-400 stroke-[2]" /> : <Moon className="w-4 h-4 stroke-[2]" />}
            </button>

            {/* Live Target Pill */}
            <div className="hidden sm:inline-flex items-center gap-1.5 px-2.5 py-1.5 sm:px-3 rounded-lg border border-slate-200/80 bg-slate-50 text-xs font-mono text-slate-600 whitespace-nowrap shrink-0">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 shrink-0" />
              <span className="text-slate-500 hidden sm:inline">Target</span>
              <span className="font-bold text-slate-900">≥ 440</span>
              {highestScore > 0 && (
                <span className="text-slate-400 pl-1.5 border-l border-slate-200 hidden xl:inline">
                  Best: <b className="text-slate-900 font-bold">{highestScore}</b>
                </span>
              )}
            </div>

            {/* Quick CAT Test Action Button (Mobile / Tablet only since desktop nav already has Simulasi CAT) */}
            <button
              onClick={() => handleSelectTab('SIMULASI')}
              className="lg:hidden px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-xs font-semibold flex items-center gap-1.5 shadow-xs active:scale-[0.96] transition-transform cursor-pointer whitespace-nowrap shrink-0"
            >
              <Target className="w-3.5 h-3.5 stroke-[2]" />
              <span>CAT</span>
            </button>
          </div>
        </div>
      </header>

      {/* Main Content Area with full responsive width & bottom safe padding for mobile dock */}
      <main className="flex-1 min-w-0 max-w-[1600px] w-full mx-auto px-3.5 sm:px-6 lg:px-8 py-4 sm:py-6 lg:py-8 pb-24 lg:pb-12 animate-fade-in">
        {/* Persistent Phase Status & Action Warning Bar */}
        {phaseSummary.pendingWarningPhase ? (
          <div className="mb-5 p-3.5 sm:p-4 rounded-2xl bg-amber-50/90 border border-amber-300 shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div className="flex items-start gap-2.5 text-xs">
              <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
              <div className="space-y-0.5">
                <div className="flex flex-wrap items-center gap-1.5">
                  <span className="px-2 py-0.5 rounded-md bg-amber-600 text-white font-mono text-[10px] font-bold uppercase">
                    Warning Fase Aktif
                  </span>
                  <span className="font-bold text-amber-950">
                    {phaseSummary.pendingWarningPhase.title} ({phaseSummary.pendingWarningPhase.dateLabel})
                  </span>
                  <span className="font-mono text-[11px] font-bold text-rose-700">
                    • Sisa {getDaysRemainingInclusive(phaseSummary.pendingWarningPhase.endDate, todayYmd)} hari
                  </span>
                </div>
                <p className="text-amber-900 font-medium">
                  {phaseSummary.pendingWarningPhase.warningText}
                </p>
              </div>
            </div>
            <div className="flex items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={() =>
                  handleUpdateSchedule(
                    toggleCompletedPhase(examSchedule, phaseSummary.pendingWarningPhase!.id)
                  )
                }
                className="px-3.5 py-1.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold flex items-center gap-1.5 shadow-xs cursor-pointer transition-colors"
              >
                <CheckCircle2 className="w-3.5 h-3.5" />
                <span>{phaseSummary.pendingWarningPhase.actionLabel || 'Tandai Selesai'}</span>
              </button>
              <button
                type="button"
                onClick={() => setScheduleModalOpen(true)}
                className="px-3 py-1.5 rounded-xl bg-white hover:bg-amber-100 text-amber-900 border border-amber-300 text-xs font-mono font-bold cursor-pointer transition-colors"
              >
                Jadwal Lengkap
              </button>
            </div>
          </div>
        ) : (
          (phaseSummary.primaryActivePhase || phaseSummary.nextPhase) && (
            <div className="mb-5 px-3.5 py-2.5 rounded-2xl bg-white border border-slate-200/90 shadow-2xs flex flex-wrap items-center justify-between gap-2 text-xs">
              <div className="flex flex-wrap items-center gap-2 text-slate-700">
                <span className="px-2 py-0.5 rounded-md bg-blue-50 text-blue-700 border border-blue-200 font-mono text-[10px] font-bold uppercase">
                  Fase Saat Ini
                </span>
                {phaseSummary.primaryActivePhase ? (
                  <span className="font-semibold text-slate-900">
                    {phaseSummary.primaryActivePhase.title}{' '}
                    <span className="font-mono text-[11px] text-slate-500 font-normal">
                      ({phaseSummary.primaryActivePhase.dateLabel})
                    </span>
                  </span>
                ) : (
                  <span className="font-semibold text-slate-900">Jeda Antar Tahapan</span>
                )}
                {phaseSummary.nextPhase && (
                  <span className="text-[11px] text-slate-500 font-mono hidden md:inline">
                    • Berikutnya: <b className="text-slate-700">{phaseSummary.nextPhase.title}</b> ({phaseSummary.nextPhase.dateLabel})
                  </span>
                )}
              </div>
              <button
                type="button"
                onClick={() => setScheduleModalOpen(true)}
                className="text-[11px] font-mono font-bold text-blue-700 hover:text-blue-800 cursor-pointer"
              >
                Lihat 27 Fase →
              </button>
            </div>
          )
        )}

        {isLoadingBank && activeTab !== 'DOC_2026' && activeTab !== 'TAKTIK' ? (
          <div className="max-w-md mx-auto my-12 bg-white border border-slate-200/90 rounded-3xl p-8 text-center space-y-3 shadow-sm">
            <div className="w-10 h-10 rounded-2xl bg-slate-900 text-white flex items-center justify-center mx-auto animate-pulse">
              <Layers className="w-5 h-5" />
            </div>
            <h3 className="font-bold text-slate-900 text-sm">Memuat Bank Soal CPNS 2026...</h3>
            <p className="text-xs text-slate-500">Menyiapkan ribuan soal TWK, TIU, TKP, dan SKB secara ringan.</p>
          </div>
        ) : (
          <>
            {activeTab === 'DRILL' && (
              <QuickDrill 
                questions={questions} 
                onOpenTactics={() => handleSelectTab('TAKTIK')}
              />
            )}

            {activeTab === 'KISI_KISI' && (
              <KisiKisiView 
                questions={questions}
                onStartDrill={() => handleSelectTab('DRILL')}
                initialDrillTarget={kisiTarget}
                onConsumedInitialTarget={() => setKisiTarget(null)}
              />
            )}

            {activeTab === 'SIMULASI' && (
              <CatSimulator 
                questions={questions} 
                onFinish={() => setResults(getStoredResults())}
              />
            )}

            {activeTab === 'DOC_2026' && (
              <OfficialDocModule />
            )}

            {activeTab === 'TAKTIK' && (
              <TacticGuides />
            )}
          </>
        )}

        {activeTab === 'BANK_SOAL' && (
          <QuestionManager 
            questions={questions} 
            onQuestionsUpdated={handleQuestionsUpdated}
          />
        )}

        {activeTab === 'RADAR' && (
          <AnalyticsView 
            results={results} 
            questions={questions}
            onStartExam={() => handleSelectTab('SIMULASI')}
            onPracticeKisiKisi={(category, subCategory) => {
              setKisiTarget({ category, subCategory });
              handleSelectTab('KISI_KISI');
            }}
          />
        )}
      </main>

      {/* Mobile Bottom Navigation Dock (Native iOS/Android feel, Thumb Zone) */}
      <nav className="fixed bottom-0 left-0 right-0 z-40 lg:hidden bg-white/95 backdrop-blur-md border-t border-slate-200/90 px-2 py-1.5 flex items-center justify-around shadow-lg pb-safe">
        <button
          onClick={() => handleSelectTab('DRILL')}
          className={`flex-1 py-1 px-1 flex flex-col items-center justify-center gap-1 rounded-xl text-[10px] font-semibold transition-all active:scale-[0.92] ${
            activeTab === 'DRILL' ? 'text-slate-900 font-bold' : 'text-slate-400 hover:text-slate-600'
          }`}
        >
          <div className={`p-1 rounded-lg ${activeTab === 'DRILL' ? 'bg-slate-100 text-slate-900' : ''}`}>
            <Zap className="w-4 h-4 stroke-[2.2]" />
          </div>
          <span>Drill Kilat</span>
        </button>

        <button
          onClick={() => handleSelectTab('KISI_KISI')}
          className={`flex-1 py-1 px-1 flex flex-col items-center justify-center gap-1 rounded-xl text-[10px] font-semibold transition-all active:scale-[0.92] ${
            activeTab === 'KISI_KISI' ? 'text-slate-900 font-bold' : 'text-slate-400 hover:text-slate-600'
          }`}
        >
          <div className={`p-1 rounded-lg ${activeTab === 'KISI_KISI' ? 'bg-slate-100 text-slate-900' : ''}`}>
            <Compass className="w-4 h-4 stroke-[2.2]" />
          </div>
          <span>Kisi-Kisi</span>
        </button>

        {/* Center Prominent CAT Simulator Button */}
        <button
          onClick={() => handleSelectTab('SIMULASI')}
          className="flex-1 py-1 px-1 flex flex-col items-center justify-center gap-1 rounded-xl text-[10px] font-semibold transition-all active:scale-[0.92]"
        >
          <div className={`p-1.5 -mt-3 rounded-xl shadow-xs transition-all ${
            activeTab === 'SIMULASI'
              ? 'bg-blue-600 text-white shadow-blue-500/30'
              : 'bg-slate-900 text-white shadow-slate-900/20'
          }`}>
            <Target className="w-5 h-5 stroke-[2.2]" />
          </div>
          <span className={activeTab === 'SIMULASI' ? 'text-blue-600 font-bold' : 'text-slate-700 font-semibold'}>
            Simulasi CAT
          </span>
        </button>

        <button
          onClick={() => handleSelectTab('DOC_2026')}
          className={`flex-1 py-1 px-1 flex flex-col items-center justify-center gap-1 rounded-xl text-[10px] font-semibold transition-all active:scale-[0.92] ${
            activeTab === 'DOC_2026' ? 'text-slate-900 font-bold' : 'text-slate-400 hover:text-slate-600'
          }`}
        >
          <div className={`p-1 rounded-lg ${activeTab === 'DOC_2026' ? 'bg-slate-100 text-slate-900' : ''}`}>
            <FileText className="w-4 h-4 stroke-[2.2]" />
          </div>
          <span>Modul FR</span>
        </button>

        {/* More / Menu Drawer Toggle */}
        <button
          onClick={() => setMobileMenuOpen(prev => !prev)}
          className={`flex-1 py-1 px-1 flex flex-col items-center justify-center gap-1 rounded-xl text-[10px] font-semibold transition-all active:scale-[0.92] ${
            ['TAKTIK', 'BANK_SOAL', 'RADAR'].includes(activeTab) || mobileMenuOpen
              ? 'text-slate-900 font-bold'
              : 'text-slate-400 hover:text-slate-600'
          }`}
        >
          <div className={`p-1 rounded-lg ${
            ['TAKTIK', 'BANK_SOAL', 'RADAR'].includes(activeTab) || mobileMenuOpen
              ? 'bg-slate-100 text-slate-900'
              : ''
          }`}>
            <Menu className="w-4 h-4 stroke-[2.2]" />
          </div>
          <span>Lainnya</span>
        </button>
      </nav>

      {/* Mobile "Lainnya" Slide-Up Sheet */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex flex-col justify-end">
          {/* Backdrop */}
          <div 
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs transition-opacity"
            onClick={() => setMobileMenuOpen(false)}
          />
          {/* Sheet Container */}
          <div className="relative bg-white border-t border-slate-200 rounded-t-3xl p-5 pb-8 shadow-2xl space-y-4 animate-fade-in z-10 max-h-[80vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <div className="flex items-center gap-2">
                <Terminal className="w-4 h-4 text-slate-700" />
                <span className="font-bold text-sm text-slate-900">Modul Tambahan & Analisis</span>
              </div>
              <button 
                onClick={() => setMobileMenuOpen(false)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 bg-slate-50 cursor-pointer"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-2">
              {secondaryNavItems.map(item => {
                const Icon = item.icon;
                const isSelected = activeTab === item.id;
                return (
                  <button
                    key={item.id}
                    onClick={() => handleSelectTab(item.id)}
                    className={`w-full p-3.5 rounded-2xl border text-left flex items-center justify-between gap-3 active:scale-[0.98] transition-all cursor-pointer ${
                      isSelected
                        ? 'bg-slate-900 text-white border-slate-900'
                        : 'bg-slate-50 hover:bg-slate-100 text-slate-800 border-slate-200/80'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <div className={`p-2 rounded-xl ${isSelected ? 'bg-white/10 text-white' : 'bg-white text-slate-700 shadow-2xs border border-slate-200/60'}`}>
                        <Icon className="w-4 h-4 stroke-[2]" />
                      </div>
                      <div>
                        <div className="font-bold text-xs">{item.label}</div>
                        <div className={`text-[11px] leading-tight ${isSelected ? 'text-slate-300' : 'text-slate-500'}`}>
                          {item.desc}
                        </div>
                      </div>
                    </div>
                    <ChevronRight className={`w-4 h-4 ${isSelected ? 'text-white' : 'text-slate-400'}`} />
                  </button>
                );
              })}
            </div>

            <div className="pt-2 text-center">
              <div className="text-[11px] font-mono text-slate-400">
                Passing Grade Resmi: TWK 65 • TIU 80 • TKP 166
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Polished Tactical Footer (Hidden on mobile or compact) */}
      <footer className="hidden lg:block border-t border-slate-200/80 bg-white py-6 px-4 text-center text-xs text-slate-500 font-mono space-y-1">
        <div className="flex items-center justify-center gap-2 font-semibold text-slate-700">
          <ShieldCheck className="w-4 h-4 text-slate-700" />
          <span>CPNS 2026 TACTICAL DRILL • KEPMENPAN-RB NO. 674/2026 & PERMENPAN-RB NO. 18/2026</span>
        </div>
        <div className="text-[11px] text-slate-400">
          Ambang Batas Umum: TWK 65, TIU 80, TKP 166 • Cum Laude/Diaspora: 311 (TIU ≥85) • Bobot Integrasi SKD 40% : SKB 60%.
        </div>
      </footer>

      <ExamScheduleModal
        isOpen={scheduleModalOpen}
        onClose={() => setScheduleModalOpen(false)}
        schedule={examSchedule}
        onUpdateSchedule={handleUpdateSchedule}
      />
    </div>
  );
};
