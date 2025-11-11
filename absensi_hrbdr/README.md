# Sistem Absensi Pramuka

Sistem absensi berbasis web untuk ekstrakurikuler Pramuka di sekolah dengan fitur lengkap untuk mencatat kehadiran anggota dalam berbagai jenis kegiatan.

## Fitur Utama

1. **Manajemen Anggota**: Tambah dan lihat daftar anggota Pramuka
2. **Manajemen Kegiatan**: Tambah dan kelola berbagai jenis kegiatan Pramuka
3. **Absensi**: Catat kehadiran anggota dengan berbagai status (Hadir, Sakit, Izin, Alpha, Terlambat, Pulang Awal)
4. **Laporan**: Lihat laporan kehadiran per kegiatan
5. **Rekap**: Lihat rekapitulasi kehadiran dalam bentuk dashboard

## Jenis Status Kehadiran

- **Hadir**: Anggota datang dan ikut kegiatan
- **Sakit (S)**: Tidak hadir karena sakit (biasanya dengan surat)
- **Izin (I)**: Tidak hadir dengan izin yang sah
- **Alpha (A)**: Tidak hadir tanpa keterangan
- **Terlambat (T)**: Hadir tapi datang melebihi waktu yang ditentukan
- **Pulang Awal (PA)**: Hadir tapi pulang sebelum kegiatan selesai

## Jenis Kegiatan Pramuka

- **Latihan Rutin**: Kegiatan mingguan di sekolah
- **Upacara / Pelantikan**: Upacara kenaikan tingkat, pembukaan, penutupan
- **Lomba / Latsar**: Lomba antar gugus depan atau latihan dasar
- **Camping / Perkemahan**: Kegiatan outdoor atau perkemahan
- **Rapat / Persiapan Acara**: Rapat kecil antar pengurus
- **Kegiatan Sosial**: Bakti masyarakat, pengabdian, dll

## Cara Menjalankan Aplikasi

1. Pastikan Python sudah terinstal di komputer Anda
2. Instal dependensi yang diperlukan:
   ```
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi:
   ```
   python app.py
   ```
4. Buka browser dan akses alamat `http://localhost:5000`

## Struktur Database

Aplikasi ini menggunakan SQLite dengan struktur tabel sebagai berikut:

```sql
CREATE TABLE anggota (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    kelas TEXT,
    pangkalan TEXT
);

CREATE TABLE kegiatan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_kegiatan TEXT,
    tanggal DATE,
    jenis_kegiatan TEXT
);

CREATE TABLE absensi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    anggota_id INTEGER,
    kegiatan_id INTEGER,
    status TEXT,
    waktu_absen TEXT,
    FOREIGN KEY (anggota_id) REFERENCES anggota(id),
    FOREIGN KEY (kegiatan_id) REFERENCES kegiatan(id)
);
```