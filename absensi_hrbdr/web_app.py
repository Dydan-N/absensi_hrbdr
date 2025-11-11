import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
from datetime import datetime
import html

# Data files
ANGGOTA_FILE = 'anggota.json'
KEGIATAN_FILE = 'kegiatan.json'
ABSENSI_FILE = 'absensi.json'
ADMIN_FILE = 'admin.json'

# Initialize data files
def init_data():
    if not os.path.exists(ANGGOTA_FILE):
        with open(ANGGOTA_FILE, 'w') as f:
            json.dump([], f)
    
    if not os.path.exists(KEGIATAN_FILE):
        with open(KEGIATAN_FILE, 'w') as f:
            json.dump([], f)
    
    if not os.path.exists(ABSENSI_FILE):
        with open(ABSENSI_FILE, 'w') as f:
            json.dump([], f)
    
    # Create default admin if not exists
    if not os.path.exists(ADMIN_FILE):
        with open(ADMIN_FILE, 'w') as f:
            admin_data = [{
                'id': 1,
                'username': 'admin',
                'password': 'admin123',  # In production, this should be hashed
                'role': 'admin'
            }]
            json.dump(admin_data, f, indent=2)

# Read data
def read_data(filename):
    with open(filename, 'r') as f:
        return json.load(f)

# Write data
def write_data(filename, data):
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

# Get next ID
def get_next_id(data):
    if not data:
        return 1
    return max(item.get('id', 0) for item in data) + 1

# HTML templates
def base_template(content, title="Sistem Absensi Pramuka", user_role=None, user_id=None):
    nav_links = ""
    if user_role == 'admin':
        nav_links = """
        <div class="flex space-x-1">
            <a href="/" class="px-3 py-2 rounded-md text-sm font-medium hover:bg-gray-800 transition duration-300">Beranda</a>
            <a href="/anggota" class="px-3 py-2 rounded-md text-sm font-medium hover:bg-gray-800 transition duration-300">Anggota</a>
            <a href="/kegiatan" class="px-3 py-2 rounded-md text-sm font-medium hover:bg-gray-800 transition duration-300">Kegiatan</a>
            <a href="/rekap_admin" class="px-3 py-2 rounded-md text-sm font-medium hover:bg-gray-800 transition duration-300">Rekap Admin</a>
            <a href="/logout" class="px-3 py-2 rounded-md text-sm font-medium bg-red-600 hover:bg-red-700 transition duration-300">Logout</a>
        </div>
"""
    elif user_role == 'member':
        nav_links = f"""
        <div class="flex space-x-1">
            <a href="/member_dashboard?member_id={user_id}" class="px-3 py-2 rounded-md text-sm font-medium hover:bg-gray-800 transition duration-300">Dashboard</a>
            <a href="/logout" class="px-3 py-2 rounded-md text-sm font-medium bg-red-600 hover:bg-red-700 transition duration-300">Logout</a>
        </div>
"""
    else:
        nav_links = """
        <div class="flex space-x-1">
            <a href="/" class="px-3 py-2 rounded-md text-sm font-medium hover:bg-gray-800 transition duration-300">Login</a>
        </div>
"""
    
    return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script>
        tailwind.config = {{
            theme: {{
                extend: {{
                    colors: {{
                        primary: '#000000',
                        secondary: '#111827',
                        accent: '#3b82f6',
                    }}
                }}
            }}
        }}
    </script>
</head>
<body class="bg-gray-900 text-white min-h-screen">
    <nav class="bg-black shadow-lg">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex items-center justify-between h-16">
                <div class="flex items-center">
                    <div class="flex-shrink-0 flex items-center">
                        <i class="fas fa-user-check text-blue-500 text-xl mr-2"></i>
                        <span class="font-bold text-xl">Absensi Pramuka</span>
                    </div>
                </div>
                <div class="hidden md:block">
                    <div class="ml-10 flex items-baseline space-x-4">
                        {nav_links}
                    </div>
                </div>
            </div>
        </div>
    </nav>

    <main class="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div class="px-4 py-6 sm:px-0">
            {content}
        </div>
    </main>

    <footer class="bg-black mt-8">
        <div class="max-w-7xl mx-auto py-4 px-4 sm:px-6 lg:px-8">
            <p class="text-center text-gray-400 text-sm">
                &copy; 2025 Sistem Absensi Pramuka. All rights reserved.
            </p>
        </div>
    </footer>
</body>
</html>
"""

def index_page():
    kegiatan = read_data(KEGIATAN_FILE)
    # Sort by date descending
    kegiatan.sort(key=lambda x: x['tanggal'], reverse=True)
    
    content = """
    <div class="bg-gray-800 rounded-lg shadow-xl p-6 mb-8">
        <div class="text-center">
            <h1 class="text-3xl font-bold mb-2">Selamat Datang di Sistem Absensi Pramuka</h1>
            <p class="text-gray-300">Sistem modern untuk pencatatan kehadiran anggota Pramuka</p>
        </div>
    </div>

    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="flex justify-between items-center mb-6">
            <h2 class="text-2xl font-bold">Kegiatan Terbaru</h2>
        </div>
"""
    
    if kegiatan:
        content += """
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
"""
        for k in kegiatan:
            content += f"""
            <div class="bg-gray-700 rounded-lg shadow-md overflow-hidden hover:shadow-lg transition duration-300">
                <div class="p-5">
                    <div class="flex items-center mb-3">
                        <i class="fas fa-calendar-alt text-blue-400 mr-2"></i>
                        <h3 class="text-lg font-semibold">{html.escape(k['nama_kegiatan'])}</h3>
                    </div>
                    <div class="flex items-center text-gray-300 mb-2">
                        <i class="fas fa-clock mr-2"></i>
                        <span>{k['tanggal']}</span>
                    </div>
                    <div class="flex items-center text-gray-300 mb-4">
                        <i class="fas fa-tag mr-2"></i>
                        <span>{html.escape(k['jenis_kegiatan'])}</span>
                    </div>
                    <div class="flex space-x-2">
                        <a href="/absensi?id={k['id']}" class="flex-1 bg-blue-600 hover:bg-blue-700 text-white text-center py-2 px-4 rounded-md transition duration-300">
                            <i class="fas fa-clipboard-list mr-1"></i> Absensi
                        </a>
                        <a href="/laporan?id={k['id']}" class="flex-1 bg-green-600 hover:bg-green-700 text-white text-center py-2 px-4 rounded-md transition duration-300">
                            <i class="fas fa-file-alt mr-1"></i> Laporan
                        </a>
                    </div>
                </div>
            </div>
