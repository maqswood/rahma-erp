import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { getDashboardSummary } from '../../api/dashboard'
import { formatMoney } from '../../utils/format'
import { Spinner } from '../../components/common/Spinner'
import { PageHeader } from '../../components/common/PageHeader'

function StatCard({ label, value, icon, color }: { label: string; value: string; icon: string; color: string }) {
  return (
    <div className="card flex items-center gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center text-2xl ${color}`}>{icon}</div>
      <div>
        <div className="text-sm text-gray-500">{label}</div>
        <div className="text-xl font-bold text-gray-900">{value}</div>
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const { data, isLoading } = useQuery({ queryKey: ['dashboard'], queryFn: getDashboardSummary })
  const d = data?.data

  if (isLoading) return <Spinner size="lg" />

  return (
    <div>
      <PageHeader title="Dashboard" subtitle={`Month to Date — ${d?.period?.month_start}`} />
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <StatCard label="MTD Sales" value={formatMoney(d?.mtd?.sales ?? 0)} icon="📈" color="bg-green-50" />
        <StatCard label="MTD Purchases" value={formatMoney(d?.mtd?.purchases ?? 0)} icon="🛒" color="bg-blue-50" />
        <StatCard label="MTD Expenses" value={formatMoney(d?.mtd?.expenses ?? 0)} icon="💸" color="bg-red-50" />
        <StatCard label="Cash Collections" value={formatMoney(d?.mtd?.cash_collections ?? 0)} icon="💰" color="bg-yellow-50" />
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="card">
          <h3 className="mb-3">Today's Sales</h3>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between"><span className="text-gray-500">Cash</span><span className="font-medium">{formatMoney(d?.today?.cash_sales ?? 0)}</span></div>
            <div className="flex justify-between"><span className="text-gray-500">POS</span><span className="font-medium">{formatMoney(d?.today?.pos_sales ?? 0)}</span></div>
          </div>
        </div>
        <div className="card">
          <h3 className="mb-3">Net MTD</h3>
          <div className={`text-2xl font-bold ${(d?.mtd?.net ?? 0) >= 0 ? 'text-green-600' : 'text-red-600'}`}>{formatMoney(d?.mtd?.net ?? 0)}</div>
          <p className="text-xs text-gray-500 mt-1">Sales - Purchases - Expenses</p>
        </div>
        <div className="card">
          <h3 className="mb-3">Active Employees</h3>
          <div className="text-2xl font-bold text-brand">{d?.counts?.active_employees ?? 0}</div>
        </div>
      </div>
    </div>
  )
}
