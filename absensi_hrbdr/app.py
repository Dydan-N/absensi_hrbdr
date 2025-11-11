from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'pramuka_attendance_secret_key'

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

# Home page
@app.route('/')
def index():
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    c.execute("SELECT * FROM kegiatan ORDER BY tanggal DESC")
    kegiatan = c.fetchall()
    conn.close()
    return render_template('index.html', kegiatan=kegiatan)

# Manage members
@app.route('/anggota')
def anggota():
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    c.execute("SELECT * FROM anggota")
    anggota = c.fetchall()
    conn.close()
    return render_template('anggota.html', anggota=anggota)

# Add member
@app.route('/tambah_anggota', methods=['GET', 'POST'])
def tambah_anggota():
    if request.method == 'POST':
        nama = request.form['nama']
        kelas = request.form['kelas']
        pangkalan = request.form['pangkalan']
        
        conn = sqlite3.connect('pramuka.db')
        c = conn.cursor()
        c.execute("INSERT INTO anggota (nama, kelas, pangkalan) VALUES (?, ?, ?)", 
                  (nama, kelas, pangkalan))
        conn.commit()
        conn.close()
        
        flash('Anggota berhasil ditambahkan!')
        return redirect(url_for('anggota'))
    
    return render_template('tambah_anggota.html')

# Manage activities
@app.route('/kegiatan')
def kegiatan():
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    c.execute("SELECT * FROM kegiatan ORDER BY tanggal DESC")
    kegiatan = c.fetchall()
    conn.close()
    return render_template('kegiatan.html', kegiatan=kegiatan)

# Add activity
@app.route('/tambah_kegiatan', methods=['GET', 'POST'])
def tambah_kegiatan():
    if request.method == 'POST':
        nama_kegiatan = request.form['nama_kegiatan']
        tanggal = request.form['tanggal']
        jenis_kegiatan = request.form['jenis_kegiatan']
        
        conn = sqlite3.connect('pramuka.db')
        c = conn.cursor()
        c.execute("INSERT INTO kegiatan (nama_kegiatan, tanggal, jenis_kegiatan) VALUES (?, ?, ?)", 
                  (nama_kegiatan, tanggal, jenis_kegiatan))
        conn.commit()
        conn.close()
        
        flash('Kegiatan berhasil ditambahkan!')
        return redirect(url_for('kegiatan'))
    
    return render_template('tambah_kegiatan.html')

# Attendance
@app.route('/absensi/<int:kegiatan_id>', methods=['GET', 'POST'])
def absensi(kegiatan_id):
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    
    if request.method == 'POST':
        # Get all members
        c.execute("SELECT id FROM anggota")
        anggota = c.fetchall()
        
        for anggota_row in anggota:
            anggota_id = anggota_row[0]
            status = request.form.get(f'status_{anggota_id}')
            
            if status:
                waktu_absen = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                c.execute("INSERT INTO absensi (anggota_id, kegiatan_id, status, waktu_absen) VALUES (?, ?, ?, ?)",
                          (anggota_id, kegiatan_id, status, waktu_absen))
        
        conn.commit()
        flash('Absensi berhasil disimpan!')
        return redirect(url_for('laporan', kegiatan_id=kegiatan_id))
    
    # Get activity details
    c.execute("SELECT * FROM kegiatan WHERE id=?", (kegiatan_id,))
    kegiatan = c.fetchone()
    
    # Get all members
    c.execute("SELECT * FROM anggota")
    anggota = c.fetchall()
    
    # Get existing attendance for this activity
    c.execute("SELECT anggota_id, status FROM absensi WHERE kegiatan_id=?", (kegiatan_id,))
    absensi_existing = {row[0]: row[1] for row in c.fetchall()}
    
    conn.close()
    
    status_options = ['Hadir', 'Sakit', 'Izin', 'Alpha', 'Terlambat', 'Pulang Awal']
    return render_template('absensi.html', kegiatan=kegiatan, anggota=anggota, 
                          absensi_existing=absensi_existing, status_options=status_options)

# Report
@app.route('/laporan/<int:kegiatan_id>')
def laporan(kegiatan_id):
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    
    # Get activity details
    c.execute("SELECT * FROM kegiatan WHERE id=?", (kegiatan_id,))
    kegiatan = c.fetchone()
    
    # Get attendance report
    c.execute('''SELECT a.nama, a.kelas, ab.status, ab.waktu_absen 
                 FROM absensi ab 
                 JOIN anggota a ON ab.anggota_id = a.id 
                 WHERE ab.kegiatan_id=?''', (kegiatan_id,))
    absensi = c.fetchall()
    
    conn.close()
    return render_template('laporan.html', kegiatan=kegiatan, absensi=absensi)

# Summary report
@app.route('/rekap')
def rekap():
    conn = sqlite3.connect('pramuka.db')
    c = conn.cursor()
    
    # Get all activities
    c.execute("SELECT * FROM kegiatan ORDER BY tanggal DESC")
    kegiatan = c.fetchall()
    
    # Get attendance summary for each activity
    rekap_data = []
    for k in kegiatan:
        kegiatan_id = k[0]
        c.execute("SELECT status, COUNT(*) FROM absensi WHERE kegiatan_id=? GROUP BY status", (kegiatan_id,))
        summary = c.fetchall()
        rekap_data.append({
            'kegiatan': k,
            'summary': dict(summary)
        })
    
    conn.close()
    return render_template('rekap.html', rekap_data=rekap_data)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)