import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { getSalesReport, getPurchaseReport, getExpenseReport, getCashFlowReport } from '../../api/reports'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { formatMoney } from '../../utils/format'

export default function ReportsPage() {
  const today = new Date().toISOString().slice(0,10)
  const [from, setFrom] = useState(today.slice(0,8)+'01')
  const [to, setTo] = useState(today)
  const [active, setActive] = useState<'sales'|'purchases'|'expenses'|'cashflow'>('sales')

  const params = { date_from: from, date_to: to }
  const sales = useQuery({ queryKey: ['rpt-sales', params], queryFn: () => getSalesReport(params), enabled: active === 'sales' })
  const purchases = useQuery({ queryKey: ['rpt-purchases', params], queryFn: () => getPurchaseReport(params), enabled: active === 'purchases' })
  const expenses = useQuery({ queryKey: ['rpt-expenses', params], queryFn: () => getExpenseReport(params), enabled: active === 'expenses' })
  const cashflow = useQuery({ queryKey: ['rpt-cashflow', params], queryFn: () => getCashFlowReport(params), enabled: active === 'cashflow' })

  const TABS = [
    { key: 'sales', label: '📈 Sales' }, { key: 'purchases', label: '🛒 Purchases' },
    { key: 'expenses', label: '💸 Expenses' }, { key: 'cashflow', label: '💰 Cash Flow' },
  ] as const

  const current = { sales: sales.data?.data, purchases: purchases.data?.data, expenses: expenses.data?.data, cashflow: cashflow.data?.data }[active]
  const loading = { sales: sales.isLoading, purchases: purchases.isLoading, expenses: expenses.isLoading, cashflow: cashflow.isLoading }[active]

  return (
    <div>
      <PageHeader title="Reports" />
      {/* Filters */}
      <div className="card mb-6 flex flex-wrap gap-4 items-end">
        <div><label className="label">From</label><input className="input" type="date" value={from} onChange={e => setFrom(e.target.value)} /></div>
        <div><label className="label">To</label><input className="input" type="date" value={to} onChange={e => setTo(e.target.value)} /></div>
      </div>
      {/* Tabs */}
      <div className="flex gap-2 mb-6 border-b border-gray-200">
        {TABS.map(t => (
          <button key={t.key} onClick={() => setActive(t.key)}
            className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors ${active === t.key ? 'border-brand text-brand' : 'border-transparent text-gray-500 hover:text-gray-700'}`}>
            {t.label}
          </button>
        ))}
      </div>
      {/* Content */}
      {loading ? <Spinner /> : current ? (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {active === 'sales' && <>
            <div className="card"><div className="text-sm text-gray-500">Total Sales</div><div className="text-2xl font-bold text-green-600 mt-1">{formatMoney(current.summary?.total_sales ?? 0)}</div></div>
            <div className="card"><div className="text-sm text-gray-500">Deliveries</div><div className="text-2xl font-bold mt-1">{current.summary?.count ?? 0}</div></div>
          </>}
          {active === 'purchases' && <>
            <div className="card"><div className="text-sm text-gray-500">Total Purchases</div><div className="text-2xl font-bold text-blue-600 mt-1">{formatMoney(current.summary?.total_purchases ?? 0)}</div></div>
            <div className="card"><div className="text-sm text-gray-500">Purchase Orders</div><div className="text-2xl font-bold mt-1">{current.summary?.count ?? 0}</div></div>
          </>}
          {active === 'expenses' && <>
            <div className="card"><div className="text-sm text-gray-500">Total Expenses</div><div className="text-2xl font-bold text-red-600 mt-1">{formatMoney(current.summary?.total_expenses ?? 0)}</div></div>
            <div className="card"><div className="text-sm text-gray-500">Expense Items</div><div className="text-2xl font-bold mt-1">{current.summary?.count ?? 0}</div></div>
          </>}
          {active === 'cashflow' && <>
            <div className="card"><div className="text-sm text-gray-500">Cash In</div><div className="text-2xl font-bold text-green-600 mt-1">{formatMoney(current.total_cash_in ?? 0)}</div></div>
            <div className="card"><div className="text-sm text-gray-500">Cash Out</div><div className="text-2xl font-bold text-red-600 mt-1">{formatMoney(current.total_cash_out ?? 0)}</div></div>
            <div className="card"><div className="text-sm text-gray-500">Net</div><div className={`text-2xl font-bold mt-1 ${(current.net ?? 0) >= 0 ? 'text-green-600' : 'text-red-600'}`}>{formatMoney(current.net ?? 0)}</div></div>
          </>}
        </div>
      ) : null}
    </div>
  )
}
