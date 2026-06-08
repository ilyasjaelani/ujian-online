# Sistem Ujian Online - Dokumentasi Lengkap

## 📋 Daftar Isi
1. [Overview](#overview)
2. [Arsitektur Sistem](#arsitektur-sistem)
3. [Instalasi](#instalasi)
4. [Konfigurasi](#konfigurasi)
5. [API Documentation](#api-documentation)
6. [Format Bank Soal](#format-bank-soal)
7. [Upload Bank Soal](#upload-bank-soal)
8. [Deployment](#deployment)
9. [Troubleshooting](#troubleshooting)

---

## 📊 Overview

Sistem Ujian Online adalah aplikasi web untuk ujian semester dengan arsitektur microservice yang scalable. Fitur utama:

✅ **Multi-pelajaran**: Support banyak mata pelajaran  
✅ **Dinamis**: Tidak ada hardcoding, mudah tambah soal  
✅ **Fleksibel**: Support soal pilihan ganda & isian singkat  
✅ **Scalable**: Microservice architecture dengan Python Flask  
✅ **User-friendly**: Frontend responsive untuk mobile & desktop  
✅ **Intelligent**: Fuzzy matching untuk essay answers  

---

## 🏗️ Arsitektur Sistem

### Komponen Utama:

```
┌─────────────────────────────────────────┐
│        Frontend (HTML + JavaScript)      │
│  - index.html (UI)                      │
│  - api_client.js (API Client)           │
└──────────────┬──────────────────────────┘
               │ HTTP/REST
               ▼
┌─────────────────────────────────────────┐
│     Backend (Flask + Python)            │
│  - app.py (Main Application)            │
│  - soal_bank/ (JSON Database)           │
│  - hasil_ujian/ (Results Storage)       │
└──────────────┬──────────────────────────┘
               │
               ▼
        File System (JSON)
```

### Folder Structure:

```
.
├── app.py                    # Backend Flask application
├── index.html               # Frontend HTML
├── api_client.js            # Frontend API client
├── requirements.txt         # Python dependencies
├── soal_bank/               # Bank soal (auto-created)
│   ├── PAG.json            # Pendidikan Agama Islam
│   ├── PAN.json            # Pendidikan Pancasila
│   └── MTK.json            # Matematika (example)
├── hasil_ujian/            # Hasil ujian (auto-created)
│   └── {ujian_id}.json
└── README.md
```

---

## 💻 Instalasi

### Prerequisites:
- Python 3.8+
- pip (Python package manager)
- Browser modern (Chrome, Firefox, Safari, Edge)

### Step-by-Step Installation:

1. **Clone/Download Project Files**
```bash
# Create project directory
mkdir ujian-online
cd ujian-online
```

2. **Setup Virtual Environment (Recommended)**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install Dependencies**
```bash
pip install -r requirements.txt
```

4. **Create Required Folders**
```bash
mkdir soal_bank
mkdir hasil_ujian
```

5. **Add Sample Bank Soal**
```bash
# Copy soal_pag_example.json ke soal_bank/PAG.json
# Copy soal_pan_example.json ke soal_bank/PAN.json
```

6. **Run Backend Server**
```bash
python app.py
```

Server akan berjalan di `http://localhost:5000`

7. **Open Frontend**
```
Buka browser dan akses: http://localhost:5000/index.html
atau
Buka file index.html langsung (perlu local server untuk production)
```

---

## ⚙️ Konfigurasi

### API Configuration (app.py):

```python
# Default settings
SOAL_DIR = 'soal_bank'          # Folder bank soal
HASIL_DIR = 'hasil_ujian'       # Folder hasil ujian
DEBUG = True                     # Debug mode
HOST = '0.0.0.0'               # Listen on all interfaces
PORT = 5000                     # Port server
```

### Frontend Configuration (api_client.js):

```javascript
// Change if backend on different server
const API_BASE_URL = 'http://localhost:5000/api';
```

---

## 🔌 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### 1. Health Check
```
GET /health
Response:
{
  "status": "ok",
  "message": "Ujian API is running",
  "timestamp": "2024-01-15T10:30:00"
}
```

#### 2. Get All Subjects
```
GET /subjects
Response:
{
  "status": "success",
  "count": 2,
  "data": [
    {
      "code": "PAG",
      "name": "Pendidikan Agama Islam",
      "total_soal": 50,
      "icon": "📖"
    },
    {
      "code": "PAN",
      "name": "Pendidikan Pancasila",
      "total_soal": 50,
      "icon": "🇮🇩"
    }
  ]
}
```

#### 3. Get Subject Info
```
GET /subjects/{code}
Example: GET /subjects/PAG

Response:
{
  "status": "success",
  "data": {
    "code": "PAG",
    "name": "Pendidikan Agama Islam",
    "description": "Ujian PAG...",
    "icon": "📖",
    "total_soal": 50
  }
}
```

#### 4. Get Questions (Safe - No Answers)
```
GET /subjects/{code}/soal
Example: GET /subjects/PAG

Response:
{
  "status": "success",
  "data": {
    "subject_code": "PAG",
    "subject_name": "Pendidikan Agama Islam",
    "total_soal": 50,
    "questions": [
      {
        "id": 1,
        "type": "multiple",
        "text": "1. Kerja keras adalah....",
        "category": "Kerja Keras dan Rendah Hati",
        "options": [
          {"text": "bekerja sungguh-sungguh"},
          {"text": "bermalas-malasan"},
          {"text": "bermain terus"}
        ]
      }
    ]
  }
}
```

#### 5. Submit Exam
```
POST /ujian/submit/{code}
Example: POST /ujian/submit/PAG

Request Body:
{
  "answers": {
    "1": 0,        // Question ID: Option Index
    "2": 1,
    "41": "sungguh-sungguh"  // For essay questions
  },
  "student_name": "Nama Siswa"
}

Response:
{
  "status": "success",
  "data": {
    "ujian_id": "uuid-string",
    "subject_code": "PAG",
    "subject_name": "Pendidikan Agama Islam",
    "score": 85,
    "correct": 42,
    "wrong": 8,
    "unanswered": 0,
    "total": 50,
    "feedback": {
      "level": "excellent",
      "title": "Luar Biasa!",
      "message": "Nilai Anda sangat baik...",
      "emoji": "🎉"
    }
  }
}
```

#### 6. Get Exam Result
```
GET /ujian/{ujian_id}
Example: GET /ujian/abc-123-def

Response:
{
  "status": "success",
  "data": {
    "ujian_id": "abc-123-def",
    "subject_code": "PAG",
    "subject_name": "Pendidikan Agama Islam",
    "student_name": "Nama Siswa",
    "timestamp": "2024-01-15T10:35:00",
    "score": {
      "correct": 42,
      "wrong": 8,
      "unanswered": 0,
      "total": 50,
      "percentage": 85,
      "details": [...]
    },
    "feedback": {...}
  }
}
```

#### 7. Get Review (Detail Jawaban)
```
POST /ujian/{code}/review

Request Body:
{
  "answers": {
    "1": 0,
    "2": 1,
    "41": "sungguh-sungguh"
  }
}

Response:
{
  "status": "success",
  "data": {
    "subject_code": "PAG",
    "review_items": [
      {
        "question_id": "1",
        "question_text": "1. Kerja keras adalah....",
        "question_type": "multiple",
        "user_answer": "0",
        "is_correct": true,
        "is_answered": true,
        "options": [...]
      }
    ]
  }
}
```

#### 8. Upload Bank Soal (Admin)
```
POST /admin/soal/upload

Request Body:
{
  "code": "MTK",
  "name": "Matematika",
  "description": "Ujian Matematika Kelas 2 SD",
  "icon": "🔢",
  "questions": [
    {
      "id": 1,
      "type": "multiple",
      "text": "Soal...",
      "options": [
        {"text": "Opsi 1", "correct": true},
        {"text": "Opsi 2", "correct": false}
      ]
    }
  ]
}

Response:
{
  "status": "success",
  "message": "Subject MTK uploaded successfully",
  "data": {
    "subject_code": "MTK",
    "total_soal": 40
  }
}
```

#### 9. Delete Bank Soal (Admin)
```
DELETE /admin/soal/{code}
Example: DELETE /admin/soal/MTK

Response:
{
  "status": "success",
  "message": "Subject MTK deleted successfully"
}
```

---

## 📝 Format Bank Soal

### Struktur JSON Bank Soal:

```json
{
  "code": "PAG",
  "name": "Pendidikan Agama Islam",
  "description": "Ujian Pendidikan Agama Islam - Kelas 2 SD Semester Genap",
  "icon": "📖",
  "questions": [
    {
      "id": 1,
      "type": "multiple",
      "category": "Kerja Keras dan Rendah Hati",
      "text": "1. Kerja keras adalah....",
      "options": [
        {
          "text": "bekerja sungguh-sungguh",
          "correct": true
        },
        {
          "text": "bermalas-malasan",
          "correct": false
        },
        {
          "text": "bermain terus",
          "correct": false
        }
      ]
    },
    {
      "id": 41,
      "type": "essay",
      "category": "Kerja Keras dan Rendah Hati",
      "text": "41. Kerja keras artinya bekerja dengan ____________________.",
      "correctAnswer": "sungguh-sungguh"
    }
  ]
}
```

### Field Explanation:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| code | string | ✅ | Kode unik mata pelajaran (uppercase, contoh: PAG, MTK) |
| name | string | ✅ | Nama lengkap mata pelajaran |
| description | string | ❌ | Deskripsi ujian |
| icon | string | ❌ | Emoji untuk tampilan (default: 📖) |
| questions | array | ✅ | Array soal |
| id | number | ✅ | ID unik soal |
| type | string | ✅ | "multiple" atau "essay" |
| category | string | ❌ | Kategori/topik soal |
| text | string | ✅ | Teks pertanyaan |
| options | array | ✅ (for multiple) | Array pilihan jawaban |
| text | string | ✅ | Teks opsi |
| correct | boolean | ✅ | Apakah opsi ini benar? |
| correctAnswer | string | ✅ (for essay) | Jawaban yang benar untuk essay |

---

## 📤 Upload Bank Soal

### Method 1: Copy File ke Folder (Rekomendasi untuk Development)

1. Buat file JSON dengan format di atas
2. Simpan dengan nama `{CODE}.json` di folder `soal_bank/`
3. Contoh: `soal_bank/MTK.json`

### Method 2: Via API (Rekomendasi untuk Production)

```bash
curl -X POST http://localhost:5000/api/admin/soal/upload \
  -H "Content-Type: application/json" \
  -d @soal_mtk.json
```

### Method 3: Python Script

```python
import requests
import json

api_url = 'http://localhost:5000/api/admin/soal/upload'

with open('soal_mtk.json', 'r', encoding='utf-8') as f:
    soal_data = json.load(f)

response = requests.post(api_url, json=soal_data)
print(response.json())
```

---

## 🚀 Deployment

### Option 1: Local Development

```bash
python app.py
# Server runs on http://localhost:5000
```

### Option 2: Using Gunicorn (Production)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Option 3: Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Run:
```bash
docker build -t ujian-online .
docker run -p 5000:5000 -v $(pwd)/soal_bank:/app/soal_bank ujian-online
```

### Option 4: Cloud Deployment (Heroku)

1. Create `Procfile`:
```
web: gunicorn app:app
```

2. Deploy:
```bash
heroku create ujian-online
git push heroku main
```

---

## 🔧 Troubleshooting

### Problem: CORS Error

**Solution:** Flask sudah include CORS, tapi pastikan frontend URL ada di whitelist.

```python
# app.py
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:3000"]}})
```

### Problem: Bank Soal Tidak Terload

**Solution:** 
- Pastikan file ada di folder `soal_bank/`
- Nama file harus `{CODE}.json` (uppercase)
- Format JSON harus valid
- Restart server setelah tambah file

### Problem: Jawaban Essay Tidak Benar Padahal Sama

**Solution:** Sistem pakai fuzzy matching (80% kesamaan default).
Ubah tolerance di `check_essay_answer()`:

```python
def check_essay_answer(user_answer, correct_answer, tolerance=0.8):
    # tolerance=0.8 artinya 80% kesamaan
    # Naikkan ke 0.9 untuk lebih strict
```

### Problem: Port 5000 Sudah Dipakai

**Solution:**
```bash
# Change port
python app.py  # Modify in app.py: port=5001
```

Atau cari & stop process yang pakai port 5000:
```bash
# Windows
netstat -ano | findstr :5000

# macOS/Linux
lsof -i :5000
```

---

## 📚 Contoh Workflow

### 1. Setup Awal

```bash
python -m venv venv
source venv/bin/activate  # atau venv\Scripts\activate (Windows)
pip install -r requirements.txt
mkdir soal_bank
mkdir hasil_ujian
python app.py
```

### 2. Add Bank Soal

```bash
# Copy contoh file
cp soal_pag_example.json soal_bank/PAG.json
cp soal_pan_example.json soal_bank/PAN.json
```

### 3. Buka di Browser

```
http://localhost:5000/index.html
```

### 4. Siswa Ujian

- Pilih mata pelajaran
- Jawab soal
- Klik Selesai
- Lihat hasil & review

### 5. Add Mata Pelajaran Baru

```bash
# Create soal_mtk.json dengan format yang benar
# Copy ke soal_bank/MTK.json
# Atau gunakan API untuk upload
```

---

## 📞 Support & Maintenance

### Regular Maintenance:

1. **Backup Data**
```bash
cp -r hasil_ujian/ hasil_ujian_backup_$(date +%Y%m%d)
```

2. **Monitor Logs**
```bash
tail -f app.log
```

3. **Update Dependencies**
```bash
pip install --upgrade -r requirements.txt
```

---

## 📄 Lisensi

Open Source - Bebas digunakan & dimodifikasi

---

**Selamat menggunakan Sistem Ujian Online! 🎓**