"""
        content += """
        </div>
"""
    else:
        content += """
        <div class="text-center py-10">
            <i class="fas fa-calendar-times text-gray-500 text-5xl mb-4"></i>
            <p class="text-gray-400 text-lg">Belum ada kegiatan yang terdaftar.</p>
        </div>
"""
    
    content += """
    </div>
"""
    
    return base_template(content)

# Add new login page function
def login_page():
    content = """
    <div class="min-h-screen flex items-center justify-center bg-gray-900 py-12 px-4 sm:px-6 lg:px-8">
        <div class="max-w-md w-full space-y-8">
            <div class="bg-gray-800 rounded-lg shadow-xl p-8">
                <div class="text-center">
                    <div class="mx-auto h-16 w-16 rounded-full bg-gray-700 flex items-center justify-center mb-4">
                        <i class="fas fa-user-shield text-blue-500 text-2xl"></i>
                    </div>
                    <h2 class="mt-2 text-3xl font-extrabold">Login Sistem</h2>
                    <p class="mt-2 text-gray-400">Masuk ke sistem absensi Pramuka</p>
                </div>
                <form class="mt-8 space-y-6" method="POST" action="/login">
                    <div class="rounded-md shadow-sm -space-y-px">
                        <div class="mb-4">
                            <label for="username" class="block text-sm font-medium text-gray-300 mb-1">Username</label>
                            <div class="relative">
                                <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                                    <i class="fas fa-user text-gray-500"></i>
                                </div>
                                <input id="username" name="username" type="text" required class="bg-gray-700 border border-gray-600 text-white rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full pl-10 p-3">
                            </div>
                        </div>
                        <div>
                            <label for="password" class="block text-sm font-medium text-gray-300 mb-1">Password</label>
                            <div class="relative">
                                <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                                    <i class="fas fa-lock text-gray-500"></i>
                                </div>
                                <input id="password" name="password" type="password" required class="bg-gray-700 border border-gray-600 text-white rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full pl-10 p-3">
                            </div>
                        </div>
                    </div>

                    <div>
                        <button type="submit" class="group relative w-full flex justify-center py-3 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 transition duration-300">
                            <span class="absolute left-0 inset-y-0 flex items-center pl-3">
                                <i class="fas fa-sign-in-alt"></i>
                            </span>
                            Masuk
                        </button>
                    </div>
                </form>
                
                <div class="mt-6 bg-gray-700 rounded-lg p-4">
                    <h3 class="text-sm font-medium text-gray-300 mb-2">Credentials Default:</h3>
                    <p class="text-xs text-gray-400"><strong>Admin:</strong> username: admin, password: admin123</p>
                    <p class="text-xs text-gray-400 mt-1">Untuk anggota, silakan admin membuat akun terlebih dahulu</p>
                </div>
            </div>
        </div>
    </div>
"""
    
    return base_template(content, "Login")

# Add member dashboard page
def member_dashboard_page(member_id):
    anggota_data = read_data(ANGGOTA_FILE)
    kegiatan_data = read_data(KEGIATAN_FILE)
    absensi_data = read_data(ABSENSI_FILE)
    
    # Find member
    member = None
    for a in anggota_data:
        if a['id'] == member_id:
            member = a
            break
    
    if not member:
        return base_template("<div class='bg-red-500 text-white p-4 rounded-lg'>Member tidak ditemukan</div>")
    
    # Sort activities by date descending
    kegiatan_data.sort(key=lambda x: x['tanggal'], reverse=True)
    
    content = f"""
    <div class="bg-gray-800 rounded-lg shadow-xl p-6 mb-8">
        <div class="flex items-center">
            <div class="bg-gray-700 rounded-full h-16 w-16 flex items-center justify-center mr-4">
                <i class="fas fa-user text-blue-400 text-2xl"></i>
            </div>
            <div>
                <h1 class="text-2xl font-bold">Selamat Datang, {html.escape(member['nama'])}</h1>
                <p class="text-gray-300">Kelas: {html.escape(member.get('kelas', ''))} | Angkatan: {html.escape(member.get('angkatan', ''))}</p>
            </div>
        </div>
    </div>

    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="flex justify-between items-center mb-6">
            <h2 class="text-2xl font-bold">Kegiatan Terbaru</h2>
        </div>
"""
    
    if kegiatan_data:
        content += """
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
"""
        for k in kegiatan_data:
            # Check if member has already submitted attendance for this activity
            already_absen = False
            for absen in absensi_data:
                if absen['kegiatan_id'] == k['id'] and absen['anggota_id'] == member_id:
                    already_absen = True
                    break
            
            content += f"""
            <div class="bg-gray-700 rounded-lg shadow-md overflow-hidden hover:shadow-lg transition duration-300">
                <div class="p-5">
                    <div class="flex items-center mb-3">
                        <i class="fas fa-calendar-alt text-blue-400 mr-2"></i>
                        <h3 class="text-lg font-semibold">{html.escape(k['nama_kegiatan'])}</h3>
                    </div>
                    <div class="flex items-center text-gray-300 mb-2">
                        <i class="fas fa-clock mr-2"></i>
                        <span>{k['tanggal']}</span>
                    </div>
                    <div class="flex items-center text-gray-300 mb-4">
                        <i class="fas fa-tag mr-2"></i>
                        <span>{html.escape(k['jenis_kegiatan'])}</span>
                    </div>
"""
            if already_absen:
                content += """
                    <div class="flex items-center justify-center bg-green-700 text-white py-2 px-4 rounded-md">
                        <i class="fas fa-check-circle mr-2"></i>
                        <span>Sudah Absen</span>
                    </div>
"""
            else:
                content += f"""
                    <a href="/member_absensi?kegiatan_id={k['id']}&member_id={member_id}" class="block text-center bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-md transition duration-300">
                        <i class="fas fa-clipboard-list mr-1"></i> Absen
                    </a>
"""
            content += """
                </div>
            </div>
"""
        content += """
        </div>
"""
    else:
        content += """
        <div class="text-center py-10">
            <i class="fas fa-calendar-times text-gray-500 text-5xl mb-4"></i>
            <p class="text-gray-400 text-lg">Belum ada kegiatan yang terdaftar.</p>
        </div>
