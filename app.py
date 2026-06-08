from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime
import uuid
from functools import wraps
import traceback

app = Flask(__name__)
CORS(app)

# Konfigurasi
SOAL_DIR = 'soal_bank'
HASIL_DIR = 'hasil_ujian'
os.makedirs(SOAL_DIR, exist_ok=True)
os.makedirs(HASIL_DIR, exist_ok=True)

# ================== HELPER FUNCTIONS ==================

def load_soal(subject_code):
    """Load bank soal dari file JSON"""
    try:
        filepath = os.path.join(SOAL_DIR, f'{subject_code}.json')
        if not os.path.exists(filepath):
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading soal: {e}")
        return None

def get_all_subjects():
    """Ambil daftar semua mata pelajaran yang tersedia"""
    subjects = []
    try:
        for filename in os.listdir(SOAL_DIR):
            if filename.endswith('.json'):
                subject_code = filename.replace('.json', '')
                soal_data = load_soal(subject_code)
                if soal_data:
                    subjects.append({
                        'code': subject_code,
                        'name': soal_data.get('name', subject_code),
                        'total_soal': len(soal_data.get('questions', [])),
                        'icon': soal_data.get('icon', '📖')
                    })
    except Exception as e:
        print(f"Error getting subjects: {e}")
    
    return subjects

def normalize_answer(answer):
    """Normalisasi jawaban untuk perbandingan"""
    return str(answer).lower().strip()

def check_essay_answer(user_answer, correct_answer, tolerance=0.8):
    """
    Check essay answer dengan fuzzy matching
    tolerance: tingkat kesamaan (0-1), default 0.8 (80%)
    """
    user_norm = normalize_answer(user_answer)
    correct_norm = normalize_answer(correct_answer)
    
    # Exact match
    if user_norm == correct_norm:
        return True
    
    # Fuzzy matching untuk menangani typo kecil
    from difflib import SequenceMatcher
    ratio = SequenceMatcher(None, user_norm, correct_norm).ratio()
    return ratio >= tolerance

def calculate_score(questions, answers):
    """Hitung skor ujian"""
    correct_count = 0
    wrong_count = 0
    unanswered_count = 0
    details = []

    for idx, question in enumerate(questions):
        q_id = question.get('id', idx)
        user_answer = answers.get(str(q_id))
        
        if user_answer is None or user_answer == '':
            unanswered_count += 1
            is_correct = False
        else:
            if question['type'] == 'multiple':
                # Check multiple choice
                selected_idx = int(user_answer)
                correct_option = question['options'][selected_idx]
                is_correct = correct_option.get('correct', False)
            else:
                # Check essay
                correct_ans = question.get('correctAnswer', '')
                is_correct = check_essay_answer(user_answer, correct_ans)
        
        if is_correct:
            correct_count += 1
        elif user_answer is not None and user_answer != '':
            wrong_count += 1
        
        details.append({
            'question_id': q_id,
            'user_answer': user_answer,
            'is_correct': is_correct
        })
    
    percentage = round((correct_count / len(questions)) * 100) if questions else 0
    
    return {
        'correct': correct_count,
        'wrong': wrong_count,
        'unanswered': unanswered_count,
        'total': len(questions),
        'percentage': percentage,
        'details': details
    }

def get_feedback(percentage):
    """Dapatkan feedback berdasarkan persentase"""
    if percentage >= 80:
        return {
            'level': 'excellent',
            'title': 'Luar Biasa!',
            'message': 'Nilai Anda sangat baik. Teruskan kerja keras dan semangat belajarmu!',
            'emoji': '🎉'
        }
    elif percentage >= 60:
        return {
            'level': 'good',
            'title': 'Bagus!',
            'message': 'Nilai Anda cukup baik. Perbanyak belajar dan latihan untuk hasil yang lebih sempurna.',
            'emoji': '👍'
        }
    else:
        return {
            'level': 'needs_improvement',
            'title': 'Perlu Ditingkatkan',
            'message': 'Nilai Anda belum mencapai target. Jangan menyerah, tingkatkan usaha belajarmu!',
            'emoji': '📚'
        }

