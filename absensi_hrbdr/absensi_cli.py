import sqlite3
from datetime import datetime

# Database initialization
def init_db():
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    
    # Create tables
    c.execute('''CREATE TABLE IF NOT EXISTS anggota (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT NOT NULL,
        kelas TEXT,
        pangkalan TEXT
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS kegiatan (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_kegiatan TEXT,
        tanggal DATE,
        jenis_kegiatan TEXT
    )''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS absensi (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        anggota_id INTEGER,
        kegiatan_id INTEGER,
        status TEXT,
        waktu_absen TEXT,
        FOREIGN KEY (anggota_id) REFERENCES anggota(id),
        FOREIGN KEY (kegiatan_id) REFERENCES kegiatan(id)
    )''')
    
    conn.commit()
    conn.close()

# Add member
def tambah_anggota():
    nama = input("Nama: ")
    kelas = input("Kelas: ")
    pangkalan = input("Pangkalan: ")
    
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    c.execute("INSERT INTO anggota (nama, kelas, pangkalan) VALUES (?, ?, ?)", 
              (nama, kelas, pangkalan))
    conn.commit()
    conn.close()
    print("Anggota berhasil ditambahkan!")

# List members
def list_anggota():
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    c.execute("SELECT * FROM anggota")
    anggota = c.fetchall()
    conn.close()
    
    if anggota:
        print("\nDaftar Anggota:")
        print("-" * 50)
        for a in anggota:
            print(f"ID: {a[0]}, Nama: {a[1]}, Kelas: {a[2]}, Pangkalan: {a[3]}")
    else:
        print("Belum ada anggota.")

# Add activity
def tambah_kegiatan():
    nama_kegiatan = input("Nama Kegiatan: ")
    tanggal = input("Tanggal (YYYY-MM-DD): ")
    print("\nJenis Kegiatan:")
    print("1. Latihan Rutin")
    print("2. Upacara / Pelantikan")
    print("3. Lomba / Latsar")
    print("4. Camping / Perkemahan")
    print("5. Rapat / Persiapan Acara")
    print("6. Kegiatan Sosial")
    
    jenis_map = {
        "1": "Latihan Rutin",
        "2": "Upacara / Pelantikan",
        "3": "Lomba / Latsar",
        "4": "Camping / Perkemahan",
        "5": "Rapat / Persiapan Acara",
        "6": "Kegiatan Sosial"
    }
    
    jenis_pilih = input("Pilih jenis kegiatan (1-6): ")
    jenis_kegiatan = jenis_map.get(jenis_pilih, "Latihan Rutin")
    
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    c.execute("INSERT INTO kegiatan (nama_kegiatan, tanggal, jenis_kegiatan) VALUES (?, ?, ?)", 
              (nama_kegiatan, tanggal, jenis_kegiatan))
    conn.commit()
    conn.close()
    print("Kegiatan berhasil ditambahkan!")

# List activities
def list_kegiatan():
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    c.execute("SELECT * FROM kegiatan ORDER BY tanggal DESC")
    kegiatan = c.fetchall()
    conn.close()
    
    if kegiatan:
        print("\nDaftar Kegiatan:")
        print("-" * 80)
        for k in kegiatan:
            print(f"ID: {k[0]}, Nama: {k[1]}, Tanggal: {k[2]}, Jenis: {k[3]}")
    else:
        print("Belum ada kegiatan.")

