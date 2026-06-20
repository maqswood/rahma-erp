import React, { useState } from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../../context/AuthContext'

const NAV = [
  { label: 'Dashboard', icon: '📊', to: '/' },
  { label: 'Branches', icon: '🏪', to: '/branches', roles: ['owner','accountant'] },
  { label: 'Suppliers', icon: '🚚', to: '/suppliers', roles: ['owner','accountant','sales_van_manager'] },
  { label: 'Products', icon: '📦', to: '/products' },
  { label: 'Purchases', icon: '🛒', to: '/operations/purchases' },
  { label: 'Branch Requests', icon: '📋', to: '/operations/requests' },
  { label: 'Deliveries', icon: '🚛', to: '/operations/deliveries' },
  { label: 'Daily Reports', icon: '📅', to: '/operations/daily-reports' },
  { label: 'Expenses', icon: '💸', to: '/operations/expenses' },
  { label: 'Cash Collections', icon: '💰', to: '/operations/cash-collections' },
  { label: 'Inventory', icon: '🏭', to: '/operations/inventory' },
  { label: 'Accounting', icon: '📒', to: '/accounting', roles: ['owner','accountant'] },
  { label: 'Employees', icon: '👥', to: '/employees', roles: ['owner','accountant'] },
  { label: 'Payroll', icon: '💳', to: '/payroll', roles: ['owner','accountant'] },
  { label: 'Reports', icon: '📈', to: '/reports', roles: ['owner','accountant','auditor'] },
  { label: 'AR Aging', icon: '⏱', to: '/reports/ar-aging', roles: ['owner','accountant','auditor'] },
]

export function Sidebar({ collapsed, onCollapse }: { collapsed: boolean; onCollapse: () => void }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const filtered = NAV.filter(n => !n.roles || (user?.role && n.roles.includes(user.role)))

  return (
    <aside className={`h-screen flex flex-col bg-brand text-white transition-all duration-300 ${collapsed ? 'w-16' : 'w-64'} shrink-0`}>
      {/* Logo */}
      <div className="flex items-center gap-3 p-4 border-b border-white/10">
        <div className="w-8 h-8 bg-primary-500 rounded-lg flex items-center justify-center font-bold text-brand shrink-0">R</div>
        {!collapsed && <span className="font-bold text-lg tracking-tight">Rahma ERP</span>}
        <button onClick={onCollapse} className="ml-auto text-white/60 hover:text-white text-lg">{collapsed ? '→' : '←'}</button>
      </div>

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto py-4 space-y-1 px-2">
        {filtered.map(item => (
          <NavLink key={item.to} to={item.to} end={item.to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${isActive ? 'bg-white/20 text-white' : 'text-white/70 hover:bg-white/10 hover:text-white'}`
            }>
            <span className="text-base shrink-0">{item.icon}</span>
            {!collapsed && <span>{item.label}</span>}
          </NavLink>
        ))}
      </nav>

      {/* User */}
      <div className="p-4 border-t border-white/10">
        {!collapsed && (
          <div className="mb-2 text-xs text-white/60">
            <div className="font-medium text-white">{user?.full_name}</div>
            <div className="capitalize">{user?.role?.replace('_', ' ')}</div>
          </div>
        )}
        <button onClick={handleLogout} className="flex items-center gap-2 text-white/60 hover:text-white text-sm">
          <span>🚪</span>{!collapsed && 'Logout'}
        </button>
      </div>
    </aside>
  )
}