"""
    
    content += """
    </div>
"""
    
    return base_template(content, "Dashboard Member", user_role='member', user_id=member_id)

# Add member attendance page
def member_absensi_page(kegiatan_id, member_id):
    kegiatan_data = read_data(KEGIATAN_FILE)
    anggota_data = read_data(ANGGOTA_FILE)
    
    # Find the activity
    kegiatan = None
    for k in kegiatan_data:
        if k['id'] == kegiatan_id:
            kegiatan = k
            break
    
    if not kegiatan:
        return base_template("<div class='bg-red-500 text-white p-4 rounded-lg'>Kegiatan tidak ditemukan</div>")
    
    # Find member
    member = None
    for a in anggota_data:
        if a['id'] == member_id:
            member = a
            break
    
    if not member:
        return base_template("<div class='bg-red-500 text-white p-4 rounded-lg'>Member tidak ditemukan</div>")
    
    status_options = ['Hadir', 'Sakit', 'Izin', 'Alpha', 'Terlambat', 'Pulang Awal']
    
    content = f"""
    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="mb-6">
            <h1 class="text-2xl font-bold mb-2">Absensi Kegiatan</h1>
            <div class="bg-gray-700 rounded-lg p-4">
                <h2 class="text-xl font-semibold text-blue-400">{html.escape(kegiatan['nama_kegiatan'])}</h2>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
                    <div class="flex items-center text-gray-300">
                        <i class="fas fa-calendar-alt mr-2"></i>
                        <span>Tanggal: {kegiatan['tanggal']}</span>
                    </div>
                    <div class="flex items-center text-gray-300">
                        <i class="fas fa-tag mr-2"></i>
                        <span>Jenis: {html.escape(kegiatan['jenis_kegiatan'])}</span>
                    </div>
                    <div class="flex items-center text-gray-300">
                        <i class="fas fa-user mr-2"></i>
                        <span>Member: {html.escape(member['nama'])}</span>
                    </div>
                </div>
            </div>
        </div>

        <form method="POST" action="/simpan_member_absensi" class="bg-gray-700 rounded-lg p-6">
            <input type="hidden" name="kegiatan_id" value="{kegiatan_id}">
            <input type="hidden" name="member_id" value="{member_id}">
            
            <div class="mb-6">
                <label for="status" class="block text-sm font-medium text-gray-300 mb-2">Status Kehadiran</label>
                <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
"""
    for status in status_options:
        content += f"""
                    <div class="flex items-center">
                        <input id="status_{status}" name="status" type="radio" value="{status}" class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-600 bg-gray-600">
                        <label for="status_{status}" class="ml-3 block text-sm font-medium text-gray-300">
                            {status}
                        </label>
                    </div>
"""
    content += """
                </div>
            </div>
            
            <div class="flex flex-col sm:flex-row sm:space-x-4 space-y-4 sm:space-y-0">
                <button type="submit" class="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-3 px-4 rounded-md transition duration-300">
                    <i class="fas fa-save mr-2"></i> Simpan Absensi
                </button>
                <a href="/member_dashboard?member_id={member_id}" class="flex-1 text-center bg-gray-600 hover:bg-gray-700 text-white py-3 px-4 rounded-md transition duration-300">
                    <i class="fas fa-times mr-2"></i> Batal
                </a>
            </div>
        </form>
    </div>
"""
    
    return base_template(content, "Absensi Member", user_role='member', user_id=member_id)

def anggota_page():
    anggota = read_data(ANGGOTA_FILE)
    
    content = """
    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="flex justify-between items-center mb-6">
            <h1 class="text-2xl font-bold">Daftar Anggota Pramuka</h1>
            <a href="/tambah_anggota" class="bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-md transition duration-300">
                <i class="fas fa-plus mr-1"></i> Tambah Anggota
            </a>
        </div>
"""
    
    if anggota:
        content += """
        <div class="overflow-x-auto">
            <table class="min-w-full divide-y divide-gray-700">
                <thead class="bg-gray-700">
                    <tr>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Nama</th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Kelas</th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Angkatan</th>
                    </tr>
                </thead>
                <tbody class="bg-gray-800 divide-y divide-gray-700">
"""
        for a in anggota:
            content += f"""
                    <tr class="hover:bg-gray-750 transition duration-150">
                        <td class="px-6 py-4 whitespace-nowrap">
                            <div class="flex items-center">
                                <div class="flex-shrink-0 h-10 w-10 bg-gray-700 rounded-full flex items-center justify-center">
                                    <i class="fas fa-user text-blue-400"></i>
                                </div>
                                <div class="ml-4">
                                    <div class="text-sm font-medium text-white">{html.escape(a['nama'])}</div>
                                </div>
                            </div>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                            {html.escape(a.get('kelas', ''))}
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                            {html.escape(a.get('angkatan', ''))}
                        </td>
                    </tr>
"""
        content += """
                </tbody>
            </table>
        </div>
"""
    else:
        content += """
        <div class="text-center py-10">
            <i class="fas fa-users text-gray-500 text-5xl mb-4"></i>
            <p class="text-gray-400 text-lg">Belum ada anggota yang terdaftar.</p>
        </div>
"""
    
    content += """
    </div>
