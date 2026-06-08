.PHONY: help install setup run test clean docker-build docker-up docker-down admin backup

help:
	@echo "╔════════════════════════════════════════════════════════════════╗"
	@echo "║       SISTEM UJIAN ONLINE - MAKEFILE COMMANDS                 ║"
	@echo "╚════════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install       - Install Python dependencies"
	@echo "  make setup         - Setup project (create folders, copy examples)"
	@echo "  make clean         - Cleanup Python cache files"
	@echo ""
	@echo "Development:"
	@echo "  make run           - Run Flask development server"
	@echo "  make admin         - Run admin tool menu"
	@echo "  make test          - Test API endpoints"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build  - Build Docker image"
	@echo "  make docker-up     - Start with Docker Compose"
	@echo "  make docker-down   - Stop Docker Compose"
	@echo ""
	@echo "Maintenance:"
	@echo "  make backup        - Backup hasil ujian dan bank soal"
	@echo "  make list-subjects - List all available subjects"
	@echo "  make check-health  - Check API health status"
	@echo ""

install:
	@echo "📦 Installing Python dependencies..."
	pip install -r requirements.txt
	@echo "✅ Dependencies installed!"

setup: install
	@echo "🔧 Setting up project..."
	mkdir -p soal_bank
	mkdir -p hasil_ujian
	@echo "✓ Folders created"
	@test -f soal_bank/PAG.json || cp soal_pag_example.json soal_bank/PAG.json
	@test -f soal_bank/PAN.json || cp soal_pan_example.json soal_bank/PAN.json
	@echo "✓ Sample bank soal copied"
	@echo "✅ Setup complete! Run 'make run' to start"

run:
	@echo "🚀 Starting Flask development server..."
	@echo "📍 Server running on: http://localhost:5000"
	@echo "   Frontend: http://localhost:5000/index.html"
	@echo "   API: http://localhost:5000/api"
	@echo ""
	@echo "Press Ctrl+C to stop server"
	python app.py

run-prod:
	@echo "🚀 Starting production server with Gunicorn..."
	gunicorn -w 4 -b 0.0.0.0:5000 --timeout 60 app:app

admin:
	@echo "🎓 Starting Admin Tool..."
	python admin_tool.py

test:
	@echo "🧪 Testing API endpoints..."
	@echo ""
	@echo "1️⃣  Health Check:"
	curl -s http://localhost:5000/api/health | python -m json.tool
	@echo ""
	@echo "2️⃣  Get All Subjects:"
	curl -s http://localhost:5000/api/subjects | python -m json.tool
	@echo ""
	@echo "✅ API is working!"

list-subjects:
	@echo "📚 Available Subjects:"
	@python3 -c "import os, json; \
	[print(f'  • {f[:-5]}: {json.load(open(os.path.join(\"soal_bank\", f))).get(\"name\")}') \
	for f in os.listdir('soal_bank') if f.endswith('.json')]"

check-health:
	@echo "🔍 Checking API Health..."
	@curl -s http://localhost:5000/api/health | python -m json.tool || echo "❌ API not responding"

clean:
	@echo "🧹 Cleaning up..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name ".DS_Store" -delete
	@echo "✅ Cleanup complete!"

backup:
	@echo "💾 Creating backup..."
	@mkdir -p backups
	@tar -czf backups/backup_$$(date +%Y%m%d_%H%M%S).tar.gz \
		soal_bank/ hasil_ujian/ --exclude=*.pyc 2>/dev/null || true
	@echo "✅ Backup created in backups/ folder"

docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t ujian-online:latest .
	@echo "✅ Docker image built!"

docker-up:
	@echo "🚀 Starting Docker Compose..."
	docker-compose up -d
	@echo "✅ Services started!"
	@echo "📍 Access: http://localhost:5000"

docker-down:
	@echo "🛑 Stopping Docker Compose..."
	docker-compose down
	@echo "✅ Services stopped!"

docker-logs:
	@echo "📋 Docker Compose logs..."
	docker-compose logs -f

docker-clean:
	@echo "🧹 Cleaning Docker containers and images..."
	docker-compose down -v
	docker rmi ujian-online:latest
	@echo "✅ Docker cleanup complete!"

# Virtual Environment Management
venv:
	@echo "📦 Creating virtual environment..."
	python -m venv venv
	@echo "✅ Virtual environment created!"
	@echo ""
	@echo "Activate it with:"
	@echo "  Windows: venv\\Scripts\\activate"
	@echo "  macOS/Linux: source venv/bin/activate"

activate:
	@echo "💡 To activate virtual environment, run:"
	@echo ""
	@echo "  Windows:     venv\\Scripts\\activate"
	@echo "  macOS/Linux: source venv/bin/activate"

# Development Helpers
lint:
	@echo "🔍 Linting Python code..."
	flake8 app.py --max-line-length=100 || echo "⚠️  Install flake8 for linting"

format:
	@echo "📝 Formatting Python code..."
	black app.py --line-length=100 || echo "⚠️  Install black for formatting"

# Info & Stats
info:
	@echo "📊 Project Information:"
	@echo ""
	@echo "Python version:"
	@python --version
	@echo ""
	@echo "Installed packages:"
	@pip list | head -10
	@echo ""
	@echo "Bank soal files:"
	@ls -lh soal_bank/*.json 2>/dev/null || echo "  (none)"
	@echo ""
	@echo "Hasil ujian files:"
	@ls -1 hasil_ujian/*.json 2>/dev/null | wc -l | xargs echo "  Total: "

# Shortcuts
start: run
stop: docker-down
restart: docker-down docker-up
test-api: test

.DEFAULT_GOAL := help
