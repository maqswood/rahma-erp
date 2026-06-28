# Rahma ERP — Complete Full-Stack System

Django 5 + DRF backend · React 18 + TypeScript + Tailwind frontend

---

## Quick Start

```bash
# Backend
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements/base.txt
cp .env.example .env          # edit DB_PASSWORD + SECRET_KEY
# Create postgres DB: createdb rahma_erp
bash setup.sh                 # migrate + seed + createsuperuser
python manage.py runserver    # http://localhost:8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev                   # http://localhost:3000
```

Or with Docker:
```bash
cp backend/.env.example backend/.env
docker-compose up --build
```

---

## Project Structure

```
rahma-erp/
├── backend/
│   ├── config/              # settings, urls, wsgi
│   ├── apps/
│   │   ├── core/            # BaseModel, ActivityLog, permissions, pagination, seed_data
│   │   ├── users/           # Custom User (7 roles), JWT auth
│   │   ├── branches/        # Branch CRUD
│   │   ├── suppliers/       # Supplier CRUD
│   │   ├── products/        # Product / Category / Unit
│   │   ├── operations/      # Purchases, Deliveries, Branch Requests, Daily Reports,
│   │   │                    # Expenses, Cash Collections, Inventory (ledger + adjustments),
│   │   │                    # External Sales, Supplier Payments
│   │   ├── accounting/      # Chart of Accounts, Journal Entries, Bank Accounts,
│   │   │                    # Trial Balance, P&L, Balance Sheet, General Ledger,
│   │   │                    # Fiscal Periods (month-end close)
│   │   ├── employees/       # Employee, Department, Attendance, Leave
│   │   ├── payroll/         # PayrollRun, PaySlip, PDF export
│   │   ├── reports/         # Sales, Purchases, Expenses, Cash Flow, AR Aging,
│   │   │                    # Branch Profitability, Sales Van, Consolidated, Top Products/Suppliers,
│   │   │                    # Inventory Summary
│   │   ├── dashboard/       # MTD KPI summary endpoint
│   │   └── documents/       # File attachment store
│   └── core/pdf/            # ReportLab generators: payslip, delivery note, PO, AR aging
├── frontend/
│   └── src/
│       ├── api/             # Axios client + per-module functions
│       ├── components/      # Layout, Sidebar, Modal, PageHeader, Spinner, Pagination
│       ├── context/         # AuthContext (JWT + auto-refresh)
│       ├── pages/           # 25 pages across all modules
│       └── utils/           # formatMoney, formatDate, StatusBadge
└── docker-compose.yml
```

---

## User Roles

| Role | Key Access |
|------|-----------|
| `owner` | Everything |
| `accountant` | All except user management |
| `sales_van_manager` | Purchases, deliveries, external sales, inventory |
| `sales_van_staff` | View purchases, deliveries, external sales |
| `branch_manager` | Own branch: requests, daily reports, expenses |
| `cash_collector` | Cash collections |
| `auditor` | Read-only on all modules |

---

## Complete API Reference

All endpoints require `Authorization: Bearer <token>` except `/api/v1/auth/login/`.

### Auth
```
POST   /api/v1/auth/login/
POST   /api/v1/auth/logout/
POST   /api/v1/auth/token/refresh/
GET    /api/v1/auth/me/
PATCH  /api/v1/auth/me/
POST   /api/v1/auth/me/change-password/
GET    /api/v1/auth/users/
POST   /api/v1/auth/users/
GET    /api/v1/auth/users/<id>/
```

### Operations
```
/api/v1/operations/purchases/                    GET POST
/api/v1/operations/purchases/<id>/               GET PATCH DELETE
/api/v1/operations/purchases/<id>/advance/       POST
/api/v1/operations/purchases/<id>/pdf/           GET

/api/v1/operations/requests/                     GET POST
/api/v1/operations/requests/<id>/               GET PATCH DELETE
/api/v1/operations/requests/<id>/advance/        POST

/api/v1/operations/deliveries/                   GET POST
/api/v1/operations/deliveries/<id>/              GET PATCH DELETE
/api/v1/operations/deliveries/<id>/advance/      POST
/api/v1/operations/deliveries/<id>/pdf/          GET

/api/v1/operations/external-customers/           GET POST
/api/v1/operations/external-sales/               GET POST
/api/v1/operations/external-sales/<id>/confirm/  POST

/api/v1/operations/daily-reports/                GET POST
/api/v1/operations/expenses/                     GET POST
/api/v1/operations/expenses/<id>/advance/        POST
/api/v1/operations/cash-collections/             GET POST
/api/v1/operations/supplier-payments/            GET POST

/api/v1/operations/inventory/stock/              GET
/api/v1/operations/inventory/ledger/             GET
/api/v1/operations/inventory/adjustments/        GET POST
```

