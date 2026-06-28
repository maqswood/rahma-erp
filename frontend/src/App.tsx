import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { Layout } from './components/layout/Layout'
import { ProtectedRoute } from './components/layout/ProtectedRoute'

// Auth
import LoginPage           from './pages/auth/LoginPage'
import ForgotPasswordPage  from './pages/auth/ForgotPasswordPage'
import ResetPasswordPage   from './pages/auth/ResetPasswordPage'

// Dashboard
import DashboardPage from './pages/dashboard/DashboardPage'

// Users
import UsersPage from './pages/users/UsersPage'

// Master data
import BranchesPage  from './pages/branches/BranchesPage'
import SuppliersPage from './pages/suppliers/SuppliersPage'
import ProductsPage  from './pages/products/ProductsPage'

// Operations
import PurchasesPage           from './pages/operations/PurchasesPage'
import PurchaseReturnsPage     from './pages/operations/PurchaseReturnsPage'
import BranchRequestsPage      from './pages/operations/BranchRequestsPage'
import DeliveriesPage          from './pages/operations/DeliveriesPage'
import DailyReportsPage        from './pages/operations/DailyReportsPage'
import ExpensesPage            from './pages/operations/ExpensesPage'
import CashCollectionsPage     from './pages/operations/CashCollectionsPage'
import InventoryPage           from './pages/operations/InventoryPage'
import InventoryAdjustmentsPage from './pages/operations/InventoryAdjustmentsPage'
import InventoryValuationPage  from './pages/operations/InventoryValuationPage'
import ExternalSalesPage       from './pages/operations/ExternalSalesPage'
import SupplierPaymentsPage    from './pages/operations/SupplierPaymentsPage'

// Finance
import AccountingPage          from './pages/accounting/AccountingPage'
import FinancialStatementsPage from './pages/accounting/FinancialStatementsPage'
import BankReconciliationPage  from './pages/accounting/BankReconciliationPage'
import FiscalPeriodsPage       from './pages/accounting/FiscalPeriodsPage'
import ActivityLogPage         from './pages/accounting/ActivityLogPage'

// HR
import EmployeesPage from './pages/employees/EmployeesPage'
import PayrollPage   from './pages/payroll/PayrollPage'

// Reports
import ReportsPage          from './pages/reports/ReportsPage'
import ARAgingPage          from './pages/reports/ARAgingPage'
import ProfitabilityPage    from './pages/reports/ProfitabilityPage'
import ManagementReportsPage from './pages/reports/ManagementReportsPage'

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        {/* Public */}
        <Route path="/login"                          element={<LoginPage />} />
        <Route path="/forgot-password"                element={<ForgotPasswordPage />} />
        <Route path="/reset-password/:uid/:token"     element={<ResetPasswordPage />} />

        {/* Protected */}
        <Route path="/" element={<ProtectedRoute><Layout /></ProtectedRoute>}>
          <Route index element={<DashboardPage />} />

          {/* Users */}
          <Route path="users" element={<ProtectedRoute roles={['owner']}><UsersPage /></ProtectedRoute>} />

          {/* Master data */}
          <Route path="branches"  element={<BranchesPage />} />
          <Route path="suppliers" element={<SuppliersPage />} />
          <Route path="products"  element={<ProductsPage />} />

          {/* Operations */}
          <Route path="operations/purchases"              element={<PurchasesPage />} />
          <Route path="operations/purchase-returns"       element={<PurchaseReturnsPage />} />
          <Route path="operations/requests"               element={<BranchRequestsPage />} />
          <Route path="operations/deliveries"             element={<DeliveriesPage />} />
          <Route path="operations/daily-reports"          element={<DailyReportsPage />} />
          <Route path="operations/expenses"               element={<ExpensesPage />} />
          <Route path="operations/cash-collections"       element={<CashCollectionsPage />} />
          <Route path="operations/inventory"              element={<InventoryPage />} />
          <Route path="operations/inventory/adjustments"  element={<InventoryAdjustmentsPage />} />
          <Route path="operations/inventory/valuation"    element={<InventoryValuationPage />} />
          <Route path="operations/external-sales"         element={<ExternalSalesPage />} />
          <Route path="operations/supplier-payments"      element={<SupplierPaymentsPage />} />

          {/* Finance */}
          <Route path="accounting"                    element={<AccountingPage />} />
          <Route path="accounting/financials"         element={<FinancialStatementsPage />} />
          <Route path="accounting/bank-reconciliation" element={<BankReconciliationPage />} />
          <Route path="accounting/fiscal-periods"     element={<FiscalPeriodsPage />} />
          <Route path="accounting/activity-log"       element={<ActivityLogPage />} />

          {/* HR */}
          <Route path="employees" element={<EmployeesPage />} />
          <Route path="payroll"   element={<PayrollPage />} />

          {/* Reports */}
          <Route path="reports"                element={<ReportsPage />} />
          <Route path="reports/ar-aging"       element={<ARAgingPage />} />
          <Route path="reports/profitability"  element={<ProfitabilityPage />} />
          <Route path="reports/management"     element={<ManagementReportsPage />} />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </AuthProvider>
  )
}
