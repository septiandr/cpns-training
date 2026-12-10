import React, { useState, useEffect } from 'react';
import { Calendar, Clock, MapPin, Plus, Trash2, X, CheckCircle2, Sparkles, AlertTriangle } from 'lucide-react';
import {
  CPNS_OFFICIAL_PHASES,
  getLocalTodayYmd,
  getOfficialPhaseSummary,
} from '../data/schedulePhases';

const SCHEDULE_STORAGE_KEY = 'cpns_exam_schedule_v1';
const DEFAULT_SKD_DATE = '2027-02-02';

export interface CustomMilestone {
  id: string;
  date: string;
  title: string;
  done: boolean;
}

export interface ExamScheduleConfig {
  schemaVersion?: number;
  examName: string;
  examDate: string; // YYYY-MM-DD
  examTime: string; // HH:mm
  location: string;
  milestones: CustomMilestone[];
  completedPhaseIds: string[];
}

export function loadExamSchedule(): ExamScheduleConfig {
  try {
    const raw = localStorage.getItem(SCHEDULE_STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as Partial<ExamScheduleConfig>;
      if (parsed.examDate && parsed.examTime) {
        const isV2 = parsed.schemaVersion === 2;
        const next: ExamScheduleConfig = {
          schemaVersion: 2,
          examName: parsed.examName || 'SKD CPNS 2026/2027',
          examDate: isV2 ? parsed.examDate : DEFAULT_SKD_DATE,
          examTime: parsed.examTime,
          location: parsed.location || 'Titik Lokasi BKN',
          milestones: Array.isArray(parsed.milestones) ? parsed.milestones : [],
          completedPhaseIds: Array.isArray(parsed.completedPhaseIds) ? parsed.completedPhaseIds : [],
        };
        if (!isV2) {
          saveExamSchedule(next);
        }
        return next;
      }
    }
  } catch {}
  return {
    schemaVersion: 2,
    examName: 'SKD CPNS 2026/2027',
    examDate: DEFAULT_SKD_DATE,
    examTime: '08:00',
    location: 'Titik Lokasi BKN',
    milestones: [
      { id: 'm1', date: '2026-12-21', title: 'Selesaikan Pendaftaran Seleksi CPNS (Maks. 21 Des 2026)', done: false },
      { id: 'm2', date: '2027-01-20', title: 'Simulasi Full CAT 110 Soal (Target ≥ 440)', done: false },
      { id: 'm3', date: '2027-01-30', title: 'Cetak Kartu Peserta & Cek Dokumen Asli (KTP)', done: false },
    ],
    completedPhaseIds: [],
  };
}

export function saveExamSchedule(cfg: ExamScheduleConfig): void {
  try {
    localStorage.setItem(SCHEDULE_STORAGE_KEY, JSON.stringify({ ...cfg, schemaVersion: 2 }));
  } catch {}
}

export function toggleCompletedPhase(cfg: ExamScheduleConfig, phaseId: string): ExamScheduleConfig {
  const exists = cfg.completedPhaseIds.includes(phaseId);
  const completedPhaseIds = exists
    ? cfg.completedPhaseIds.filter(id => id !== phaseId)
    : [...cfg.completedPhaseIds, phaseId];
  return { ...cfg, completedPhaseIds };
}

export function getCountdownParts(examDate: string, examTime: string, nowMs: number) {
  const target = new Date(`${examDate}T${examTime || '08:00'}:00`).getTime();
  const diff = target - nowMs;
  if (Number.isNaN(target) || diff <= 0) {
    return { isPast: true, days: 0, hours: 0, minutes: 0, seconds: 0 };
  }
  const totalSec = Math.floor(diff / 1000);
  const days = Math.floor(totalSec / 86400);
  const hours = Math.floor((totalSec % 86400) / 3600);
  const minutes = Math.floor((totalSec % 3600) / 60);
  const seconds = totalSec % 60;
  return { isPast: false, days, hours, minutes, seconds };
}

interface ExamScheduleModalProps {
  isOpen: boolean;
  onClose: () => void;
  schedule: ExamScheduleConfig;
  onUpdateSchedule: (next: ExamScheduleConfig) => void;
}

