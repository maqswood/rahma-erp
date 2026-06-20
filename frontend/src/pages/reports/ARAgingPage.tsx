import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { formatMoney } from '../../utils/format'

interface AgingBuckets { current: number; b31_60: number; b61_90: number; b91_plus: number }
interface BranchAging {
  branch_id: string; branch_code: string; branch_name: string
  total_delivered: number; total_collected: number; net_balance: number
  aging: AgingBuckets
}

function BucketBar({ aging, total }: { aging: AgingBuckets; total: number }) {
  if (total === 0) return <div className="text-xs text-gray-400">—</div>
  const segments = [
    { key: 'current', color: 'bg-green-400',  label: '0-30d' },
    { key: 'b31_60',  color: 'bg-yellow-400', label: '31-60d' },
    { key: 'b61_90',  color: 'bg-orange-400', label: '61-90d' },
    { key: 'b91_plus',color: 'bg-red-500',    label: '91+d' },
  ] as const
  return (
    <div className="flex h-3 rounded overflow-hidden w-full gap-px">
      {segments.map(({ key, color }) => {
        const pct = total > 0 ? ((aging[key] / total) * 100) : 0
        return pct > 0 ? (
          <div key={key} className={`${color} h-full`} style={{ width: `${pct}%` }}
            title={`${key}: ${formatMoney(aging[key])}`} />
        ) : null
      })}
    </div>
  )
}

export default function ARAgingPage() {
  const today = new Date().toISOString().slice(0, 10)
  const [asOf, setAsOf]   = useState(today)
  const [branch, setBranch] = useState('')

  const params = { as_of: asOf, ...(branch ? { branch } : {}) }

  const { data, isLoading, refetch } = useQuery({
    queryKey: ['ar-aging', params],
    queryFn: () => api.get('/reports/ar-aging/', { params }),
  })

  const result = data?.data
  const branches: BranchAging[] = result?.branches || []

  const totals = branches.reduce(
    (acc, b) => ({
      delivered: acc.delivered + b.total_delivered,
      collected: acc.collected + b.total_collected,
      balance:   acc.balance   + b.net_balance,
      current:   acc.current   + b.aging.current,
      b31_60:    acc.b31_60   + b.aging.b31_60,
      b61_90:    acc.b61_90   + b.aging.b61_90,
      b91_plus:  acc.b91_plus + b.aging.b91_plus,
    }),
    { delivered: 0, collected: 0, balance: 0, current: 0, b31_60: 0, b61_60: 0, b61_90: 0, b91_plus: 0 }
  )

  const handleDownloadPDF = () => {
    const q = new URLSearchParams(params as any).toString()
    window.open(`/api/v1/reports/ar-aging/pdf/?${q}`, '_blank')
  }

  return (
    <div>
      <PageHeader
        title="AR Aging Report"
        subtitle="Branch receivables vs cash collected, bucketed by overdue days"
        action={
          <button className="btn-primary" onClick={handleDownloadPDF}>
            ⬇ Download PDF
          </button>
        }
      />

      {/* Filters */}
      <div className="card mb-6 flex flex-wrap gap-4 items-end">
        <div>
          <label className="label">As of Date</label>
          <input className="input" type="date" value={asOf} onChange={e => setAsOf(e.target.value)} />
        </div>
        <button className="btn-secondary" onClick={() => refetch()}>Apply</button>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        {[
          { label: '0 – 30 days',  value: totals.current,  color: 'border-l-green-400' },
          { label: '31 – 60 days', value: totals.b31_60,   color: 'border-l-yellow-400' },
          { label: '61 – 90 days', value: totals.b61_90,   color: 'border-l-orange-400' },
          { label: '91+ days',     value: totals.b91_plus, color: 'border-l-red-500' },
        ].map(({ label, value, color }) => (
          <div key={label} className={`card border-l-4 ${color}`}>
            <div className="text-xs text-gray-500">{label}</div>
            <div className="font-bold text-lg mt-1">{formatMoney(value)}</div>
          </div>
        ))}
      </div>

      {/* Net balance banner */}
      <div className={`card mb-6 flex items-center justify-between ${totals.balance > 0 ? 'bg-red-50 border-red-200' : 'bg-green-50 border-green-200'} border`}>
        <div>
          <div className="text-sm text-gray-500">Total Net Balance (Delivered − Collected)</div>
          <div className={`text-2xl font-bold mt-1 ${totals.balance > 0 ? 'text-red-700' : 'text-green-700'}`}>
            {formatMoney(totals.balance)}
          </div>
        </div>
        <div className="text-right text-sm text-gray-500">
          <div>Delivered: <span className="font-semibold text-gray-800">{formatMoney(totals.delivered)}</span></div>
          <div>Collected: <span className="font-semibold text-gray-800">{formatMoney(totals.collected)}</span></div>
        </div>
      </div>

      {/* Main table */}
      {isLoading ? <Spinner /> : (
        <div className="card p-0 table-container">
          <table>
            <thead>
              <tr>
                <th>Branch</th>
                <th className="text-right">0-30d</th>
                <th className="text-right">31-60d</th>
                <th className="text-right">61-90d</th>
                <th className="text-right">91+d</th>
                <th className="text-right">Collected</th>
                <th className="text-right">Net Balance</th>
                <th>Aging Bar</th>
              </tr>
            </thead>
            <tbody>
              {branches.map((b) => {
                const outstanding = b.total_delivered
                const isOverdue = b.net_balance > 0
                return (
                  <tr key={b.branch_id}>
                    <td>
                      <div className="font-semibold text-sm">{b.branch_name}</div>
                      <div className="text-xs text-gray-400">{b.branch_code}</div>
                    </td>
                    <td className="text-right text-sm">{formatMoney(b.aging.current)}</td>
                    <td className="text-right text-sm text-yellow-700">{formatMoney(b.aging.b31_60)}</td>
                    <td className="text-right text-sm text-orange-700">{formatMoney(b.aging.b61_90)}</td>
                    <td className="text-right text-sm text-red-700 font-medium">{formatMoney(b.aging.b91_plus)}</td>
                    <td className="text-right text-sm text-green-700">{formatMoney(b.total_collected)}</td>
                    <td className="text-right font-bold">
                      <span className={isOverdue ? 'text-red-700' : 'text-green-700'}>
                        {formatMoney(b.net_balance)}
                      </span>
                    </td>
                    <td className="w-32">
                      <BucketBar aging={b.aging} total={outstanding} />
                    </td>
                  </tr>
                )
              })}
              {/* Totals row */}
              {branches.length > 0 && (
                <tr className="bg-gray-50 font-semibold border-t-2 border-brand">
                  <td className="font-bold">TOTAL</td>
                  <td className="text-right text-sm">{formatMoney(totals.current)}</td>
                  <td className="text-right text-sm text-yellow-700">{formatMoney(totals.b31_60)}</td>
                  <td className="text-right text-sm text-orange-700">{formatMoney(totals.b61_90)}</td>
                  <td className="text-right text-sm text-red-700">{formatMoney(totals.b91_plus)}</td>
                  <td className="text-right text-sm text-green-700">{formatMoney(totals.collected)}</td>
                  <td className="text-right font-bold">
                    <span className={totals.balance > 0 ? 'text-red-700' : 'text-green-700'}>
                      {formatMoney(totals.balance)}
                    </span>
                  </td>
                  <td />
                </tr>
              )}
              {branches.length === 0 && (
                <tr><td colSpan={8} className="text-center text-gray-400 py-12">No data for selected period</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
