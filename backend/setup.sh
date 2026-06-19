#!/bin/bash
set -e

echo "=== Rahma ERP — Backend Setup ==="

# 1. Virtual environment
if [ ! -d "venv" ]; then
  python3 -m venv venv
  echo "✅ Virtual environment created"
fi
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements/dev.txt -q
echo "✅ Dependencies installed"

# 3. .env check
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "⚠️  .env created from .env.example — update DB_PASSWORD and SECRET_KEY before continuing"
  exit 1
fi

# 4. Migrations
python manage.py makemigrations core users branches suppliers products operations accounting employees payroll reports dashboard documents
python manage.py migrate
echo "✅ Migrations applied"

# 5. Seed data
python manage.py seed_data
echo "✅ Initial data seeded"

# 6. Superuser prompt
echo ""
echo "Create a superuser (owner role):"
python manage.py createsuperuser

echo ""
echo "=== Setup complete! ==="
echo "Run: python manage.py runserver"
