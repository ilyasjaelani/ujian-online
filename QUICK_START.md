# 🚀 QUICK START GUIDE

## ⚡ 5 Menit Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Buat Folder (Jika Belum Ada)
```bash
mkdir soal_bank
mkdir hasil_ujian
```

### Step 3: Copy File Contoh Bank Soal
```bash
cp soal_pag_example.json soal_bank/PAG.json
cp soal_pan_example.json soal_bank/PAN.json
```

### Step 4: Jalankan Server
```bash
python app.py
```

### Step 5: Buka di Browser
```
http://localhost:5000/index.html
```

✅ **Done! Sistem ujian siap digunakan!**

---

## 📚 Menambah Mata Pelajaran Baru

### Cara 1: Manual (File Copy)

1. Buat file `soal_mtk.json` dengan struktur:
```json
{
  "code": "MTK",
  "name": "Matematika",
  "description": "Ujian Matematika Kelas 2 SD Semester Genap",
  "icon": "🔢",
  "questions": [
    {
      "id": 1,
      "type": "multiple",
      "text": "Soal pertama...",
      "options": [
        {"text": "Opsi A", "correct": true},
        {"text": "Opsi B", "correct": false}
      ]
    }
  ]
}
```

2. Copy ke folder `soal_bank/`:
```bash
cp soal_mtk.json soal_bank/MTK.json
```

3. Refresh browser - mata pelajaran baru akan muncul!

### Cara 2: Pakai Admin Tool

```bash
python admin_tool.py
# Pilih menu: 4 (Import Bank Soal dari File JSON)
```

### Cara 3: Via API

```bash
curl -X POST http://localhost:5000/api/admin/soal/upload \
  -H "Content-Type: application/json" \
  -d @soal_mtk.json
```

---

## 🔍 Format Bank Soal

### Pilihan Ganda (Multiple Choice)
```json
{
  "id": 1,
  "type": "multiple",
  "text": "Pertanyaan di sini?",
  "category": "Topik/Kategori",
  "options": [
    {"text": "Pilihan 1", "correct": true},
    {"text": "Pilihan 2", "correct": false},
    {"text": "Pilihan 3", "correct": false}
  ]
}
```

### Isian Singkat (Essay)
```json
{
  "id": 41,
  "type": "essay",
  "text": "Isi titik-titik: Ibukota Indonesia adalah ____",
  "category": "Geografi",
  "correctAnswer": "jakarta"
}
```

**Tips:**
- `id`: Harus unik per soal
- `type`: "multiple" atau "essay"
- Minimal 1 opsi dengan `"correct": true` untuk multiple choice
- `correctAnswer` untuk essay bisa typo sedikit (pakai fuzzy matching)

---

## 📊 Melihat Hasil Ujian

### Hasil tersimpan di: `hasil_ujian/`

Setiap file adalah 1 hasil ujian dengan format:
```
hasil_ujian/
├── 550e8400-e29b-41d4-a716-446655440000.json
├── 550e8400-e29b-41d4-a716-446655440001.json
└── ...
```

### Lihat Semua Hasil:
```bash
python admin_tool.py
# Pilih menu: 6 (Export Hasil Ujian)
```

File akan diexport ke `hasil_ujian_summary_YYYYMMDD_HHMMSS.json`

---

## 🐳 Jalankan dengan Docker

### Jika sudah install Docker:

```bash
docker-compose up -d
```

Server otomatis berjalan di `http://localhost:5000`

Stop server:
```bash
docker-compose down
```

---

## 🛠️ Troubleshooting

### Q: Port 5000 sudah dipakai
**A:** Ubah port di `app.py`:
```python
app.run(host='0.0.0.0', port=5001)  # Ganti ke 5001
```

### Q: Soal tidak muncul
**A:** Pastikan:
- File ada di `soal_bank/`
- Nama file uppercase: `MTK.json` bukan `mtk.json`
- JSON format benar (buka pakai JSON validator)
- Restart server setelah tambah file

