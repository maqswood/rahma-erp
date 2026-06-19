# Rahma ERP — Full Stack Project

A complete ERP system for distribution/trading businesses built with **Django + DRF** (backend) and **React + TypeScript + Tailwind** (frontend).

---

## Project Structure

```
rahma-erp/
├── backend/                    # Django project
│   ├── config/                 # Settings, URLs, WSGI
│   ├── apps/
│   │   ├── core/               # Base models, permissions, pagination, utils
│   │   ├── users/              # Custom User model, JWT auth
│   │   ├── branches/           # Branch management
│   │   ├── suppliers/          # Supplier management
│   │   ├── products/           # Products, Categories, Units
│   │   ├── operations/         # Purchases, Deliveries, Requests, Daily Reports, Expenses, Cash Collections
│   │   ├── accounting/         # Chart of Accounts, Journal Entries, Bank Accounts
│   │   ├── employees/          # Employees, Departments, Attendance, Leave
│   │   ├── payroll/            # Payroll Runs, PaySlips
│   │   ├── reports/            # Aggregated report views
│   │   ├── dashboard/          # KPI summary endpoint
│   │   └── documents/          # File attachment management
│   ├── requirements/
│   │   ├── base.txt
│   │   └── dev.txt
│   ├── manage.py
│   └── .env.example
├── frontend/                   # React + Vite + TypeScript
│   ├── src/
│   │   ├── api/                # Axios client + per-module API functions
│   │   ├── components/
│   │   │   ├── common/         # Spinner, Modal, PageHeader, EmptyState, Pagination
│   │   │   └── layout/         # Sidebar, Layout, ProtectedRoute
│   │   ├── context/            # AuthContext (JWT + user state)
│   │   ├── pages/              # One folder per module
│   │   ├── utils/              # formatMoney, formatDate, StatusBadge
│   │   └── App.tsx             # Route definitions
│   ├── package.json
│   └── vite.config.ts
└── docker-compose.yml
```

---

## Quick Start (Local Dev)

### Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL 15+
- Redis 7+

### 1 — Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements/dev.txt

# Configure environment
cp .env.example .env
# Edit .env — set DB_PASSWORD and SECRET_KEY

# Create database (in psql)
# CREATE DATABASE rahma_erp;

# Run migrations
python manage.py makemigrations core users branches suppliers products operations accounting employees payroll reports dashboard documents
python manage.py migrate

# Create superuser (owner role)
python manage.py createsuperuser

# Start server
python manage.py runserver
# API available at http://localhost:8000/api/v1/
```

### 2 — Frontend

```bash
cd frontend
npm install
npm run dev
# App available at http://localhost:3000
```

### 3 — Docker (Alternative)

```bash
# From project root
cp backend/.env.example backend/.env
# Edit backend/.env

docker-compose up --build
```

---

## API Reference

All endpoints require `Authorization: Bearer <access_token>` except `/api/v1/auth/login/`.

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/login/` | Login → returns access + refresh tokens |
| POST | `/api/v1/auth/logout/` | Blacklist refresh token |
| POST | `/api/v1/auth/token/refresh/` | Refresh access token |
| GET/PATCH | `/api/v1/auth/me/` | Current user profile |
| POST | `/api/v1/auth/me/change-password/` | Change password |
| GET/POST | `/api/v1/auth/users/` | List/create users (owner only) |

### Core Modules
| Module | Base URL |
|--------|----------|
| Branches | `/api/v1/branches/` |
| Suppliers | `/api/v1/suppliers/` |
| Products | `/api/v1/products/` |
| Categories | `/api/v1/products/categories/` |
| Units | `/api/v1/products/units/` |
| Purchases | `/api/v1/operations/purchases/` |
| Branch Requests | `/api/v1/operations/requests/` |
| Deliveries | `/api/v1/operations/deliveries/` |
| Daily Reports | `/api/v1/operations/daily-reports/` |
| Expenses | `/api/v1/operations/expenses/` |
| Cash Collections | `/api/v1/operations/cash-collections/` |
| Accounts | `/api/v1/accounting/accounts/` |
| Journal Entries | `/api/v1/accounting/journal-entries/` |
| Bank Accounts | `/api/v1/accounting/bank-accounts/` |
| Employees | `/api/v1/employees/` |
| Payroll Runs | `/api/v1/payroll/` |
| Dashboard | `/api/v1/dashboard/summary/` |
| Reports | `/api/v1/reports/sales/`, `/purchases/`, `/expenses/`, `/cash-flow/` |

### Workflow Advancement
Documents with status workflows (Purchases, Deliveries, Expenses, Branch Requests) support:
```
POST /api/v1/operations/<module>/<id>/advance/
```
Transitions: `draft → submitted → approved → posted/completed/delivered`

---

## Role Permissions

| Role | Access |
|------|--------|
| `owner` | Full access to everything |
| `accountant` | Full access except user management |
| `sales_van_manager` | Purchases, deliveries, branch requests |
| `sales_van_staff` | View purchases, deliveries |
| `branch_manager` | Own branch: requests, daily reports, expenses (filtered) |
| `cash_collector` | Cash collections |
| `auditor` | Read-only on all modules |

---

## Next Steps

### Immediate
- [ ] Add `makemigrations` for all apps and run `migrate`
- [ ] Seed initial data (branches, users, categories, units)
- [ ] Add `BranchRequest` full form on frontend
- [ ] Add Payroll run + slip detail page

### Enhancements
- [ ] Inventory balance computed from `InventoryLedger` — hook into Purchase posted + Delivery delivered signals
- [ ] PDF export for Journal Entries, PaySlips, Delivery notes
- [ ] Push Notifications via Django Channels / WebSockets for workflow approvals
- [ ] Two-factor authentication
- [ ] Audit log viewer page in frontend
- [ ] AR aging report (branch balances vs cash collected)

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5.1, DRF 3.15, SimpleJWT |
| Database | PostgreSQL 16 |
| Cache/Queue | Redis 7, Celery 5 |
| Frontend | React 18, TypeScript, Vite |
| Styling | Tailwind CSS 3 |
| State | Zustand, TanStack Query v5 |
| Forms | React Hook Form |