"""
    
    return base_template(content, "Daftar Anggota", user_role='admin')

def tambah_anggota_page():
    content = """
    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="mb-6">
            <h1 class="text-2xl font-bold">Tambah Anggota Baru</h1>
            <p class="text-gray-400">Silakan isi form di bawah ini untuk menambahkan anggota baru</p>
        </div>
        
        <form method="POST" action="/simpan_anggota" class="bg-gray-700 rounded-lg p-6">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                <div>
                    <label for="nama" class="block text-sm font-medium text-gray-300 mb-2">Nama Lengkap</label>
                    <div class="relative">
                        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                            <i class="fas fa-user text-gray-500"></i>
                        </div>
                        <input type="text" id="nama" name="nama" required class="bg-gray-600 border border-gray-500 text-white rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full pl-10 p-3">
                    </div>
                </div>
                <div>
                    <label for="kelas" class="block text-sm font-medium text-gray-300 mb-2">Kelas</label>
                    <div class="relative">
                        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                            <i class="fas fa-graduation-cap text-gray-500"></i>
                        </div>
                        <input type="text" id="kelas" name="kelas" class="bg-gray-600 border border-gray-500 text-white rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full pl-10 p-3">
                    </div>
                </div>
                <div>
                    <label for="angkatan" class="block text-sm font-medium text-gray-300 mb-2">Angkatan (56-58)</label>
                    <div class="relative">
                        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                            <i class="fas fa-calendar-alt text-gray-500"></i>
                        </div>
                        <select id="angkatan" name="angkatan" required class="bg-gray-600 border border-gray-500 text-white rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full pl-10 p-3">
                            <option value="">Pilih Angkatan</option>
                            <option value="56">56</option>
                            <option value="57">57</option>
                            <option value="58">58</option>
                        </select>
                    </div>
                </div>
            </div>
            
            <div class="flex flex-col sm:flex-row sm:space-x-4 space-y-4 sm:space-y-0">
                <button type="submit" class="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-3 px-4 rounded-md transition duration-300">
                    <i class="fas fa-save mr-2"></i> Simpan
                </button>
                <a href="/anggota" class="flex-1 text-center bg-gray-600 hover:bg-gray-700 text-white py-3 px-4 rounded-md transition duration-300">
                    <i class="fas fa-times mr-2"></i> Batal
                </a>
            </div>
        </form>
        
        <div class="mt-8 bg-gray-700 rounded-lg p-6">
            <h2 class="text-xl font-bold mb-4">Template Anggota</h2>
            <p class="text-gray-300 mb-4">Format yang digunakan: Nama Anggota, Kelas, Angkatan (56-58)</p>
            
            <div class="mb-4">
                <label for="template_anggota" class="block text-sm font-medium text-gray-300 mb-2">Masukkan data anggota (satu per baris):</label>
                <textarea id="template_anggota" name="template_anggota" rows="5" class="bg-gray-600 border border-gray-500 text-white rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full p-3" placeholder="Contoh:
Budi Santoso, X IPA 1, 56
Ani Wijaya, X IPS 2, 57
Rudi Hermawan, XI IPA 3, 58"></textarea>
            </div>
            
            <button type="button" onclick="processTemplate()" class="bg-green-600 hover:bg-green-700 text-white py-2 px-4 rounded-md transition duration-300">
                <i class="fas fa-file-import mr-2"></i> Proses Template
            </button>
        </div>
    </div>
    
    <script>
        function processTemplate() {
            const templateText = document.getElementById('template_anggota').value;
            if (!templateText.trim()) {
                alert('Silakan masukkan data anggota terlebih dahulu');
                return;
            }
            
            const lines = templateText.trim().split('\\n');
            let validData = [];
            let invalidLines = [];
            
            for (let i = 0; i < lines.length; i++) {
                const line = lines[i].trim();
                if (!line) continue;
                
                const parts = line.split(',');
                if (parts.length === 3) {
                    const nama = parts[0].trim();
                    const kelas = parts[1].trim();
                    const angkatan = parts[2].trim();
                    
                    // Validate angkatan range
                    if (angkatan === '56' || angkatan === '57' || angkatan === '58') {
                        validData.push({nama, kelas, angkatan});
                    } else {
                        invalidLines.push(`Baris ${i+1}: Angkatan harus 56, 57, atau 58`);
                    }
                } else {
                    invalidLines.push(`Baris ${i+1}: Format tidak sesuai (harus: Nama, Kelas, Angkatan)`);
                }
            }
            
            if (invalidLines.length > 0) {
                alert('Beberapa baris tidak valid:\\n' + invalidLines.join('\\n'));
                return;
            }
            
            if (validData.length > 0) {
                // Send data to server
                fetch('/simpan_template_anggota', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({anggota: validData})
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        alert(`Berhasil menambahkan ${validData.length} anggota`);
                        window.location.href = '/anggota';
                    } else {
                        alert('Gagal menambahkan anggota: ' + data.message);
                    }
                })
                .catch(error => {
                    alert('Terjadi kesalahan: ' + error.message);
                });
            } else {
                alert('Tidak ada data valid yang ditemukan');
            }
        }
    </script>
"""
    
    return base_template(content, "Tambah Anggota", user_role='admin')

def kegiatan_page():
    kegiatan = read_data(KEGIATAN_FILE)
    # Sort by date descending
    kegiatan.sort(key=lambda x: x['tanggal'], reverse=True)
    
    content = """
    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="flex justify-between items-center mb-6">
            <h1 class="text-2xl font-bold">Daftar Kegiatan Pramuka</h1>
            <a href="/tambah_kegiatan" class="bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-md transition duration-300">
                <i class="fas fa-plus mr-1"></i> Tambah Kegiatan
            </a>
        </div>
"""
    
    if kegiatan:
        content += """
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
"""
        for k in kegiatan:
            content += f"""
            <div class="bg-gray-700 rounded-lg shadow-md overflow-hidden hover:shadow-lg transition duration-300">
                <div class="p-5">
                    <div class="flex items-center mb-3">
                        <i class="fas fa-calendar-alt text-blue-400 mr-2"></i>
                        <h3 class="text-lg font-semibold">{html.escape(k['nama_kegiatan'])}</h3>
                    </div>
                    <div class="flex items-center text-gray-300 mb-2">
                        <i class="fas fa-clock mr-2"></i>
                        <span>{k['tanggal']}</span>
                    </div>
                    <div class="flex items-center text-gray-300 mb-4">
                        <i class="fas fa-tag mr-2"></i>
                        <span>{html.escape(k['jenis_kegiatan'])}</span>
                    </div>
                    <div class="flex space-x-2">
                        <a href="/absensi?id={k['id']}" class="flex-1 bg-blue-600 hover:bg-blue-700 text-white text-center py-2 px-4 rounded-md transition duration-300">
                            <i class="fas fa-clipboard-list mr-1"></i> Absensi
                        </a>
                        <a href="/laporan?id={k['id']}" class="flex-1 bg-green-600 hover:bg-green-700 text-white text-center py-2 px-4 rounded-md transition duration-300">
                            <i class="fas fa-file-alt mr-1"></i> Laporan
                        </a>
                    </div>
                </div>
            </div>
"""
        content += """
        </div>
"""
    else:
        content += """
        <div class="text-center py-10">
            <i class="fas fa-calendar-times text-gray-500 text-5xl mb-4"></i>
            <p class="text-gray-400 text-lg">Belum ada kegiatan yang terdaftar.</p>
        </div>