### Q: Jawaban essay selalu salah
**A:** Cek capitalization & typo di `correctAnswer`:
```json
"correctAnswer": "Jakarta"  // Uppercase J
```

Atau ubah tolerance fuzzy matching di `app.py`:
```python
tolerance=0.9  # Lebih strict (90%)
tolerance=0.7  # Lebih lenient (70%)
```

### Q: File tidak bisa upload via API
**A:** Pastikan JSON valid:
```bash
# Test JSON validity
python -m json.tool soal_mtk.json
```

---

## 📈 Scaling & Performance

### Untuk 100+ siswa:
1. Gunakan Gunicorn dengan multiple workers:
```bash
gunicorn -w 8 -b 0.0.0.0:5000 app:app
```

2. Atau pakai Docker + load balancer:
```bash
docker-compose up -d --scale ujian-api=3
```

### Backup data:
```bash
# Backup hasil ujian
cp -r hasil_ujian hasil_ujian_backup_$(date +%Y%m%d)

# Backup bank soal
cp -r soal_bank soal_bank_backup_$(date +%Y%m%d)
```

---

## 📚 Struktur Folder Final

```
ujian-online/
├── app.py                    # Backend
├── index.html                # Frontend
├── api_client.js             # Frontend JS
├── admin_tool.py             # Admin tools
├── requirements.txt          # Python packages
├── Dockerfile                # Docker config
├── docker-compose.yml        # Docker compose
├── README.md                 # Full documentation
├── QUICK_START.md           # File ini
│
├── soal_bank/               # Bank soal
│   ├── PAG.json             # Pendidikan Agama Islam
│   ├── PAN.json             # Pendidikan Pancasila
│   ├── MTK.json             # Matematika
│   └── ...
│
├── hasil_ujian/             # Hasil ujian
│   ├── 550e8400-e29b-...json
│   ├── 550e8400-e29b-...json
│   └── ...
│
└── soal_bank_backup_20240115/
```

---

## 🎯 Fitur-Fitur

✅ **Multi-Pelajaran**: Support banyak mata pelajaran  
✅ **Dynamic Loading**: Soal dimuat dari JSON files  
✅ **Auto-Grading**: Otomatis hitung skor  
✅ **Smart Checking**: Fuzzy matching untuk essay  
✅ **Review Answers**: Lihat jawaban benar/salah  
✅ **Responsive Design**: Desktop & Mobile  
✅ **Scalable Architecture**: Mudah ditambah fitur  

---

## 📞 Tips & Tricks

### 1. Membuat Bank Soal Cepat
Copy template soal_pag_example.json, ubah code & name:
```bash
cp soal_pag_example.json soal_bhs.json
# Edit: code: "BHS", name: "Bahasa Indonesia"
# Edit: soal-soalnya
cp soal_bhs.json soal_bank/BHS.json
```

### 2. Export Hasil dalam Format CSV
```python
import json
import csv

# Script untuk convert hasil ujian ke CSV
# (Anda bisa tambahkan ke admin_tool.py)
```

### 3. Offline Mode
Download `index.html` & `api_client.js`, jalankan di server lokal, atau buka file langsung (tapi backend harus tetap jalan).

### 4. Custom Styling
Edit di `index.html` tag `<style>` untuk ubah warna, font, dll.

### 5. Tambah Fitur
Struktur code sudah modular, mudah tambah:
- Timer ujian
- Shuffle soal
- Categories filter
- Student authentication
- Leaderboard
- dll

---

## 🚀 Selanjutnya

Setelah siap, Anda bisa:
1. Deploy ke cloud (Heroku, Digital Ocean, AWS)
2. Tambah database (PostgreSQL) untuk results
3. Tambah authentication (login siswa)
4. Buat dashboard untuk guru
5. Mobile app (React Native/Flutter)

Dokumentasi lengkap ada di **README.md**

---

**Happy Testing! 🎓✨**
