import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { getDashboardSummary } from '../../api/dashboard'
import api from '../../api/axios'
import { formatMoney } from '../../utils/format'
import { Spinner } from '../../components/common/Spinner'
import { PageHeader } from '../../components/common/PageHeader'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, LineChart, Line, Legend,
} from 'recharts'

function StatCard({ label, value, icon, color, sub }: {
  label: string; value: string; icon: string; color: string; sub?: string
}) {
  return (
    <div className="card flex items-center gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center text-2xl shrink-0 ${color}`}>
        {icon}
      </div>
      <div className="min-w-0">
        <div className="text-xs text-gray-500 truncate">{label}</div>
        <div className="text-xl font-bold text-gray-900 mt-0.5">{value}</div>
        {sub && <div className="text-xs text-gray-400 mt-0.5">{sub}</div>}
      </div>
    </div>
  )
}

export default function DashboardPage() {
  const { data: summaryData, isLoading } = useQuery({
    queryKey: ['dashboard'],
    queryFn: getDashboardSummary,
  })

  const today = new Date().toISOString().slice(0, 10)
  const monthStart = today.slice(0, 8) + '01'

  const { data: branchPerfData } = useQuery({
    queryKey: ['dash-branch-perf'],
    queryFn: () => api.get('/reports/branch-performance/', {
      params: { date_from: monthStart, date_to: today }
    }),
  })

  const { data: profitData } = useQuery({
    queryKey: ['dash-profit'],
    queryFn: () => api.get('/reports/branch-profitability/', {
      params: { date_from: monthStart, date_to: today }
    }),
  })

  const d = summaryData?.data
  const branchPerf = branchPerfData?.data?.by_branch || []
  const profitBranches = profitData?.data?.branches || []

  const chartData = branchPerf.slice(0, 8).map((b: any) => ({
    name: b.branch__name?.split(' ').slice(-1)[0] || b.branch__name,
    cash: Math.round(b.total_cash || 0),
    pos:  Math.round(b.total_pos  || 0),
  }))

  const profitChart = profitBranches.slice(0, 8).map((b: any) => ({
    name:   b.branch_name?.split(' ').slice(-1)[0] || b.branch_name,
    profit: Math.round(b.net_profit),
    sales:  Math.round(b.total_sales),
  }))

  if (isLoading) return <Spinner size="lg" />

  const net = d?.mtd?.net ?? 0

  return (
    <div>
      <PageHeader
        title="Dashboard"
        subtitle={`Month to date — ${new Date().toLocaleDateString('en-SA', { month: 'long', year: 'numeric' })}`}
      />

      {/* KPI row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard label="MTD Sales"         value={formatMoney(d?.mtd?.sales ?? 0)}        icon="📈" color="bg-green-50"  sub="Delivered" />
        <StatCard label="MTD Purchases"     value={formatMoney(d?.mtd?.purchases ?? 0)}    icon="🛒" color="bg-blue-50"   sub="Posted" />
        <StatCard label="MTD Expenses"      value={formatMoney(d?.mtd?.expenses ?? 0)}     icon="💸" color="bg-red-50"    sub="Posted" />
        <StatCard label="Cash Collections"  value={formatMoney(d?.mtd?.cash_collections ?? 0)} icon="💰" color="bg-yellow-50" sub="Month to date" />
      </div>

      {/* Net profit banner */}
      <div className={`card mb-6 flex items-center justify-between ${net >= 0 ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'} border`}>
        <div>
          <div className="text-sm text-gray-500">MTD Net Position (Sales − Purchases − Expenses)</div>
          <div className={`text-3xl font-bold mt-1 ${net >= 0 ? 'text-green-700' : 'text-red-700'}`}>
            {formatMoney(net)}
          </div>
        </div>
        <div className="text-right text-sm space-y-1 text-gray-500">
          <div>Today Cash: <strong className="text-gray-800">{formatMoney(d?.today?.cash_sales ?? 0)}</strong></div>
          <div>Today POS:  <strong className="text-gray-800">{formatMoney(d?.today?.pos_sales  ?? 0)}</strong></div>
          <div>Active Employees: <strong className="text-gray-800">{d?.counts?.active_employees ?? 0}</strong></div>
        </div>
      </div>

      {/* Charts row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Branch Sales Bar Chart */}
        <div className="card">
          <h3 className="mb-4">MTD Sales by Branch</h3>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={chartData} margin={{ top: 0, right: 0, left: 10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} tickFormatter={v => `${(v/1000).toFixed(0)}k`} />
                <Tooltip formatter={(v: any) => formatMoney(v)} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="cash" name="Cash" fill="#1e3a5f" radius={[3,3,0,0]} />
                <Bar dataKey="pos"  name="POS"  fill="#f59e0b" radius={[3,3,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-52 flex items-center justify-center text-gray-400 text-sm">
              No daily report data for this month yet
            </div>
          )}
        </div>

        {/* Branch Profitability Chart */}
        <div className="card">
          <h3 className="mb-4">MTD Profit by Branch</h3>
          {profitChart.length > 0 ? (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={profitChart} margin={{ top: 0, right: 0, left: 10, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} tickFormatter={v => `${(v/1000).toFixed(0)}k`} />
                <Tooltip formatter={(v: any) => formatMoney(v)} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="sales"  name="Sales"  fill="#3b82f6" radius={[3,3,0,0]} />
                <Bar dataKey="profit" name="Profit"
                  fill="#22c55e"
                  radius={[3,3,0,0]}
                  label={false}
                />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-52 flex items-center justify-center text-gray-400 text-sm">
              No profitability data yet
            </div>
          )}
        </div>
      </div>

      {/* Quick stats grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="card">
          <h3 className="mb-3 text-sm">Today at a Glance</h3>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-500">Cash Sales</span>
              <span className="font-medium">{formatMoney(d?.today?.cash_sales ?? 0)}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">POS Sales</span>
              <span className="font-medium">{formatMoney(d?.today?.pos_sales ?? 0)}</span>
            </div>
            <div className="flex justify-between border-t pt-2">
              <span className="font-medium text-gray-700">Total Today</span>
              <span className="font-bold text-brand">
                {formatMoney((d?.today?.cash_sales ?? 0) + (d?.today?.pos_sales ?? 0))}
              </span>
            </div>
          </div>
        </div>

        <div className="card">
          <h3 className="mb-3 text-sm">MTD Summary</h3>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between"><span className="text-gray-500">Revenue</span><span className="text-green-700 font-medium">{formatMoney(d?.mtd?.sales ?? 0)}</span></div>
            <div className="flex justify-between"><span className="text-gray-500">Purchases</span><span className="text-blue-700 font-medium">({formatMoney(d?.mtd?.purchases ?? 0)})</span></div>
            <div className="flex justify-between"><span className="text-gray-500">Expenses</span><span className="text-red-600 font-medium">({formatMoney(d?.mtd?.expenses ?? 0)})</span></div>
            <div className="flex justify-between border-t pt-2">
              <span className="font-medium">Net</span>
              <span className={`font-bold ${net >= 0 ? 'text-green-700' : 'text-red-700'}`}>{formatMoney(net)}</span>
            </div>
          </div>
        </div>

        <div className="card">
          <h3 className="mb-3 text-sm">Headcount</h3>
          <div className="text-4xl font-bold text-brand mt-2">{d?.counts?.active_employees ?? 0}</div>
          <div className="text-sm text-gray-400 mt-1">Active employees</div>
        </div>
      </div>
    </div>
  )
}
