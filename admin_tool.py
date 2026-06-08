#!/usr/bin/env python3
"""
Admin Tool untuk Sistem Ujian Online
Script untuk manage bank soal tanpa perlu API call manual
"""

import os
import json
import sys
from pathlib import Path
from datetime import datetime

SOAL_DIR = 'soal_bank'
HASIL_DIR = 'hasil_ujian'


def create_dirs():
    """Create required directories"""
    os.makedirs(SOAL_DIR, exist_ok=True)
    os.makedirs(HASIL_DIR, exist_ok=True)
    print(f"✓ Folders created: {SOAL_DIR}/, {HASIL_DIR}/")


def list_subjects():
    """List semua mata pelajaran yang tersedia"""
    print("\n" + "="*60)
    print("📚 DAFTAR MATA PELAJARAN")
    print("="*60)
    
    files = [f for f in os.listdir(SOAL_DIR) if f.endswith('.json')]
    
    if not files:
        print("❌ Belum ada bank soal. Silakan tambah soal terlebih dahulu.")
        return
    
    for filename in sorted(files):
        filepath = os.path.join(SOAL_DIR, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            code = filename.replace('.json', '')
            name = data.get('name', code)
            total = len(data.get('questions', []))
            icon = data.get('icon', '📖')
            
            print(f"\n{icon} {code.upper()}")
            print(f"   Nama: {name}")
            print(f"   Total Soal: {total}")
            print(f"   File: {filename}")
            print(f"   Size: {os.path.getsize(filepath) / 1024:.2f} KB")
        except Exception as e:
            print(f"❌ Error reading {filename}: {str(e)}")


def view_subject(code):
    """View detail mata pelajaran"""
    filepath = os.path.join(SOAL_DIR, f'{code.upper()}.json')
    
    if not os.path.exists(filepath):
        print(f"❌ Mata pelajaran {code} tidak ditemukan")
        return
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        print("\n" + "="*60)
        print(f"📋 DETAIL MATA PELAJARAN: {code.upper()}")
        print("="*60)
        
        print(f"\nKode: {data.get('code')}")
        print(f"Nama: {data.get('name')}")
        print(f"Deskripsi: {data.get('description', '-')}")
        print(f"Icon: {data.get('icon', '📖')}")
        print(f"\n📊 Statistik Soal:")
        
        questions = data.get('questions', [])
        multiple = len([q for q in questions if q['type'] == 'multiple'])
        essay = len([q for q in questions if q['type'] == 'essay'])
        
        print(f"   Total Soal: {len(questions)}")
        print(f"   Pilihan Ganda: {multiple}")
        print(f"   Isian Singkat: {essay}")
        
        print(f"\n📝 Kategori Soal:")
        categories = {}
        for q in questions:
            cat = q.get('category', 'Tanpa Kategori')
            categories[cat] = categories.get(cat, 0) + 1
        
        for cat, count in sorted(categories.items()):
            print(f"   - {cat}: {count} soal")
        
        print("\n" + "="*60)
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def add_subject_interactive():
    """Interactive form untuk add mata pelajaran baru"""
    print("\n" + "="*60)
    print("➕ TAMBAH MATA PELAJARAN BARU")
    print("="*60)
    
    code = input("\nKode Mata Pelajaran (contoh: MTK): ").strip().upper()
    if not code:
        print("❌ Kode tidak boleh kosong")
        return
    
    filepath = os.path.join(SOAL_DIR, f'{code}.json')
    if os.path.exists(filepath):
        print(f"❌ Mata pelajaran {code} sudah ada")
        return
    
    name = input("Nama Lengkap Mata Pelajaran (contoh: Matematika): ").strip()
    if not name:
        print("❌ Nama tidak boleh kosong")
        return
    
    description = input("Deskripsi Ujian (optional): ").strip()
    icon = input("Icon/Emoji (default: 📖): ").strip() or "📖"
    
    # Contoh struktur awal
    soal_data = {
        "code": code,
        "name": name,
        "description": description,
        "icon": icon,
        "questions": []
    }
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(soal_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✓ Mata pelajaran {code} berhasil dibuat!")
        print(f"   File: {filepath}")
        print(f"\n📝 Silakan tambahkan soal melalui:")
        print(f"   1. Langsung edit file JSON")
        print(f"   2. Gunakan API endpoint: POST /admin/soal/upload")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def import_soal_from_json():
    """Import bank soal dari file JSON"""
    print("\n" + "="*60)
    print("📥 IMPORT BANK SOAL DARI FILE JSON")
    print("="*60)
    
    json_file = input("\nPath file JSON (contoh: soal_mtk.json): ").strip()
    
    if not os.path.exists(json_file):
        print(f"❌ File {json_file} tidak ditemukan")
        return
    
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            soal_data = json.load(f)
        
        # Validasi
        if 'code' not in soal_data or 'name' not in soal_data:
            print("❌ File harus memiliki field 'code' dan 'name'")
            return
        
        code = soal_data['code'].upper()
        
        # Check if exists
        target_path = os.path.join(SOAL_DIR, f'{code}.json')
        if os.path.exists(target_path):
            overwrite = input(f"Mata pelajaran {code} sudah ada. Overwrite? (y/n): ").lower()
            if overwrite != 'y':
                print("Batal")
                return
        
        # Save
        with open(target_path, 'w', encoding='utf-8') as f:
            json.dump(soal_data, f, ensure_ascii=False, indent=2)
        
        questions = soal_data.get('questions', [])
        print(f"\n✓ Bank soal berhasil diimport!")
        print(f"   Kode: {code}")
        print(f"   Nama: {soal_data.get('name')}")
        print(f"   Total Soal: {len(questions)}")
        print(f"   File: {target_path}")
        
    except json.JSONDecodeError:
        print("❌ File JSON tidak valid")
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def delete_subject():
    """Hapus mata pelajaran"""
    print("\n" + "="*60)
    print("🗑️  HAPUS MATA PELAJARAN")
    print("="*60)
    
    code = input("\nKode mata pelajaran yang ingin dihapus: ").strip().upper()
    filepath = os.path.join(SOAL_DIR, f'{code}.json')
    
    if not os.path.exists(filepath):
        print(f"❌ Mata pelajaran {code} tidak ditemukan")
        return
    
    confirm = input(f"Yakin ingin menghapus {code}? (y/n): ").lower()
    if confirm != 'y':
        print("Batal")
        return
    
    try:
        os.remove(filepath)
        print(f"✓ Mata pelajaran {code} berhasil dihapus")
    except Exception as e:
        print(f"❌ Error: {str(e)}")


def export_results():
    """Export hasil ujian ke file"""
    print("\n" + "="*60)
    print("📤 EXPORT HASIL UJIAN")
    print("="*60)
    
    # List hasil ujian
    hasil_files = [f for f in os.listdir(HASIL_DIR) if f.endswith('.json')]
    
    if not hasil_files:
        print("❌ Tidak ada hasil ujian")
        return
    
    print(f"\nDitemukan {len(hasil_files)} hasil ujian")
    
    # Create summary
    summary = {
        "export_date": datetime.now().isoformat(),
        "total_ujian": len(hasil_files),
        "results": []
    }
    
    for filename in hasil_files:
        try:
            filepath = os.path.join(HASIL_DIR, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                hasil = json.load(f)
            summary['results'].append(hasil)
        except:
            pass
    
    # Save summary
    export_file = f'hasil_ujian_summary_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    with open(export_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"✓ Hasil ujian berhasil diekspor ke: {export_file}")


def show_menu():
    """Display main menu"""
    print("\n" + "="*60)
    print("🎓 ADMIN TOOL - SISTEM UJIAN ONLINE")
    print("="*60)
    print("\n1. 📚 Daftar Mata Pelajaran")
    print("2. 📋 Detail Mata Pelajaran")
    print("3. ➕ Tambah Mata Pelajaran Baru")
    print("4. 📥 Import Bank Soal dari File JSON")
    print("5. 🗑️  Hapus Mata Pelajaran")
    print("6. 📤 Export Hasil Ujian")
    print("7. ❌ Keluar")
    print("\n" + "="*60)


def main():
    """Main function"""
    create_dirs()
    
    while True:
        show_menu()
        choice = input("\nPilihan (1-7): ").strip()
        
        if choice == '1':
            list_subjects()
        elif choice == '2':
            code = input("Kode Mata Pelajaran: ").strip()
            view_subject(code)
        elif choice == '3':
            add_subject_interactive()
        elif choice == '4':
            import_soal_from_json()
        elif choice == '5':
            delete_subject()
        elif choice == '6':
            export_results()
        elif choice == '7':
            print("\nTerima kasih! 👋")
            break
        else:
            print("❌ Pilihan tidak valid")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProgram dihentikan.")
        sys.exit(0)
