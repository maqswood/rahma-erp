import React from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

const NAV_GROUPS = [
  {
    label: 'Overview',
    items: [
      { label: 'Dashboard', icon: '📊', to: '/' },
    ],
  },
  {
    label: 'Master Data',
    items: [
      { label: 'Branches',  icon: '🏪', to: '/branches',  roles: ['owner','accountant'] },
      { label: 'Suppliers', icon: '🚚', to: '/suppliers', roles: ['owner','accountant','sales_van_manager'] },
      { label: 'Products',  icon: '📦', to: '/products' },
    ],
  },
  {
    label: 'Purchasing',
    items: [
      { label: 'Purchases',         icon: '🛒', to: '/operations/purchases',          roles: ['owner','accountant','sales_van_manager','sales_van_staff'] },
      { label: 'Purchase Returns',  icon: '↩️',  to: '/operations/purchase-returns',   roles: ['owner','accountant','sales_van_manager'] },
      { label: 'Supplier Payments', icon: '💳', to: '/operations/supplier-payments',   roles: ['owner','accountant'] },
    ],
  },
  {
    label: 'Sales & Delivery',
    items: [
      { label: 'Branch Requests', icon: '📋', to: '/operations/requests',          roles: ['owner','accountant','branch_manager','sales_van_manager'] },
      { label: 'Deliveries',      icon: '🚛', to: '/operations/deliveries',        roles: ['owner','accountant','sales_van_manager','sales_van_staff'] },
      { label: 'External Sales',  icon: '🏷️',  to: '/operations/external-sales',   roles: ['owner','accountant','sales_van_manager','sales_van_staff'] },
    ],
  },
  {
    label: 'Branch Operations',
    items: [
      { label: 'Daily Reports',    icon: '📅', to: '/operations/daily-reports',    roles: ['owner','accountant','branch_manager'] },
      { label: 'Expenses',         icon: '💸', to: '/operations/expenses' },
      { label: 'Cash Collections', icon: '💰', to: '/operations/cash-collections', roles: ['owner','accountant','cash_collector'] },
    ],
  },
  {
    label: 'Inventory',
    items: [
      { label: 'Stock Levels',  icon: '🏭', to: '/operations/inventory' },
      { label: 'Valuation',     icon: '💎', to: '/operations/inventory/valuation',   roles: ['owner','accountant'] },
      { label: 'Adjustments',   icon: '✏️',  to: '/operations/inventory/adjustments', roles: ['owner','accountant','sales_van_manager'] },
    ],
  },
  {
    label: 'Finance',
    roles: ['owner','accountant'],
    items: [
      { label: 'Accounting',         icon: '📒', to: '/accounting',                       roles: ['owner','accountant'] },
      { label: 'Financials',         icon: '⚖️',  to: '/accounting/financials',            roles: ['owner','accountant'] },
      { label: 'Bank Reconciliation',icon: '🏦', to: '/accounting/bank-reconciliation',   roles: ['owner','accountant'] },
      { label: 'Fiscal Periods',     icon: '📆', to: '/accounting/fiscal-periods',        roles: ['owner'] },
      { label: 'Activity Log',       icon: '🔍', to: '/accounting/activity-log',          roles: ['owner'] },
      { label: 'User Management',    icon: '👤', to: '/users',                            roles: ['owner'] },
    ],
  },
  {
    label: 'HR & Payroll',
    roles: ['owner','accountant'],
    items: [
      { label: 'Employees', icon: '👥', to: '/employees', roles: ['owner','accountant'] },
      { label: 'Payroll',   icon: '💵', to: '/payroll',   roles: ['owner','accountant'] },
    ],
  },
  {
    label: 'Reports',
    roles: ['owner','accountant','auditor'],
    items: [
      { label: 'Sales & Expenses', icon: '📉', to: '/reports',               roles: ['owner','accountant','auditor'] },
      { label: 'AR Aging',         icon: '⏱',  to: '/reports/ar-aging',      roles: ['owner','accountant','auditor'] },
      { label: 'Profitability',    icon: '📈', to: '/reports/profitability',  roles: ['owner','accountant','auditor'] },
      { label: 'Management',       icon: '🏆', to: '/reports/management',     roles: ['owner','accountant','auditor'] },
    ],
  },
]

export function Sidebar({ collapsed, onCollapse }: { collapsed: boolean; onCollapse: () => void }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const canSee = (roles?: string[]) =>
    !roles || (user?.role && roles.includes(user.role))

  return (
    <aside className={`h-screen flex flex-col bg-brand text-white transition-all duration-300 ${collapsed ? 'w-16' : 'w-64'} shrink-0`}>
      {/* Logo */}
      <div className="flex items-center gap-3 p-4 border-b border-white/10">
        <div className="w-8 h-8 bg-primary-500 rounded-lg flex items-center justify-center font-bold text-brand shrink-0 text-sm">R</div>
        {!collapsed && <span className="font-bold text-lg tracking-tight">Rahma ERP</span>}
        <button onClick={onCollapse} className="ml-auto text-white/60 hover:text-white text-base">
          {collapsed ? '→' : '←'}
        </button>
      </div>

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-3">
        {NAV_GROUPS.map((group) => {
          if (!canSee(group.roles)) return null
          const visible = group.items.filter(i => canSee(i.roles))
          if (!visible.length) return null
          return (
            <div key={group.label}>
              {!collapsed && (
                <div className="text-white/30 text-xs font-semibold uppercase tracking-widest px-3 mb-1">
                  {group.label}
                </div>
              )}
              <div className="space-y-0.5">
                {visible.map(item => (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.to === '/'}
                    className={({ isActive }) =>
                      `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                        isActive
                          ? 'bg-white/20 text-white font-medium'
                          : 'text-white/65 hover:bg-white/10 hover:text-white'
                      }`
                    }
                  >
                    <span className="text-base shrink-0 w-5 text-center">{item.icon}</span>
                    {!collapsed && <span className="truncate">{item.label}</span>}
                  </NavLink>
                ))}
              </div>
            </div>
          )
        })}
      </nav>

      {/* User */}
      <div className="p-4 border-t border-white/10 shrink-0">
        {!collapsed && (
          <div className="mb-3">
            <div className="font-semibold text-white/90 text-sm">{user?.full_name}</div>
            <div className="text-white/50 text-xs mt-0.5 capitalize">{user?.role?.replace(/_/g, ' ')}</div>
            {user?.branch_name && <div className="text-white/35 text-xs">{user.branch_name}</div>}
          </div>
        )}
        <button onClick={handleLogout}
          className="flex items-center gap-2 text-white/50 hover:text-white text-sm transition-colors w-full">
          <span className="w-5 text-center">🚪</span>
          {!collapsed && 'Sign out'}
        </button>
      </div>
    </aside>
  )
}
