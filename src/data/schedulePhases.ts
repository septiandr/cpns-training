export interface OfficialPhase {
  id: string;
  startDate: string; // YYYY-MM-DD
  endDate: string;   // YYYY-MM-DD
  dateLabel: string;
  title: string;
  requiresAction?: boolean;
  actionLabel?: string;
  warningText?: string;
}

export const CPNS_OFFICIAL_PHASES: OfficialPhase[] = [
  {
    id: 'pengumuman-seleksi',
    startDate: '2026-11-25',
    endDate: '2026-12-09',
    dateLabel: '25 November - 9 Desember 2026',
    title: 'Pengumuman Seleksi Selesai',
  },
  {
    id: 'pendaftaran-seleksi',
    startDate: '2026-11-27',
    endDate: '2026-12-21',
    dateLabel: '27 November - 21 Desember 2026',
    title: 'Pendaftaran Seleksi Berlangsung',
    requiresAction: true,
    actionLabel: 'Sudah Daftar',
    warningText: 'Jangan lupa daftar seleksi CPNS maksimal 21 Desember 2026!',
  },
  {
    id: 'seleksi-administrasi',
    startDate: '2026-11-27',
    endDate: '2027-01-04',
    dateLabel: '27 November 2026 - 4 Januari 2027',
    title: 'Seleksi Administrasi Berlangsung',
  },
  {
    id: 'pengumuman-admin',
    startDate: '2027-01-05',
    endDate: '2027-01-08',
    dateLabel: '5 - 8 Januari 2027',
    title: 'Pengumuman Hasil Seleksi Administrasi',
    requiresAction: true,
    actionLabel: 'Sudah Cek Hasil',
    warningText: 'Cek pengumuman hasil seleksi administrasi (5 - 8 Januari 2027)!',
  },
  {
    id: 'masa-sanggah-admin',
    startDate: '2027-01-09',
    endDate: '2027-01-11',
    dateLabel: '9 - 11 Januari 2027',
    title: 'Masa Sanggah',
    requiresAction: true,
    actionLabel: 'Sudah Cek / Tidak Perlu',
    warningText: 'Masa sanggah seleksi administrasi dibuka maksimal 11 Januari 2027!',
  },
  {
    id: 'jawab-sanggah-admin',
    startDate: '2027-01-09',
    endDate: '2027-01-13',
    dateLabel: '9 - 13 Januari 2027',
    title: 'Jawab Sanggah',
  },
  {
    id: 'pengumuman-pasca-sanggah-admin',
    startDate: '2027-01-14',
    endDate: '2027-01-16',
    dateLabel: '14 - 16 Januari 2027',
    title: 'Pengumuman Pasca Masa Sanggah',
    requiresAction: true,
    actionLabel: 'Sudah Cek Hasil',
    warningText: 'Cek pengumuman pasca masa sanggah administrasi (14 - 16 Januari 2027)!',
  },
  {
    id: 'pemetaan-lokasi-skd',
    startDate: '2027-01-17',
    endDate: '2027-01-22',
    dateLabel: '17 - 22 Januari 2027',
    title: 'Pemetaan Lokasi SKD CPNS',
  },
  {
    id: 'penjadwalan-skd',
    startDate: '2027-01-23',
    endDate: '2027-01-26',
    dateLabel: '23 - 26 Januari 2027',
    title: 'Penjadwalan SKD CPNS',
  },
  {
    id: 'pengumuman-jadwal-skd',
    startDate: '2027-01-27',
    endDate: '2027-02-01',
    dateLabel: '27 Januari - 1 Februari 2027',
    title: 'Pengumuman Daftar Peserta, Waktu dan Tempat Seleksi SKD CPNS',
    requiresAction: true,
    actionLabel: 'Sudah Cek Jadwal & Cetak Kartu',
    warningText: 'Cek jadwal, sesi, lokasi ujian SKD & cetak kartu ujian maksimal 1 Februari 2027!',
  },
  {
    id: 'pelaksanaan-skd',
    startDate: '2027-02-02',
    endDate: '2027-02-21',
    dateLabel: '2 - 21 Februari 2027',
    title: 'Pelaksanaan SKD CPNS',
    requiresAction: true,
    actionLabel: 'Sudah Ikut SKD',
    warningText: 'Pelaksanaan SKD CPNS berlangsung (2 - 21 Februari 2027). Siapkan KTP & kartu peserta!',
  },
  {
    id: 'pengolahan-nilai-skd',
    startDate: '2027-02-17',
    endDate: '2027-02-28',
    dateLabel: '17 - 28 Februari 2027',
    title: 'Pengolahan Nilai SKD CPNS',
  },
  {
    id: 'pengumuman-hasil-skd',
    startDate: '2027-03-01',
    endDate: '2027-03-07',
    dateLabel: '1 - 7 Maret 2027',
    title: 'Pengumuman Hasil SKD CPNS',
    requiresAction: true,
    actionLabel: 'Sudah Cek Hasil SKD',
    warningText: 'Pengumuman hasil SKD CPNS berlangsung (1 - 7 Maret 2027). Cek apakah lolos ke SKB!',
  },
  {
    id: 'pemetaan-tilok-skb',
    startDate: '2027-03-16',
    endDate: '2027-03-17',
    dateLabel: '16 - 17 Maret 2027',
    title: 'Pemetaan Titik Lokasi SKB CPNS dengan CAT',
  },
  {
    id: 'pemilihan-tilok-skb',
    startDate: '2027-03-18',
    endDate: '2027-03-20',
    dateLabel: '18 - 20 Maret 2027',
    title: 'Pemilihan Titik Lokasi SKB CPNS dengan CAT oleh Peserta',
    requiresAction: true,
    actionLabel: 'Sudah Pilih Lokasi SKB',
    warningText: 'Jangan lupa pilih titik lokasi SKB CAT maksimal 20 Maret 2027!',
  },
  {
    id: 'penjadwalan-skb',
    startDate: '2027-03-21',
    endDate: '2027-03-23',
    dateLabel: '21 - 23 Maret 2027',
    title: 'Penjadwalan SKB CPNS dengan CAT',
  },
  {
    id: 'pengumuman-jadwal-skb',
    startDate: '2027-03-24',
    endDate: '2027-03-29',
    dateLabel: '24 - 29 Maret 2027',
    title: 'Pengumuman Daftar Peserta, Waktu dan Tempat SKB CPNS dengan CAT',
    requiresAction: true,
    actionLabel: 'Sudah Cek Jadwal SKB',
    warningText: 'Cek jadwal & lokasi SKB CAT dan cetak kartu ujian maksimal 29 Maret 2027!',
  },
  {
    id: 'pelaksanaan-skb-cat',
    startDate: '2027-03-30',
    endDate: '2027-04-06',
    dateLabel: '30 Maret - 6 April 2027',
    title: 'Pelaksanaan SKB CPNS',
    requiresAction: true,
    actionLabel: 'Sudah Ikut SKB',
    warningText: 'Pelaksanaan SKB CPNS dengan CAT berlangsung (30 Maret - 6 April 2027)!',
  },
  {
    id: 'pelaksanaan-skb-noncat',
    startDate: '2027-04-03',
    endDate: '2027-04-12',
    dateLabel: '3 - 12 April 2027',
    title: 'Pelaksanaan SKB CPNS Non CAT',
    requiresAction: true,
    actionLabel: 'Sudah Selesai / Tidak Ada Non CAT',
    warningText: 'Cek apakah instansi Anda memiliki jadwal SKB Non CAT (3 - 12 April 2027)!',
  },
  {
    id: 'integrasi-nilai',
    startDate: '2027-04-13',
    endDate: '2027-04-17',
    dateLabel: '13 - 17 April 2027',
    title: 'Integrasi Nilai SKD dan SKB CPNS',
  },
  {
    id: 'pengumuman-hasil-cpns',
    startDate: '2027-04-15',
    endDate: '2027-04-20',
    dateLabel: '15 - 20 April 2027',
    title: 'Pengumuman Hasil CPNS',
    requiresAction: true,
    actionLabel: 'Sudah Cek Pengumuman',
    warningText: 'Pengumuman kelulusan akhir CPNS (15 - 20 April 2027)!',
  },
  {
    id: 'masa-sanggah-akhir',
    startDate: '2027-04-21',
    endDate: '2027-04-23',
    dateLabel: '21 - 23 April 2027',
    title: 'Masa Sanggah',
    requiresAction: true,
    actionLabel: 'Sudah Cek / Tidak Perlu',
    warningText: 'Masa sanggah hasil akhir CPNS dibuka maksimal 23 April 2027!',
  },
  {
    id: 'jawab-sanggah-akhir',
    startDate: '2027-04-21',
    endDate: '2027-04-24',
    dateLabel: '21 - 24 April 2027',
    title: 'Jawab Sanggah',
  },
  {
    id: 'pengolahan-sanggah-akhir',
    startDate: '2027-04-25',
    endDate: '2027-04-28',
    dateLabel: '25 - 28 April 2027',
    title: 'Pengolahan Seleksi Hasil Sanggah',
  },
  {
    id: 'pengumuman-pasca-sanggah-akhir',
    startDate: '2027-04-29',
    endDate: '2027-05-02',
    dateLabel: '29 April - 2 Mei 2027',
    title: 'Pengumuman Pasca Masa Sanggah',
    requiresAction: true,
    actionLabel: 'Sudah Cek Hasil',
    warningText: 'Cek pengumuman final pasca masa sanggah (29 April - 2 Mei 2027)!',
  },
  {
    id: 'pengisian-drh-nip',
    startDate: '2027-05-03',
    endDate: '2027-05-17',
    dateLabel: '3 - 17 Mei 2027',
    title: 'Pengisian DRH NIP CPNS',
    requiresAction: true,
    actionLabel: 'Sudah Isi DRH',
    warningText: 'Jangan lupa lengkapi pengisian DRH NIP CPNS maksimal 17 Mei 2027!',
  },
  {
    id: 'usul-penetapan-nip',
    startDate: '2027-05-08',
    endDate: '2027-05-22',
    dateLabel: '8 - 22 Mei 2027',
    title: 'Usul Penetapan NIP CPNS',
  },
];