export const ExamScheduleModal: React.FC<ExamScheduleModalProps> = ({
  isOpen,
  onClose,
  schedule,
  onUpdateSchedule,
}) => {
  const [nowMs, setNowMs] = useState(() => Date.now());
  const [newTitle, setNewTitle] = useState('');
  const [newDate, setNewDate] = useState(schedule.examDate);

  useEffect(() => {
    if (!isOpen) return;
    setNowMs(Date.now());
    const id = setInterval(() => setNowMs(Date.now()), 1000);
    return () => clearInterval(id);
  }, [isOpen]);

  if (!isOpen) return null;

  const cd = getCountdownParts(schedule.examDate, schedule.examTime, nowMs);

  const handleField = (field: keyof ExamScheduleConfig, value: string) => {
    const next = { ...schedule, [field]: value };
    onUpdateSchedule(next);
  };

  const handleAddMilestone = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newTitle.trim()) return;
    const next: ExamScheduleConfig = {
      ...schedule,
      milestones: [
        ...schedule.milestones,
        { id: `ms-${Date.now()}`, date: newDate || schedule.examDate, title: newTitle.trim(), done: false },
      ].sort((a, b) => a.date.localeCompare(b.date)),
    };
    onUpdateSchedule(next);
    setNewTitle('');
  };

  const toggleMilestone = (id: string) => {
    onUpdateSchedule({
      ...schedule,
      milestones: schedule.milestones.map(m => (m.id === id ? { ...m, done: !m.done } : m)),
    });
  };

  const removeMilestone = (id: string) => {
    onUpdateSchedule({
      ...schedule,
      milestones: schedule.milestones.filter(m => m.id !== id),
    });
  };

  const formattedExamDate = (() => {
    const d = new Date(`${schedule.examDate}T${schedule.examTime || '08:00'}:00`);
    if (Number.isNaN(d.getTime())) return schedule.examDate;
    return d.toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
  })();

  return (
    <div className="fixed inset-0 z-50 bg-slate-900/50 backdrop-blur-xs flex items-center justify-center p-3.5 sm:p-6 overflow-y-auto">
      <div className="bg-white border border-slate-200 rounded-3xl max-w-2xl w-full my-auto shadow-2xl overflow-hidden animate-fade-in">
        {/* Header */}
        <div className="bg-slate-900 text-white p-5 sm:p-6 flex items-start justify-between gap-4">
          <div>
            <div className="inline-flex items-center gap-1.5 text-[11px] font-mono uppercase tracking-wider text-blue-300 font-bold mb-1">
              <Sparkles className="w-3.5 h-3.5" /> Countdown &amp; Jadwal Ujian
            </div>
            <h3 className="text-lg sm:text-xl font-black">{schedule.examName || 'SKD CPNS 2026'}</h3>
            <p className="text-xs text-slate-300 mt-0.5 font-mono">
              {formattedExamDate} • Pukul {schedule.examTime} WIB
              {schedule.location ? ` • ${schedule.location}` : ''}
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-2 rounded-xl bg-white/10 hover:bg-white/20 text-white cursor-pointer transition-colors"
            aria-label="Tutup Jadwal"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="p-5 sm:p-6 space-y-6 max-h-[80vh] overflow-y-auto">
          {/* Live Countdown Tiles */}
          {cd.isPast ? (
            <div className="p-4 rounded-2xl bg-amber-50 border border-amber-200 text-center text-xs sm:text-sm font-bold text-amber-900">
              Jadwal ujian yang dipilih sudah tiba / terlewati. Perbarui tanggal di bawah jika ada jadwal tahap berikutnya.
            </div>
          ) : (
            <div className="grid grid-cols-4 gap-2.5 sm:gap-3">
              {[
                { label: 'Hari', val: cd.days },
                { label: 'Jam', val: cd.hours },
                { label: 'Menit', val: cd.minutes },
                { label: 'Detik', val: cd.seconds },
              ].map(box => (
                <div
                  key={box.label}
                  className="p-3 sm:p-4 rounded-2xl bg-slate-50 border border-slate-200 text-center"
                >
                  <div className="text-2xl sm:text-3xl font-black font-mono text-blue-700 tabular-nums">
                    {String(box.val).padStart(2, '0')}
                  </div>
                  <div className="text-[11px] font-mono uppercase text-slate-500 font-bold mt-0.5">
                    {box.label}
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Exam Date & Session Settings */}
          <div className="p-4 rounded-2xl bg-slate-50/80 border border-slate-200 space-y-3">
            <div className="text-xs font-mono font-bold uppercase tracking-wider text-slate-700 flex items-center gap-1.5">
              <Calendar className="w-3.5 h-3.5 text-blue-600" /> Atur Jadwal Tes Anda
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
              <div>
                <label className="block font-semibold text-slate-600 mb-1">Nama / Tahap Ujian</label>
                <input
                  type="text"
                  value={schedule.examName}
                  onChange={e => handleField('examName', e.target.value)}
                  placeholder="Contoh: SKD CPNS 2026"
                  className="w-full px-3 py-2 rounded-xl bg-white border border-slate-200 text-slate-900 font-semibold focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block font-semibold text-slate-600 mb-1 flex items-center gap-1">
                  <MapPin className="w-3 h-3 text-slate-400" /> Lokasi Ujian
                </label>
                <input
                  type="text"
                  value={schedule.location}
                  onChange={e => handleField('location', e.target.value)}
                  placeholder="Contoh: Kanreg BKN / Mandiri"
                  className="w-full px-3 py-2 rounded-xl bg-white border border-slate-200 text-slate-900 font-semibold focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block font-semibold text-slate-600 mb-1">Tanggal Tes</label>
                <input
                  type="date"
                  value={schedule.examDate}
                  onChange={e => handleField('examDate', e.target.value)}
                  className="w-full px-3 py-2 rounded-xl bg-white border border-slate-200 text-slate-900 font-mono font-semibold focus:outline-none focus:border-blue-500"
                />
              </div>
              <div>
                <label className="block font-semibold text-slate-600 mb-1 flex items-center gap-1">
                  <Clock className="w-3 h-3 text-slate-400" /> Jam Mulai (Sesi BKN)
                </label>
                <div className="flex items-center gap-1.5">
                  <input
                    type="time"
                    value={schedule.examTime}
                    onChange={e => handleField('examTime', e.target.value)}
                    className="flex-1 px-3 py-2 rounded-xl bg-white border border-slate-200 text-slate-900 font-mono font-semibold focus:outline-none focus:border-blue-500"
                  />
                  {['08:00', '10:30', '13:00', '15:30'].map((t, i) => (
                    <button
                      key={t}
                      type="button"
                      onClick={() => handleField('examTime', t)}
                      className={`px-2 py-2 rounded-lg text-[10px] font-mono font-bold border cursor-pointer ${
                        schedule.examTime === t
                          ? 'bg-blue-600 text-white border-blue-600'
                          : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-100'
                      }`}
                      title={`Sesi ${i + 1} (${t})`}
                    >
                      S{i + 1}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Preparation Schedule / Milestones */}
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-700">
                Jadwal &amp; Target Persiapan
              </span>
              <span className="text-[11px] font-mono text-slate-500">
                {schedule.milestones.filter(m => m.done).length}/{schedule.milestones.length} selesai
              </span>
            </div>

            <div className="space-y-2">
              {schedule.milestones.map(ms => (
                <div
                  key={ms.id}
                  className={`p-3 rounded-xl border flex items-center justify-between gap-3 text-xs ${
                    ms.done ? 'bg-emerald-50/70 border-emerald-200 text-emerald-900' : 'bg-white border-slate-200 text-slate-800'
                  }`}
                >
                  <button
                    type="button"
                    onClick={() => toggleMilestone(ms.id)}
                    className="flex items-center gap-2.5 text-left flex-1 cursor-pointer"
                  >
                    <CheckCircle2
                      className={`w-4 h-4 shrink-0 ${ms.done ? 'text-emerald-600' : 'text-slate-300'}`}
                    />
                    <div>
                      <div className={`font-semibold ${ms.done ? 'line-through opacity-75' : ''}`}>{ms.title}</div>
                      <div className="text-[10px] font-mono text-slate-500">{ms.date}</div>
                    </div>
                  </button>
                  <button
                    type="button"
                    onClick={() => removeMilestone(ms.id)}
                    className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 cursor-pointer"
                    aria-label="Hapus Agenda"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))}
            </div>

            <form onSubmit={handleAddMilestone} className="flex flex-col sm:flex-row gap-2 pt-1">
              <input
                type="date"
                value={newDate}
                onChange={e => setNewDate(e.target.value)}
                className="px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs font-mono text-slate-800"
              />
              <input
                type="text"
                value={newTitle}
                onChange={e => setNewTitle(e.target.value)}
                placeholder="Tambah agenda belajar / tryout..."
                className="flex-1 px-3 py-2 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-900"
              />
              <button
                type="submit"
                className="px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white text-xs font-bold flex items-center justify-center gap-1 cursor-pointer shrink-0"
              >
                <Plus className="w-3.5 h-3.5" /> Tambah
              </button>
            </form>
          </div>

          {/* Official 27-Stage CPNS 2026/2027 Schedule */}
          {(() => {
            const todayYmd = getLocalTodayYmd(nowMs);
            const { activePhases, pendingWarningPhase } = getOfficialPhaseSummary(
              todayYmd,
              schedule.completedPhaseIds
            );

            return (
              <div className="space-y-3 pt-2 border-t border-slate-200">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs font-mono font-bold uppercase tracking-wider text-slate-700">
                    Timeline Resmi Seleksi CPNS 2026/2027 ({CPNS_OFFICIAL_PHASES.length} Fase)
                  </span>
                  {activePhases.length > 0 && (
                    <span className="text-[11px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-blue-50 text-blue-700 border border-blue-200">
                      {activePhases.length} Fase Aktif Hari Ini
                    </span>
                  )}
                </div>

                {pendingWarningPhase && (
                  <div className="p-3.5 rounded-2xl bg-amber-50 border border-amber-300 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <div className="flex items-start gap-2.5 text-xs text-amber-950">
                      <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                      <div>
                        <div className="font-bold">{pendingWarningPhase.title}</div>
                        <div className="text-amber-800 mt-0.5">{pendingWarningPhase.warningText}</div>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => onUpdateSchedule(toggleCompletedPhase(schedule, pendingWarningPhase.id))}
                      className="px-3 py-1.5 rounded-xl bg-amber-600 hover:bg-amber-700 text-white text-xs font-bold shrink-0 cursor-pointer"
                    >
                      ✓ {pendingWarningPhase.actionLabel || 'Tandai Selesai'}
                    </button>
                  </div>
                )}

                <div className="space-y-1.5 max-h-72 overflow-y-auto pr-1">
                  {CPNS_OFFICIAL_PHASES.map(phase => {
                    const isActive = phase.startDate <= todayYmd && todayYmd <= phase.endDate;
                    const isPast = phase.endDate < todayYmd;
                    const isDone = schedule.completedPhaseIds.includes(phase.id);

                    return (
                      <div
                        key={phase.id}
                        className={`p-3 rounded-xl border text-xs flex flex-col sm:flex-row sm:items-center justify-between gap-2 ${
                          isActive
                            ? 'bg-blue-50/80 border-blue-300 text-slate-900'
                            : isPast
                            ? 'bg-slate-50/70 border-slate-200/80 text-slate-500'
                            : 'bg-white border-slate-200 text-slate-800'
                        }`}
                      >
                        <div className="space-y-0.5">
                          <div className="flex flex-wrap items-center gap-1.5">
                            <span
                              className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded-md ${
                                isActive
                                  ? 'bg-blue-600 text-white'
                                  : isPast
                                  ? 'bg-slate-200 text-slate-600'
                                  : 'bg-slate-100 text-slate-600'
                              }`}
                            >
                              {isActive ? 'BERLANGSUNG' : isPast ? 'SELESAI' : 'AKAN DATANG'}
                            </span>
                            <span className="text-[11px] font-mono text-slate-500 font-semibold">
                              {phase.dateLabel}
                            </span>
                          </div>
                          <div className="font-bold">{phase.title}</div>
                        </div>

                        {phase.requiresAction && (
                          <button
                            type="button"
                            onClick={() => onUpdateSchedule(toggleCompletedPhase(schedule, phase.id))}
                            className={`px-2.5 py-1.5 rounded-lg text-[11px] font-mono font-bold border shrink-0 cursor-pointer transition-colors ${
                              isDone
                                ? 'bg-emerald-50 text-emerald-700 border-emerald-300 hover:bg-emerald-100'
                                : isActive
                                ? 'bg-amber-500 text-white border-amber-500 hover:bg-amber-600'
                                : 'bg-slate-100 text-slate-600 border-slate-200 hover:bg-slate-200'
                            }`}
                          >
                            {isDone ? `✓ ${phase.actionLabel || 'Selesai'}` : phase.actionLabel || 'Tandai Selesai'}
                          </button>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })()}
        </div>
      </div>
    </div>
  );
};
