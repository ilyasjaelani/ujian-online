// Konfigurasi API
const API_BASE_URL = 'http://localhost:5000/api';

// ================== CLASS API CLIENT ==================

class UjianAPIClient {
    constructor(baseUrl = API_BASE_URL) {
        this.baseUrl = baseUrl;
    }

    async request(endpoint, method = 'GET', data = null) {
        const url = `${this.baseUrl}${endpoint}`;
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        if (data) {
            options.body = JSON.stringify(data);
        }

        try {
            const response = await fetch(url, options);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return await response.json();
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    // Get all subjects
    async getSubjects() {
        return this.request('/subjects');
    }

    // Get specific subject info
    async getSubject(subjectCode) {
        return this.request(`/subjects/${subjectCode}`);
    }

    // Get questions for a subject
    async getSoal(subjectCode) {
        return this.request(`/subjects/${subjectCode}/soal`);
    }

    // Submit exam
    async submitUjian(subjectCode, answers, studentName = 'Anonymous') {
        return this.request(`/ujian/submit/${subjectCode}`, 'POST', {
            answers,
            student_name: studentName
        });
    }

    // Get exam result
    async getUjianResult(ujianId) {
        return this.request(`/ujian/${ujianId}`);
    }

    // Get review
    async getReview(subjectCode, answers) {
        return this.request(`/ujian/${subjectCode}/review`, 'POST', {
            answers
        });
    }

    // Admin: Upload soal
    async uploadSoal(soalData) {
        return this.request('/admin/soal/upload', 'POST', soalData);
    }

    // Admin: Delete soal
    async deleteSoal(subjectCode) {
        return this.request(`/admin/soal/${subjectCode}`, 'DELETE');
    }
}

// Initialize API client
const apiClient = new UjianAPIClient();

// ================== UI STATE MANAGEMENT ==================

class UjianUI {
    constructor() {
        this.currentSubject = null;
        this.currentQuestionIndex = 0;
        this.answers = {};
        this.questions = [];
    }

    async loadSubjects() {
        try {
            const response = await apiClient.getSubjects();
            if (response.status === 'success') {
                this.renderSubjects(response.data);
            }
        } catch (error) {
            console.error('Failed to load subjects:', error);
            this.showError('Gagal memuat daftar mata pelajaran');
        }
    }

    renderSubjects(subjects) {
        const container = document.getElementById('subjectsGrid');
        container.innerHTML = '';

        subjects.forEach(subject => {
            const card = document.createElement('div');
            card.className = 'subject-card';
            card.innerHTML = `
                <div class="subject-icon">${subject.icon}</div>
                <div class="subject-name">${subject.code}</div>
                <div class="subject-info">
                    ${subject.name}<br>
                    ${subject.total_soal} Soal
                </div>
            `;
            card.onclick = () => this.selectSubject(subject.code, subject.name);
            container.appendChild(card);
        });
    }

    async selectSubject(code, name) {
        this.currentSubject = code;
        this.currentQuestionIndex = 0;
        this.answers = {};

        try {
            const response = await apiClient.getSoal(code);
            if (response.status === 'success') {
                this.questions = response.data.questions;
                this.showStartScreen(code, name);
            }
        } catch (error) {
            console.error('Failed to load questions:', error);
            this.showError('Gagal memuat soal');
        }
    }

    showStartScreen(code, name) {
        document.getElementById('subjectSelection').classList.add('hidden');
        document.getElementById('startScreen').classList.add('active');
        
        document.getElementById('subjectTitle').textContent = name;
        document.getElementById('examInfo').innerHTML = `
            <p><strong>Total Soal:</strong> ${this.questions.length} pertanyaan</p>
            <p><strong>Waktu:</strong> Tidak ada batasan waktu</p>
            <p><strong>Catatan:</strong> Pastikan semua soal telah dijawab sebelum mengumpulkan.</p>
        `;
    }

    startExam() {
        document.getElementById('startScreen').classList.remove('active');
        document.getElementById('questionScreen').classList.add('active');
        this.loadQuestion(0);
    }

    loadQuestion(index) {
        const question = this.questions[index];
        this.currentQuestionIndex = index;

        // Update progress
        document.getElementById('currentQuestion').textContent = index + 1;
        document.getElementById('totalQuestion').textContent = this.questions.length;
        const percentage = Math.round(((index + 1) / this.questions.length) * 100);
        document.getElementById('progressPercent').textContent = percentage + '%';
        document.getElementById('progressFill').style.width = percentage + '%';

        // Update question
        document.getElementById('questionTypeLabel').textContent = 
            question.type === 'multiple' ? 'Pilihan Ganda' : 'Isian Singkat';
        document.getElementById('questionText').textContent = question.text;

        // Render options
        const container = document.getElementById('optionsContainer');
        container.innerHTML = '';

        if (question.type === 'multiple') {
            question.options.forEach((option, idx) => {
                const optionDiv = document.createElement('div');
                optionDiv.className = 'option';
                if (this.answers[question.id] === idx) {
                    optionDiv.classList.add('selected');
                }

                optionDiv.innerHTML = `
                    <input type="radio" name="option${question.id}" value="${idx}"
                        ${this.answers[question.id] === idx ? 'checked' : ''}
                        id="option${question.id}_${idx}">
                    <label for="option${question.id}_${idx}">${option.text}</label>
                `;

                optionDiv.onclick = () => this.selectOption(question.id, idx);
                container.appendChild(optionDiv);
            });
        } else {
            const inputGroup = document.createElement('div');
            inputGroup.className = 'text-input-group';
            inputGroup.innerHTML = `
                <label for="essayInput">Jawaban:</label>
                <input type="text" id="essayInput" placeholder="Ketik jawaban Anda..."
                    value="${this.answers[question.id] || ''}"
                    onchange="ujianUI.answers[${question.id}] = document.getElementById('essayInput').value"
                    onkeyup="ujianUI.answers[${question.id}] = document.getElementById('essayInput').value">
            `;
            container.appendChild(inputGroup);
        }

        // Update navigation
        document.getElementById('prevBtn').disabled = index === 0;
        document.getElementById('nextBtn').style.display = index === this.questions.length - 1 ? 'none' : 'block';
        document.getElementById('submitBtn').style.display = index === this.questions.length - 1 ? 'inline-block' : 'none';
    }

    selectOption(questionId, optionIndex) {
        this.answers[questionId] = optionIndex;
        
        const options = document.querySelectorAll('.option');
        options.forEach((opt, idx) => {
            opt.classList.remove('selected');
            if (idx === optionIndex) {
                opt.classList.add('selected');
            }
        });
    }

    previousQuestion() {
        if (this.currentQuestionIndex > 0) {
            this.loadQuestion(this.currentQuestionIndex - 1);
            window.scrollTo(0, 0);
        }
    }

    nextQuestion() {
        if (this.currentQuestionIndex < this.questions.length - 1) {
            this.loadQuestion(this.currentQuestionIndex + 1);
            window.scrollTo(0, 0);
        }
    }

    async submitExam() {
        try {
            const response = await apiClient.submitUjian(this.currentSubject, this.answers, 'Siswa');
            
            if (response.status === 'success') {
                this.showResults(response.data);
            }
        } catch (error) {
            console.error('Failed to submit exam:', error);
            this.showError('Gagal mengirim ujian');
        }
    }

    showResults(result) {
        document.getElementById('questionScreen').classList.remove('active');
        document.getElementById('resultsScreen').classList.add('active');

        document.getElementById('scoreCircle').textContent = result.score;
        document.getElementById('scoreInfo').textContent = `${result.correct} dari ${result.total} jawaban benar`;
        document.getElementById('correctCount').textContent = result.correct;
        document.getElementById('wrongCount').textContent = result.wrong;
        document.getElementById('unansweredCount').textContent = result.unanswered;

        // Feedback
        const feedbackBox = document.getElementById('feedbackBox');
        const feedback = result.feedback;
        feedbackBox.className = `feedback ${feedback.level}`;
        feedbackBox.innerHTML = `${feedback.emoji} <strong>${feedback.title}</strong><br>${feedback.message}`;

        window.scrollTo(0, 0);
    }

    backToSubjects() {
        this.currentSubject = null;
        this.currentQuestionIndex = 0;
        this.answers = {};
        this.questions = [];

        document.getElementById('subjectSelection').classList.remove('hidden');
        document.getElementById('startScreen').classList.remove('active');
        document.getElementById('questionScreen').classList.remove('active');
        document.getElementById('resultsScreen').classList.remove('active');

        this.loadSubjects();
    }

    showError(message) {
        alert(message);
    }
}

// Initialize UI
const ujianUI = new UjianUI();

// Load subjects on page load
document.addEventListener('DOMContentLoaded', () => {
    ujianUI.loadSubjects();
});

// Utility functions for HTML
function startExam() {
    ujianUI.startExam();
}

function previousQuestion() {
    ujianUI.previousQuestion();
}

function nextQuestion() {
    ujianUI.nextQuestion();
}

function submitExam() {
    ujianUI.submitExam();
}

function backToSubjects() {
    ujianUI.backToSubjects();
}