"""
    
    content += """
    </div>
"""
    
    return base_template(content, "Daftar Kegiatan", user_role='admin')

def tambah_kegiatan_page():
    content = """
    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="mb-6">
            <h1 class="text-2xl font-bold">Tambah Kegiatan Baru</h1>
            <p class="text-gray-400">Silakan isi form di bawah ini untuk menambahkan kegiatan baru</p>
        </div>
        
        <form method="POST" action="/simpan_kegiatan" class="bg-gray-700 rounded-lg p-6">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                <div>
                    <label for="nama_kegiatan" class="block text-sm font-medium text-gray-300 mb-2">Nama Kegiatan</label>
                    <div class="relative">
                        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                            <i class="fas fa-calendar-alt text-gray-500"></i>
                        </div>
                        <input type="text" id="nama_kegiatan" name="nama_kegiatan" required class="bg-gray-600 border border-gray-500 text-white rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full pl-10 p-3">
                    </div>
                </div>
                <div>
                    <label for="jenis_kegiatan" class="block text-sm font-medium text-gray-300 mb-2">Jenis Kegiatan</label>
                    <div class="relative">
                        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                            <i class="fas fa-tag text-gray-500"></i>
                        </div>
                        <input type="text" id="jenis_kegiatan" name="jenis_kegiatan" required class="bg-gray-600 border border-gray-500 text-white rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full pl-10 p-3">
                    </div>
                </div>
                <div>
                    <label for="tanggal" class="block text-sm font-medium text-gray-300 mb-2">Tanggal Kegiatan</label>
                    <div class="relative">
                        <div class="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                            <i class="fas fa-calendar-alt text-gray-500"></i>
                        </div>
                        <input type="date" id="tanggal" name="tanggal" required class="bg-gray-600 border border-gray-500 text-white rounded-lg focus:ring-blue-500 focus:border-blue-500 block w-full pl-10 p-3">
                    </div>
                </div>
            </div>
            
            <div class="flex flex-col sm:flex-row sm:space-x-4 space-y-4 sm:space-y-0">
                <button type="submit" class="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-3 px-4 rounded-md transition duration-300">
                    <i class="fas fa-save mr-2"></i> Simpan
                </button>
                <a href="/kegiatan" class="flex-1 text-center bg-gray-600 hover:bg-gray-700 text-white py-3 px-4 rounded-md transition duration-300">
                    <i class="fas fa-times mr-2"></i> Batal
                </a>
            </div>
        </form>
    </div>
"""
    
    return base_template(content, "Tambah Kegiatan", user_role='admin')

def absensi_page(kegiatan_id):
    kegiatan_data = read_data(KEGIATAN_FILE)
    anggota_data = read_data(ANGGOTA_FILE)
    absensi_data = read_data(ABSENSI_FILE)
    
    # Find the activity
    kegiatan = None
    for k in kegiatan_data:
        if k['id'] == kegiatan_id:
            kegiatan = k
            break
    
    if not kegiatan:
        return base_template("<div class='bg-red-500 text-white p-4 rounded-lg'>Kegiatan tidak ditemukan</div>")
    
    # Sort members by name
    anggota_data.sort(key=lambda x: x['nama'])
    
    content = f"""
    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="mb-6">
            <h1 class="text-2xl font-bold mb-2">Absensi Kegiatan</h1>
            <div class="bg-gray-700 rounded-lg p-4">
                <h2 class="text-xl font-semibold text-blue-400">{html.escape(kegiatan['nama_kegiatan'])}</h2>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
                    <div class="flex items-center text-gray-300">
                        <i class="fas fa-calendar-alt mr-2"></i>
                        <span>Tanggal: {kegiatan['tanggal']}</span>
                    </div>
                    <div class="flex items-center text-gray-300">
                        <i class="fas fa-tag mr-2"></i>
                        <span>Jenis: {html.escape(kegiatan['jenis_kegiatan'])}</span>
                    </div>
                </div>
            </div>
        </div>

        <form method="POST" action="/simpan_absensi" class="bg-gray-700 rounded-lg p-6">
            <input type="hidden" name="kegiatan_id" value="{kegiatan_id}">
            
            <div class="mb-6">
                <label for="status" class="block text-sm font-medium text-gray-300 mb-2">Status Kehadiran</label>
                <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
"""
    status_options = ['Hadir', 'Sakit', 'Izin', 'Alpha', 'Terlambat', 'Pulang Awal']
    for status in status_options:
        content += f"""
                    <div class="flex items-center">
                        <input id="status_{status}" name="status" type="radio" value="{status}" class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-600 bg-gray-600">
                        <label for="status_{status}" class="ml-3 block text-sm font-medium text-gray-300">
                            {status}
                        </label>
                    </div>
"""
    content += """
                </div>
            </div>
            
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
"""
    for a in anggota_data:
        # Check if member has already submitted attendance for this activity
        already_absen = False
        for absen in absensi_data:
            if absen['kegiatan_id'] == kegiatan_id and absen['anggota_id'] == a['id']:
                already_absen = True
                break
        
        if already_absen:
            content += f"""
                <div class="bg-gray-700 rounded-lg shadow-md overflow-hidden hover:shadow-lg transition duration-300">
                    <div class="p-5">
                        <div class="flex items-center mb-3">
                            <i class="fas fa-user text-blue-400 mr-2"></i>
                            <h3 class="text-lg font-semibold">{html.escape(a['nama'])}</h3>
                        </div>
                        <div class="flex items-center text-gray-300 mb-2">
                            <i class="fas fa-graduation-cap mr-2"></i>
                            <span>{html.escape(a.get('kelas', ''))}</span>
                        </div>
                        <div class="flex items-center text-gray-300 mb-4">
                            <i class="fas fa-calendar-alt mr-2"></i>
                            <span>{html.escape(a.get('angkatan', ''))}</span>
                        </div>
                        <div class="flex items-center justify-center bg-green-700 text-white py-2 px-4 rounded-md">
                            <i class="fas fa-check-circle mr-2"></i>
                            <span>Sudah Absen</span>
                        </div>
                    </div>
                </div>
