import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import { Layout } from './components/layout/Layout'
import { ProtectedRoute } from './components/layout/ProtectedRoute'
import LoginPage from './pages/auth/LoginPage'
import DashboardPage from './pages/dashboard/DashboardPage'
import BranchesPage from './pages/branches/BranchesPage'
import SuppliersPage from './pages/suppliers/SuppliersPage'
import ProductsPage from './pages/products/ProductsPage'
import PurchasesPage from './pages/operations/PurchasesPage'
import BranchRequestsPage from './pages/operations/BranchRequestsPage'
import DeliveriesPage from './pages/operations/DeliveriesPage'
import DailyReportsPage from './pages/operations/DailyReportsPage'
import ExpensesPage from './pages/operations/ExpensesPage'
import CashCollectionsPage from './pages/operations/CashCollectionsPage'
import InventoryPage from './pages/operations/InventoryPage'
import AccountingPage from './pages/accounting/AccountingPage'
import EmployeesPage from './pages/employees/EmployeesPage'
import PayrollPage from './pages/payroll/PayrollPage'
import ReportsPage from './pages/reports/ReportsPage'
import ARAgingPage from './pages/reports/ARAgingPage'

export default function App() {
  return (
    <AuthProvider>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route path="/" element={<ProtectedRoute><Layout /></ProtectedRoute>}>
          <Route index element={<DashboardPage />} />
          <Route path="branches" element={<BranchesPage />} />
          <Route path="suppliers" element={<SuppliersPage />} />
          <Route path="products" element={<ProductsPage />} />
          <Route path="operations/purchases" element={<PurchasesPage />} />
          <Route path="operations/requests" element={<BranchRequestsPage />} />
          <Route path="operations/deliveries" element={<DeliveriesPage />} />
          <Route path="operations/daily-reports" element={<DailyReportsPage />} />
          <Route path="operations/expenses" element={<ExpensesPage />} />
          <Route path="operations/cash-collections" element={<CashCollectionsPage />} />
          <Route path="operations/inventory" element={<InventoryPage />} />
          <Route path="accounting" element={<AccountingPage />} />
          <Route path="employees" element={<EmployeesPage />} />
          <Route path="payroll" element={<PayrollPage />} />
          <Route path="reports" element={<ReportsPage />} />
          <Route path="reports/ar-aging" element={<ARAgingPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </AuthProvider>
  )
}