### Accounting
```
/api/v1/accounting/accounts/                     GET POST
/api/v1/accounting/accounts/<id>/                GET PATCH DELETE
/api/v1/accounting/journal-entries/              GET POST
/api/v1/accounting/journal-entries/<id>/         GET PATCH
/api/v1/accounting/bank-accounts/                GET POST
/api/v1/accounting/bank-transactions/            GET POST
/api/v1/accounting/trial-balance/                GET
/api/v1/accounting/profit-and-loss/              GET  ?date_from=&date_to=&branch=
/api/v1/accounting/balance-sheet/                GET
/api/v1/accounting/ledger/                       GET  ?account=
/api/v1/accounting/fiscal-periods/               GET POST
/api/v1/accounting/fiscal-periods/<id>/close/    POST
/api/v1/accounting/fiscal-periods/<id>/reopen/   POST
```

### Reports
```
/api/v1/reports/sales/                           GET  ?date_from=&date_to=&branch=
/api/v1/reports/purchases/                       GET  ?date_from=&date_to=&supplier=
/api/v1/reports/expenses/                        GET  ?date_from=&date_to=&branch=
/api/v1/reports/cash-flow/                       GET  ?date_from=&date_to=&branch=
/api/v1/reports/branch-performance/              GET  ?date_from=&date_to=
/api/v1/reports/branch-profitability/            GET  ?date_from=&date_to=
/api/v1/reports/sales-van-profitability/         GET  ?date_from=&date_to=
/api/v1/reports/consolidated-profit/             GET  ?date_from=&date_to=
/api/v1/reports/ar-aging/                        GET  ?as_of=&branch=
/api/v1/reports/ar-aging/pdf/                    GET  ?as_of=&branch=
/api/v1/reports/top-products/                    GET  ?date_from=&date_to=&limit=
/api/v1/reports/top-suppliers/                   GET  ?date_from=&date_to=&limit=
/api/v1/reports/inventory-summary/               GET  ?date_from=&date_to=
```

### HR & Payroll
```
/api/v1/employees/                               GET POST
/api/v1/employees/<id>/                          GET PATCH DELETE
/api/v1/employees/departments/                   GET POST
/api/v1/employees/attendance/                    GET POST
/api/v1/employees/leaves/                        GET POST

/api/v1/payroll/                                 GET POST
/api/v1/payroll/<id>/                            GET PATCH
/api/v1/payroll/<id>/generate-slips/             POST
/api/v1/payroll/<id>/pdf/                        GET
/api/v1/payroll/slips/<id>/pdf/                  GET
```

### System
```
/api/v1/core/activity-logs/                      GET
/api/v1/dashboard/summary/                       GET
/api/v1/documents/                               GET POST
/api/v1/documents/<id>/                          GET DELETE
```

---

## Automatic Journal Posting

Every business transaction automatically creates a balanced journal entry:

| Transaction | Debit | Credit |
|-------------|-------|--------|
| Purchase posted | Inventory (1200) | Accounts Payable (2000) |
| Delivery delivered | COGS (5000) + Branch Cost | Sales Revenue (4000) + Inventory (1200) |
| Expense posted | Misc Expense (5900) | Cash on Hand (1000) |
| Cash collection | Cash on Hand (1000) | Accounts Receivable (1100) |
| External sale confirmed | Cash on Hand (1000) | Other Income (4100) |
| Supplier payment | Accounts Payable (2000) | Cash at Bank (1010) |
| Payroll paid | Salaries Expense (5100) | Cash on Hand (1000) |

---

## PDF Documents

| Document | Endpoint |
|----------|----------|
| Delivery Note | `GET /api/v1/operations/deliveries/<id>/pdf/` |
| Purchase Order | `GET /api/v1/operations/purchases/<id>/pdf/` |
| Payslip (single) | `GET /api/v1/payroll/slips/<id>/pdf/` |
| Payroll Run (all slips) | `GET /api/v1/payroll/<id>/pdf/` |
| AR Aging Report | `GET /api/v1/reports/ar-aging/pdf/?as_of=YYYY-MM-DD` |

---

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Django 5.1, DRF 3.15, SimpleJWT |
| Database | PostgreSQL 16 |
| Cache/Queue | Redis 7, Celery 5 (ready) |
| Frontend | React 18, TypeScript, Vite 5 |
| Styling | Tailwind CSS 3 |
| State | TanStack Query v5, Zustand |
| Forms | React Hook Form + useFieldArray |
| PDF | ReportLab 4, pypdf 4 |
| Infra | Docker Compose |
