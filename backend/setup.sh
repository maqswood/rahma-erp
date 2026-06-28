#!/bin/bash
set -e
echo "=== Rahma ERP — Backend Setup ==="

# Virtual environment
if [ ! -d "venv" ]; then
  python3 -m venv venv
  echo "✅ Virtual environment created"
fi
source venv/bin/activate

# Install
pip install -r requirements/base.txt -q
echo "✅ Dependencies installed"

# .env check
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "⚠️  Edit .env with your DB_PASSWORD, SECRET_KEY and EMAIL settings, then re-run."
  exit 1
fi

# Migrations
python manage.py makemigrations \
  core users branches suppliers products \
  operations accounting employees payroll \
  reports dashboard documents
python manage.py migrate
echo "✅ Migrations applied"

# Seed
python manage.py seed_data
echo "✅ Initial data seeded"

# Superuser
echo ""
echo "Create owner account:"
python manage.py createsuperuser

echo ""
echo "=== Setup complete ==="
echo ""
echo "Start services:"
echo "  python manage.py runserver          # Django dev server"
echo "  celery -A config worker -l info     # Celery worker (email notifications)"
echo "  cd ../frontend && npm install && npm run dev  # React frontend"