"""
        else:
            content += f"""
                <div class="bg-gray-700 rounded-lg shadow-md overflow-hidden hover:shadow-lg transition duration-300">
                    <div class="p-5">
                        <div class="flex items-center mb-3">
                            <i class="fas fa-user text-blue-400 mr-2"></i>
                            <h3 class="text-lg font-semibold">{html.escape(a['nama'])}</h3>
                        </div>
                        <div class="flex items-center text-gray-300 mb-2">
                            <i class="fas fa-graduation-cap mr-2"></i>
                            <span>{html.escape(a.get('kelas', ''))}</span>
                        </div>
                        <div class="flex items-center text-gray-300 mb-4">
                            <i class="fas fa-calendar-alt mr-2"></i>
                            <span>{html.escape(a.get('angkatan', ''))}</span>
                        </div>
                        <div class="flex space-x-2">
                            <input type="hidden" name="anggota_id[]" value="{a['id']}">
"""
            for status in status_options:
                content += f"""
                            <input id="status_{a['id']}_{status}" name="status_{a['id']}" type="radio" value="{status}" class="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-600 bg-gray-600">
                            <label for="status_{a['id']}_{status}" class="ml-3 block text-sm font-medium text-gray-300">
                                {status}
                            </label>
"""
            content += """
                        </div>
                    </div>
                </div>
"""
    content += """
            </div>
            
            <div class="flex flex-col sm:flex-row sm:space-x-4 space-y-4 sm:space-y-0">
                <button type="submit" class="flex-1 bg-blue-600 hover:bg-blue-700 text-white py-3 px-4 rounded-md transition duration-300">
                    <i class="fas fa-save mr-2"></i> Simpan Absensi
                </button>
                <a href="/kegiatan" class="flex-1 text-center bg-gray-600 hover:bg-gray-700 text-white py-3 px-4 rounded-md transition duration-300">
                    <i class="fas fa-times mr-2"></i> Batal
                </a>
            </div>
        </form>
    </div>
"""
    
    return base_template(content, "Absensi Kegiatan", user_role='admin')

def laporan_page(kegiatan_id):
    kegiatan_data = read_data(KEGIATAN_FILE)
    anggota_data = read_data(ANGGOTA_FILE)
    absensi_data = read_data(ABSENSI_FILE)
    
    # Find the activity
    kegiatan = None
    for k in kegiatan_data:
        if k['id'] == kegiatan_id:
            kegiatan = k
            break
    
    if not kegiatan:
        return base_template("<div class='bg-red-500 text-white p-4 rounded-lg'>Kegiatan tidak ditemukan</div>")
    
    # Get attendance report for this activity
    absensi_kegiatan = [a for a in absensi_data if a['kegiatan_id'] == kegiatan_id]
    
    # Create a map of member ID to member data for easy lookup
    anggota_map = {a['id']: a for a in anggota_data}
    
    content = f"""
    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="mb-6">
            <h1 class="text-2xl font-bold mb-2">Laporan Kegiatan</h1>
            <div class="bg-gray-700 rounded-lg p-4">
                <h2 class="text-xl font-semibold text-blue-400">{html.escape(kegiatan['nama_kegiatan'])}</h2>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mt-3">
                    <div class="flex items-center text-gray-300">
                        <i class="fas fa-calendar-alt mr-2"></i>
                        <span>Tanggal: {kegiatan['tanggal']}</span>
                    </div>
                    <div class="flex items-center text-gray-300">
                        <i class="fas fa-tag mr-2"></i>
                        <span>Jenis: {html.escape(kegiatan['jenis_kegiatan'])}</span>
                    </div>
                </div>
            </div>
        </div>
"""
    
    if absensi_kegiatan:
        content += """
        <div class="overflow-x-auto bg-gray-700 rounded-lg p-6 mb-6">
            <table class="min-w-full divide-y divide-gray-600">
                <thead class="bg-gray-600">
                    <tr>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Nama</th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Kelas</th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Angkatan</th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Status</th>
                        <th scope="col" class="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Waktu Absen</th>
                    </tr>
                </thead>
                <tbody class="bg-gray-700 divide-y divide-gray-600">
"""
        for absen in absensi_kegiatan:
            anggota = anggota_map.get(absen['anggota_id'], {})
            content += f"""
                    <tr class="hover:bg-gray-650 transition duration-150">
                        <td class="px-6 py-4 whitespace-nowrap">
                            <div class="flex items-center">
                                <div class="flex-shrink-0 h-10 w-10 bg-gray-600 rounded-full flex items-center justify-center">
                                    <i class="fas fa-user text-blue-400"></i>
                                </div>
                                <div class="ml-4">
                                    <div class="text-sm font-medium text-white">{html.escape(anggota.get('nama', 'Tidak ditemukan'))}</div>
                                </div>
                            </div>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                            {html.escape(anggota.get('kelas', ''))}
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                            {html.escape(anggota.get('angkatan', ''))}
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-blue-800 text-blue-100">
                                {html.escape(absen['status'])}
                            </span>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-300">
                            {absen['waktu_absen']}
                        </td>
                    </tr>
"""
        content += """
                </tbody>
            </table>
        </div>
"""
    else:
        content += """
        <div class="bg-gray-700 rounded-lg p-10 text-center mb-6">
            <i class="fas fa-file-alt text-gray-500 text-5xl mb-4"></i>
            <p class="text-gray-400 text-lg">Belum ada data absensi untuk kegiatan ini.</p>
        </div>
"""
    
    content += f"""
        <div class="flex flex-col sm:flex-row sm:space-x-4 space-y-4 sm:space-y-0">
            <a href="/kegiatan" class="flex-1 text-center bg-gray-600 hover:bg-gray-700 text-white py-3 px-4 rounded-md transition duration-300">
                <i class="fas fa-arrow-left mr-2"></i> Kembali
            </a>
            <a href="/absensi?id={kegiatan_id}" class="flex-1 text-center bg-blue-600 hover:bg-blue-700 text-white py-3 px-4 rounded-md transition duration-300">
                <i class="fas fa-edit mr-2"></i> Edit Absensi
            </a>
        </div>
    </div>
"""
    
    return base_template(content, "Laporan Kegiatan", user_role='admin')

# Add admin summary report page
def rekap_admin_page():
    kegiatan_data = read_data(KEGIATAN_FILE)
    anggota_data = read_data(ANGGOTA_FILE)
    absensi_data = read_data(ABSENSI_FILE)
    
    # Sort activities by date descending
    kegiatan_data.sort(key=lambda x: x['tanggal'], reverse=True)
    
    content = """
    <div class="bg-gray-800 rounded-lg shadow-xl p-6">
        <div class="mb-6">
            <h1 class="text-2xl font-bold">Rekap Kegiatan (Admin View)</h1>
            <p class="text-gray-400">Ringkasan kehadiran untuk semua kegiatan</p>
        </div>