# Attendance
def absensi():
    # Show activities
    list_kegiatan()
    try:
        kegiatan_id = int(input("\nPilih ID kegiatan untuk absensi: "))
    except ValueError:
        print("ID tidak valid.")
        return
    
    # Check if activity exists
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    c.execute("SELECT * FROM kegiatan WHERE id=?", (kegiatan_id,))
    kegiatan = c.fetchone()
    if not kegiatan:
        print("Kegiatan tidak ditemukan.")
        conn.close()
        return
    
    print(f"\nAbsensi untuk: {kegiatan[1]} ({kegiatan[2]})")
    
    # Get all members
    c.execute("SELECT * FROM anggota")
    anggota = c.fetchall()
    if not anggota:
        print("Belum ada anggota.")
        conn.close()
        return
    
    # Status options
    status_options = ['Hadir', 'Sakit', 'Izin', 'Alpha', 'Terlambat', 'Pulang Awal']
    
    # Record attendance
    for a in anggota:
        print(f"\n{a[1]} ({a[2]})")
        print("Status:")
        for i, status in enumerate(status_options, 1):
            print(f"{i}. {status}")
        
        try:
            status_pilih = int(input("Pilih status (1-6): "))
            if 1 <= status_pilih <= 6:
                status = status_options[status_pilih - 1]
                waktu_absen = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                c.execute("INSERT INTO absensi (anggota_id, kegiatan_id, status, waktu_absen) VALUES (?, ?, ?, ?)",
                          (a[0], kegiatan_id, status, waktu_absen))
                print(f"Status dicatat: {status}")
            else:
                print("Pilihan tidak valid.")
        except ValueError:
            print("Input tidak valid.")
    
    conn.commit()
    conn.close()
    print("\nAbsensi berhasil disimpan!")

# Report
def laporan():
    # Show activities
    list_kegiatan()
    try:
        kegiatan_id = int(input("\nPilih ID kegiatan untuk lihat laporan: "))
    except ValueError:
        print("ID tidak valid.")
        return
    
    # Check if activity exists
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    c.execute("SELECT * FROM kegiatan WHERE id=?", (kegiatan_id,))
    kegiatan = c.fetchone()
    if not kegiatan:
        print("Kegiatan tidak ditemukan.")
        conn.close()
        return
    
    print(f"\nLaporan Kegiatan: {kegiatan[1]} ({kegiatan[2]})")
    print(f"Jenis: {kegiatan[3]}")
    print("-" * 60)
    
    # Get attendance report
    c.execute('''SELECT a.nama, a.kelas, ab.status, ab.waktu_absen 
                 FROM absensi ab 
                 JOIN anggota a ON ab.anggota_id = a.id 
                 WHERE ab.kegiatan_id=?''', (kegiatan_id,))
    absensi = c.fetchall()
    
    if absensi:
        for a in absensi:
            print(f"Nama: {a[0]}, Kelas: {a[1]}, Status: {a[2]}, Waktu: {a[3]}")
    else:
        print("Belum ada data absensi untuk kegiatan ini.")
    
    conn.close()

# Summary
def rekap():
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    
    # Get all activities
    c.execute("SELECT * FROM kegiatan ORDER BY tanggal DESC")
    kegiatan = c.fetchall()
    
    if not kegiatan:
        print("Belum ada kegiatan.")
        conn.close()
        return
    
    print("\nRekap Kegiatan:")
    print("=" * 80)
    
    # Get attendance summary for each activity
    for k in kegiatan:
        print(f"\nKegiatan: {k[1]} ({k[2]})")
        print(f"Jenis: {k[3]}")
        print("-" * 40)
        
        c.execute("SELECT status, COUNT(*) FROM absensi WHERE kegiatan_id=? GROUP BY status", (k[0],))
        summary = c.fetchall()
        
        if summary:
            for status, count in summary:
                print(f"{status}: {count} orang")
        else:
            print("Belum ada data absensi.")
    
    conn.close()

# Main menu
def main():
    init_db()
    
    while True:
        print("\n" + "="*50)
        print("SISTEM ABSENSI PRAMUKA")
        print("="*50)
        print("1. Tambah Anggota")
        print("2. Lihat Daftar Anggota")
        print("3. Tambah Kegiatan")
        print("4. Lihat Daftar Kegiatan")
        print("5. Absensi")
        print("6. Laporan Kegiatan")
        print("7. Rekap Kegiatan")
        print("0. Keluar")
        
        pilihan = input("\nPilih menu (0-7): ")
        
        if pilihan == "1":
            tambah_anggota()
        elif pilihan == "2":
            list_anggota()
        elif pilihan == "3":
            tambah_kegiatan()
        elif pilihan == "4":
            list_kegiatan()
        elif pilihan == "5":
            absensi()
        elif pilihan == "6":
            laporan()
        elif pilihan == "7":
            rekap()
        elif pilihan == "0":
            print("Terima kasih!")
            break
        else:
            print("Pilihan tidak valid.")

if __name__ == "__main__":
    main()