# ================== API ENDPOINTS ==================

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Ujian API is running',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/api/subjects', methods=['GET'])
def get_subjects():
    """Dapatkan daftar semua mata pelajaran"""
    try:
        subjects = get_all_subjects()
        return jsonify({
            'status': 'success',
            'data': subjects,
            'count': len(subjects)
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/subjects/<subject_code>', methods=['GET'])
def get_subject(subject_code):
    """Dapatkan informasi mata pelajaran tertentu"""
    try:
        soal_data = load_soal(subject_code)
        
        if not soal_data:
            return jsonify({
                'status': 'error',
                'message': f'Subject {subject_code} not found'
            }), 404
        
        return jsonify({
            'status': 'success',
            'data': {
                'code': subject_code,
                'name': soal_data.get('name'),
                'description': soal_data.get('description'),
                'icon': soal_data.get('icon'),
                'total_soal': len(soal_data.get('questions', []))
            }
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/subjects/<subject_code>/soal', methods=['GET'])
def get_soal(subject_code):
    """Dapatkan soal-soal untuk mata pelajaran tertentu"""
    try:
        soal_data = load_soal(subject_code)
        
        if not soal_data:
            return jsonify({
                'status': 'error',
                'message': f'Subject {subject_code} not found'
            }), 404
        
        questions = soal_data.get('questions', [])
        
        # Jangan kirim jawaban yang benar ke client
        clean_questions = []
        for q in questions:
            clean_q = {
                'id': q.get('id'),
                'type': q.get('type'),
                'text': q.get('text'),
                'category': q.get('category')
            }
            
            if q['type'] == 'multiple':
                clean_q['options'] = [
                    {'text': opt.get('text')} 
                    for opt in q.get('options', [])
                ]
            
            clean_questions.append(clean_q)
        
        return jsonify({
            'status': 'success',
            'data': {
                'subject_code': subject_code,
                'subject_name': soal_data.get('name'),
                'total_soal': len(clean_questions),
                'questions': clean_questions
            }
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/ujian/submit/<subject_code>', methods=['POST'])
def submit_ujian(subject_code):
    """Submit ujian dan hitung skor"""
    try:
        data = request.get_json()
        answers = data.get('answers', {})
        student_name = data.get('student_name', 'Anonymous')
        
        # Load soal untuk validasi
        soal_data = load_soal(subject_code)
        if not soal_data:
            return jsonify({
                'status': 'error',
                'message': f'Subject {subject_code} not found'
            }), 404
        
        questions = soal_data.get('questions', [])
        
        # Hitung skor
        score_result = calculate_score(questions, answers)
        
        # Dapatkan feedback
        feedback = get_feedback(score_result['percentage'])
        
        # Simpan hasil ujian
        ujian_id = str(uuid.uuid4())
        hasil = {
            'ujian_id': ujian_id,
            'subject_code': subject_code,
            'subject_name': soal_data.get('name'),
            'student_name': student_name,
            'timestamp': datetime.now().isoformat(),
            'score': score_result,
            'feedback': feedback
        }
        
        hasil_filepath = os.path.join(HASIL_DIR, f'{ujian_id}.json')
        with open(hasil_filepath, 'w', encoding='utf-8') as f:
            json.dump(hasil, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'status': 'success',
            'data': {
                'ujian_id': ujian_id,
                'subject_code': subject_code,
                'subject_name': soal_data.get('name'),
                'score': score_result['percentage'],
                'correct': score_result['correct'],
                'wrong': score_result['wrong'],
                'unanswered': score_result['unanswered'],
                'total': score_result['total'],
                'feedback': feedback
            }
        }), 200
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/ujian/<ujian_id>', methods=['GET'])
def get_ujian_result(ujian_id):
    """Dapatkan hasil ujian berdasarkan ID"""
    try:
        filepath = os.path.join(HASIL_DIR, f'{ujian_id}.json')
        
        if not os.path.exists(filepath):
            return jsonify({
                'status': 'error',
                'message': f'Ujian {ujian_id} not found'
            }), 404
        
        with open(filepath, 'r', encoding='utf-8') as f:
            hasil = json.load(f)
        
        return jsonify({
            'status': 'success',
            'data': hasil
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/ujian/<subject_code>/review', methods=['POST'])
def get_review(subject_code):
    """Dapatkan review detail jawaban ujian"""
    try:
        data = request.get_json()
        answers = data.get('answers', {})
        
        # Load soal
        soal_data = load_soal(subject_code)
        if not soal_data:
            return jsonify({
                'status': 'error',
                'message': f'Subject {subject_code} not found'
            }), 404
        
        questions = soal_data.get('questions', [])
        
        # Buat review detail
        review_items = []
        for question in questions:
            q_id = str(question.get('id', 0))
            user_answer = answers.get(q_id)
            
            is_correct = False
            if user_answer is not None and user_answer != '':
                if question['type'] == 'multiple':
                    selected_idx = int(user_answer)
                    is_correct = question['options'][selected_idx].get('correct', False)
                else:
                    is_correct = check_essay_answer(user_answer, question.get('correctAnswer', ''))
            
            review_item = {
                'question_id': q_id,
                'question_text': question.get('text'),
                'question_type': question.get('type'),
                'user_answer': user_answer,
                'is_correct': is_correct,
                'is_answered': user_answer is not None and user_answer != ''
            }
            
            if question['type'] == 'multiple':
                review_item['options'] = question.get('options', [])
            else:
                review_item['correct_answer'] = question.get('correctAnswer')
            
            review_items.append(review_item)
        
        return jsonify({
            'status': 'success',
            'data': {
                'subject_code': subject_code,
                'review_items': review_items
            }
        }), 200
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/admin/soal/upload', methods=['POST'])
def upload_soal():
    """Upload bank soal mata pelajaran baru"""
    try:
        data = request.get_json()
        
        # Validasi data
        required_fields = ['code', 'name', 'questions']
        if not all(field in data for field in required_fields):
            return jsonify({
                'status': 'error',
                'message': 'Missing required fields: code, name, questions'
            }), 400
        
        subject_code = data['code'].upper()
        
        # Validasi struktur soal
        questions = data['questions']
        if not isinstance(questions, list) or len(questions) == 0:
            return jsonify({
                'status': 'error',
                'message': 'Questions must be a non-empty list'
            }), 400
        
        # Validasi setiap soal
        for idx, q in enumerate(questions):
            if 'type' not in q or 'text' not in q:
                return jsonify({
                    'status': 'error',
                    'message': f'Question {idx + 1} missing required fields: type, text'
                }), 400
            
            if q['type'] == 'multiple':
                if 'options' not in q or len(q['options']) == 0:
                    return jsonify({
                        'status': 'error',
                        'message': f'Question {idx + 1} (multiple choice) must have options'
                    }), 400
                
                for opt_idx, opt in enumerate(q['options']):
                    if 'text' not in opt or 'correct' not in opt:
                        return jsonify({
                            'status': 'error',
                            'message': f'Question {idx + 1}, Option {opt_idx + 1} missing required fields'
                        }), 400
            
            elif q['type'] == 'essay':
                if 'correctAnswer' not in q:
                    return jsonify({
                        'status': 'error',
                        'message': f'Question {idx + 1} (essay) must have correctAnswer'
                    }), 400
        
        # Simpan soal
        soal_data = {
            'code': subject_code,
            'name': data.get('name'),
            'description': data.get('description', ''),
            'icon': data.get('icon', '📖'),
            'questions': questions
        }
        
        filepath = os.path.join(SOAL_DIR, f'{subject_code}.json')
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(soal_data, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'status': 'success',
            'message': f'Subject {subject_code} uploaded successfully',
            'data': {
                'subject_code': subject_code,
                'total_soal': len(questions)
            }
        }), 201
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/admin/soal/<subject_code>', methods=['DELETE'])
def delete_soal(subject_code):
    """Hapus bank soal mata pelajaran"""
    try:
        filepath = os.path.join(SOAL_DIR, f'{subject_code}.json')
        
        if not os.path.exists(filepath):
            return jsonify({
                'status': 'error',
                'message': f'Subject {subject_code} not found'
            }), 404
        
        os.remove(filepath)
        
        return jsonify({
            'status': 'success',
            'message': f'Subject {subject_code} deleted successfully'
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'status': 'error',
        'message': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'status': 'error',
        'message': 'Internal server error'
    }), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