"""
    
    if kegiatan_data:
        for k in kegiatan_data:
            content += f"""
        <div class="bg-gray-700 rounded-lg shadow-md overflow-hidden mb-6 hover:shadow-lg transition duration-300">
            <div class="p-5 border-b border-gray-600">
                <div class="flex flex-col md:flex-row md:items-center md:justify-between">
                    <div>
                        <h3 class="text-lg font-semibold text-blue-400">{html.escape(k['nama_kegiatan'])}</h3>
                        <div class="flex flex-col md:flex-row md:items-center mt-2">
                            <div class="flex items-center text-gray-300 mr-4">
                                <i class="fas fa-calendar-alt mr-2"></i>
                                <span>{k['tanggal']}</span>
                            </div>
                            <div class="flex items-center text-gray-300 mt-1 md:mt-0">
                                <i class="fas fa-tag mr-2"></i>
                                <span>{html.escape(k['jenis_kegiatan'])}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            
            <div class="p-5">
                <h4 class="text-md font-medium mb-3">Rekap Kehadiran:</h4>
"""
            # Count attendance for this activity
            absensi_kegiatan = [a for a in absensi_data if a['kegiatan_id'] == k['id']]
            
            # Create summary
            summary = {}
            for absen in absensi_kegiatan:
                status = absen['status']
                if status in summary:
                    summary[status] += 1
                else:
                    summary[status] = 1
            
            if summary:
                content += """
                <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3 mb-4">
"""
                status_colors = {
                    'Hadir': 'bg-green-800',
                    'Sakit': 'bg-yellow-800',
                    'Izin': 'bg-blue-800',
                    'Alpha': 'bg-red-800',
                    'Terlambat': 'bg-purple-800',
                    'Pulang Awal': 'bg-indigo-800'
                }
                
                for status, count in summary.items():
                    color_class = status_colors.get(status, 'bg-gray-800')
                    content += f"""
                    <div class="{color_class} rounded-lg p-3 text-center">
                        <div class="text-sm text-gray-300">{status}</div>
                        <div class="text-xl font-bold">{count}</div>
                    </div>
"""
                content += """
                </div>
"""
            else:
                content += """
                <div class="bg-gray-600 rounded-lg p-4 text-center">
                    <i class="fas fa-info-circle text-gray-400 mr-2"></i>
                    <span class="text-gray-400">Belum ada data absensi untuk kegiatan ini.</span>
                </div>
"""
            
            content += f"""
                <div class="mt-4">
                    <a href="/laporan?id={k['id']}" class="inline-flex items-center bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-md transition duration-300">
                        <i class="fas fa-file-alt mr-2"></i> Detail Laporan
                    </a>
                </div>
            </div>
        </div>
"""
    else:
        content += """
        <div class="bg-gray-700 rounded-lg p-10 text-center">
            <i class="fas fa-calendar-times text-gray-500 text-5xl mb-4"></i>
            <p class="text-gray-400 text-lg">Belum ada kegiatan yang terdaftar.</p>
        </div>
"""
    
    content += """
    </div>