export function getLocalTodayYmd(nowMs: number = Date.now()): string {
  const d = new Date(nowMs);
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${y}-${m}-${day}`;
}

export function getDaysRemainingInclusive(endYmd: string, todayYmd: string): number {
  const end = new Date(`${endYmd}T00:00:00`).getTime();
  const today = new Date(`${todayYmd}T00:00:00`).getTime();
  return Math.max(0, Math.round((end - today) / 86400000));
}

export function getOfficialPhaseSummary(todayYmd: string, completedPhaseIds: string[] = []) {
  const completedSet = new Set(completedPhaseIds);
  const activePhases = CPNS_OFFICIAL_PHASES.filter(
    p => p.startDate <= todayYmd && todayYmd <= p.endDate
  );
  const upcomingPhases = CPNS_OFFICIAL_PHASES.filter(p => p.startDate > todayYmd);

  // Active actionable phases that have not been marked done by the user yet
  const pendingWarningPhase =
    activePhases.find(p => p.requiresAction && !completedSet.has(p.id)) || null;

  // Primary active phase to display (prefer pending warning, else last/main active, else next upcoming)
  const primaryActivePhase =
    pendingWarningPhase || activePhases[activePhases.length - 1] || null;
  const nextPhase = upcomingPhases[0] || null;

  return {
    activePhases,
    upcomingPhases,
    pendingWarningPhase,
    primaryActivePhase,
    nextPhase,
  };
}