"""
    
    return base_template(content, "Rekap Admin", user_role='admin')

# HTTP Request Handler
class AbsensiHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query_params = parse_qs(parsed_path.query)
        
        # Check if user is logged in (simplified session management)
        user_role = None
        user_id = None
        if 'Cookie' in self.headers:
            cookies = self.headers['Cookie']
            if 'role=admin' in cookies:
                user_role = 'admin'
            elif 'member_id=' in cookies:
                user_role = 'member'
                # Extract member_id from cookie
                for cookie in cookies.split(';'):
                    if 'member_id=' in cookie:
                        try:
                            user_id = int(cookie.split('=')[1])
                        except:
                            pass
        
        # Parse kegiatan_id and member_id from query parameters
        kegiatan_id = None
        member_id = None
        if 'id' in query_params:
            try:
                kegiatan_id = int(query_params['id'][0])
            except (ValueError, IndexError):
                pass
        if 'kegiatan_id' in query_params:
            try:
                kegiatan_id = int(query_params['kegiatan_id'][0])
            except (ValueError, IndexError):
                pass
        if 'member_id' in query_params:
            try:
                member_id = int(query_params['member_id'][0])
            except (ValueError, IndexError):
                pass
        
        # Route handling
        if path == '/':
            if user_role == 'admin':
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(index_page().encode())
            elif user_role == 'member':
                self.send_response(302)
                self.send_header('Location', f'/member_dashboard?member_id={user_id}')
                self.end_headers()
            else:
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(login_page().encode())
        elif path == '/login':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(login_page().encode())
        elif path == '/logout':
            self.send_response(302)
            self.send_header('Location', '/')
            self.send_header('Set-Cookie', 'role=; expires=Thu, 01 Jan 1970 00:00:00 GMT')
            self.send_header('Set-Cookie', 'member_id=; expires=Thu, 01 Jan 1970 00:00:00 GMT')
            self.end_headers()
        elif path == '/member_dashboard' and user_role == 'member':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(member_dashboard_page(member_id).encode())
        elif path == '/member_absensi' and user_role == 'member':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(member_absensi_page(kegiatan_id, member_id).encode())
        elif path == '/anggota' and user_role == 'admin':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(anggota_page().encode())
        elif path == '/tambah_anggota' and user_role == 'admin':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(tambah_anggota_page().encode())
        elif path == '/kegiatan' and user_role == 'admin':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(kegiatan_page().encode())
        elif path == '/tambah_kegiatan' and user_role == 'admin':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(tambah_kegiatan_page().encode())
        elif path == '/absensi' and kegiatan_id is not None and user_role == 'admin':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(absensi_page(kegiatan_id).encode())
        elif path == '/laporan' and kegiatan_id is not None and user_role == 'admin':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(laporan_page(kegiatan_id).encode())
        elif path == '/rekap_admin' and user_role == 'admin':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(rekap_admin_page().encode())
        else:
            # If user is not authorized for the page, redirect to login
            if user_role is None and path not in ['/', '/login']:
                self.send_response(302)
                self.send_header('Location', '/')
                self.end_headers()
            else:
                self.send_response(404)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(base_template("<h1>Halaman tidak ditemukan</h1>", user_role=user_role, user_id=user_id).encode())
    
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        if self.path == '/simpan_template_anggota':
            # Handle template member addition
            try:
                import json
                form_data = json.loads(post_data)
                anggota_list = form_data.get('anggota', [])
                
                if anggota_list:
                    anggota_data = read_data(ANGGOTA_FILE)
                    for anggota in anggota_list:
                        new_anggota = {
                            'id': get_next_id(anggota_data),
                            'nama': anggota['nama'],
                            'kelas': anggota['kelas'],
                            'angkatan': anggota['angkatan']
                        }
                        anggota_data.append(new_anggota)
                    
                    write_data(ANGGOTA_FILE, anggota_data)
                    
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'success': True, 'message': 'Anggota berhasil ditambahkan'}).encode())
                else:
                    self.send_response(400)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({'success': False, 'message': 'Tidak ada data anggota'}).encode())
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': False, 'message': str(e)}).encode())
            return
        
        parsed_data = parse_qs(post_data)
        
        # Convert parsed_data to a more usable format
        form_data = {key: value[0] if value else '' for key, value in parsed_data.items()}
        
        if self.path == '/login':
            username = form_data.get('username', '')
            password = form_data.get('password', '')
            
            # Check admin credentials
            admin_data = read_data(ADMIN_FILE)
            admin = None
            for a in admin_data:
                if a['username'] == username and a['password'] == password:
                    admin = a
                    break
            
            if admin:
                # Admin login successful
                self.send_response(302)
                self.send_header('Location', '/')
                self.send_header('Set-Cookie', 'role=admin')
                self.end_headers()
            else:
                # Check member credentials (for simplicity, using member ID as both username and password)
                anggota_data = read_data(ANGGOTA_FILE)
                member = None
                for m in anggota_data:
                    # For simplicity, we'll use member ID as both username and password
                    if str(m['id']) == username and str(m['id']) == password:
                        member = m
                        break
                
                if member:
                    # Member login successful
                    self.send_response(302)
                    self.send_header('Location', f'/member_dashboard?member_id={member["id"]}')
                    self.send_header('Set-Cookie', f'member_id={member["id"]}')
                    self.end_headers()
                else:
                    # Login failed
                    self.send_response(302)
                    self.send_header('Location', '/')
                    self.end_headers()
        elif self.path == '/simpan_anggota' and 'Cookie' in self.headers and 'role=admin' in self.headers['Cookie']:
            # Save member
            anggota_data = read_data(ANGGOTA_FILE)
            new_anggota = {
                'id': get_next_id(anggota_data),
                'nama': form_data.get('nama', ''),
                'kelas': form_data.get('kelas', ''),
                'angkatan': form_data.get('angkatan', '')
            }
            anggota_data.append(new_anggota)
            write_data(ANGGOTA_FILE, anggota_data)
            
            # Redirect to anggota page
            self.send_response(302)
            self.send_header('Location', '/anggota')
            self.end_headers()
        elif self.path == '/simpan_kegiatan' and 'Cookie' in self.headers and 'role=admin' in self.headers['Cookie']:
            # Save activity
            kegiatan_data = read_data(KEGIATAN_FILE)
            new_kegiatan = {
                'id': get_next_id(kegiatan_data),
                'nama_kegiatan': form_data.get('nama_kegiatan', ''),
                'tanggal': form_data.get('tanggal', ''),
                'jenis_kegiatan': form_data.get('jenis_kegiatan', '')
            }
            kegiatan_data.append(new_kegiatan)
            write_data(KEGIATAN_FILE, kegiatan_data)
            
            # Redirect to kegiatan page
            self.send_response(302)
            self.send_header('Location', '/kegiatan')
            self.end_headers()
        elif self.path == '/simpan_absensi' and 'Cookie' in self.headers and 'role=admin' in self.headers['Cookie']:
            # Save attendance (admin version)
            kegiatan_id = int(form_data.get('kegiatan_id', 0))
            absensi_data = read_data(ABSENSI_FILE)
            
            # Remove existing attendance for this activity
            absensi_data = [a for a in absensi_data if a['kegiatan_id'] != kegiatan_id]
            
            # Add new attendance records
            waktu_absen = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for key, value in form_data.items():
                if key.startswith('status_') and value:
                    try:
                        anggota_id = int(key.split('_')[1])
                        new_absen = {
                            'id': get_next_id(absensi_data),
                            'anggota_id': anggota_id,
                            'kegiatan_id': kegiatan_id,
                            'status': value,
                            'waktu_absen': waktu_absen
                        }
                        absensi_data.append(new_absen)
                    except (ValueError, IndexError):
                        pass
            
            write_data(ABSENSI_FILE, absensi_data)
            
            # Redirect to report page
            self.send_response(302)
            self.send_header('Location', f'/laporan?id={kegiatan_id}')
            self.end_headers()
        elif self.path == '/simpan_member_absensi':
            # Save attendance (member version)
            kegiatan_id = int(form_data.get('kegiatan_id', 0))
            member_id = int(form_data.get('member_id', 0))
            status = form_data.get('status', '')
            
            # Check if member has already submitted attendance for this activity
            absensi_data = read_data(ABSENSI_FILE)
            already_exists = False
            for absen in absensi_data:
                if absen['kegiatan_id'] == kegiatan_id and absen['anggota_id'] == member_id:
                    already_exists = True
                    break
            
            if not already_exists and status:
                waktu_absen = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                new_absen = {
                    'id': get_next_id(absensi_data),
                    'anggota_id': member_id,
                    'kegiatan_id': kegiatan_id,
                    'status': status,
                    'waktu_absen': waktu_absen
                }
                absensi_data.append(new_absen)
                write_data(ABSENSI_FILE, absensi_data)
            
            # Redirect to member dashboard
            self.send_response(302)
            self.send_header('Location', f'/member_dashboard?member_id={member_id}')
            self.end_headers()
        else:
            self.send_response(404)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(base_template("<h1>Halaman tidak ditemukan</h1>").encode())

# Main function
def main():
    init_data()
    
    port = 8000
    server = HTTPServer(('', port), AbsensiHandler)
    print(f"Server berjalan di http://localhost:{port}")
    print("Tekan Ctrl+C untuk menghentikan server")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan")
        server.shutdown()

if __name__ == '__main__':
    main()