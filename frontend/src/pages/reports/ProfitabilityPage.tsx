import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { formatMoney } from '../../utils/format'

type ProfitTab = 'branches' | 'salesvan' | 'consolidated'

export default function ProfitabilityPage() {
  const today = new Date().toISOString().slice(0, 10)
  const [from, setFrom] = useState(today.slice(0, 8) + '01')
  const [to, setTo]     = useState(today)
  const [tab, setTab]   = useState<ProfitTab>('consolidated')

  const params = { date_from: from, date_to: to }

  const consolidated = useQuery({ queryKey: ['consolidated', params], queryFn: () => api.get('/reports/consolidated-profit/', { params }), enabled: tab === 'consolidated' })
  const branches     = useQuery({ queryKey: ['branch-profit', params], queryFn: () => api.get('/reports/branch-profitability/', { params }), enabled: tab === 'branches' })
  const salesvan     = useQuery({ queryKey: ['sv-profit', params], queryFn: () => api.get('/reports/sales-van-profitability/', { params }), enabled: tab === 'salesvan' })

  const TABS: { key: ProfitTab; label: string }[] = [
    { key: 'consolidated', label: '🏢 Group Consolidated' },
    { key: 'branches',     label: '🏪 Branch Breakdown' },
    { key: 'salesvan',     label: '🚛 Sales Van' },
  ]

  const ProfitBadge = ({ value }: { value: number }) => (
    <span className={`font-bold ${value >= 0 ? 'text-green-700' : 'text-red-700'}`}>
      {formatMoney(value)}
    </span>
  )

  return (
    <div>
      <PageHeader title="Profitability Reports" />
      <div className="card mb-6 flex gap-4 items-end flex-wrap">
        <div><label className="label">From</label><input className="input" type="date" value={from} onChange={e => setFrom(e.target.value)} /></div>
        <div><label className="label">To</label><input className="input" type="date" value={to} onChange={e => setTo(e.target.value)} /></div>
      </div>
      <div className="flex gap-2 mb-6 border-b border-gray-200">
        {TABS.map(t => (
          <button key={t.key} onClick={() => setTab(t.key)}
            className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors ${tab === t.key ? 'border-brand text-brand' : 'border-transparent text-gray-500 hover:text-gray-700'}`}>
            {t.label}
          </button>
        ))}
      </div>

      {/* Consolidated */}
      {tab === 'consolidated' && (
        consolidated.isLoading ? <Spinner /> : consolidated.data?.data ? (() => {
          const d = consolidated.data.data
          return (
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="card text-center">
                  <div className="text-sm text-gray-500 mb-1">Branch Profits Total</div>
                  <ProfitBadge value={d.branch_profits} />
                </div>
                <div className="card text-center">
                  <div className="text-sm text-gray-500 mb-1">Sales Van Profit</div>
                  <ProfitBadge value={d.sales_van_profit} />
                </div>
                <div className={`card text-center border-2 ${d.group_net_profit >= 0 ? 'border-green-300 bg-green-50' : 'border-red-300 bg-red-50'}`}>
                  <div className="text-sm text-gray-500 mb-1">Group Net Profit</div>
                  <div className={`text-2xl font-bold ${d.group_net_profit >= 0 ? 'text-green-700' : 'text-red-700'}`}>{formatMoney(d.group_net_profit)}</div>
                </div>
              </div>
              <div className="card p-0 table-container">
                <table>
                  <thead><tr><th>Branch</th><th className="text-right">Sales</th><th className="text-right">Product Cost</th><th className="text-right">Expenses</th><th className="text-right">Net Profit</th><th className="text-right">Margin %</th></tr></thead>
                  <tbody>
                    {d.branch_detail.map((b: any) => (
                      <tr key={b.branch_id}>
                        <td><div className="font-medium text-sm">{b.branch_name}</div><div className="text-xs text-gray-400">{b.branch_code}</div></td>
                        <td className="text-right text-sm">{formatMoney(b.total_sales)}</td>
                        <td className="text-right text-sm text-red-600">{formatMoney(b.product_cost)}</td>
                        <td className="text-right text-sm text-red-600">{formatMoney(b.total_expenses)}</td>
                        <td className="text-right"><ProfitBadge value={b.net_profit} /></td>
                        <td className="text-right text-sm">{b.margin_pct}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )
        })() : null
      )}

      {/* Branch breakdown */}
      {tab === 'branches' && (
        branches.isLoading ? <Spinner /> : branches.data?.data ? (() => {
          const d = branches.data.data
          return (
            <div className="card p-0 table-container">
              <table>
                <thead><tr><th>Branch</th><th className="text-right">Sales</th><th className="text-right">Product Cost</th><th className="text-right">Expenses</th><th className="text-right">Net Profit</th><th className="text-right">Margin</th></tr></thead>
                <tbody>
                  {d.branches.map((b: any) => (
                    <tr key={b.branch_id}>
                      <td><div className="font-semibold">{b.branch_name}</div><div className="text-xs text-gray-400">{b.branch_code}</div></td>
                      <td className="text-right">{formatMoney(b.total_sales)}</td>
                      <td className="text-right text-red-600">{formatMoney(b.product_cost)}</td>
                      <td className="text-right text-red-600">{formatMoney(b.total_expenses)}</td>
                      <td className="text-right font-bold"><ProfitBadge value={b.net_profit} /></td>
                      <td className="text-right text-sm">{b.margin_pct}%</td>
                    </tr>
                  ))}
                  <tr className="bg-gray-50 font-bold border-t-2 border-brand">
                    <td>TOTAL</td><td></td><td></td><td></td>
                    <td className="text-right"><ProfitBadge value={d.grand_profit} /></td><td></td>
                  </tr>
                </tbody>
              </table>
            </div>
          )
        })() : null
      )}

      {/* Sales Van */}
      {tab === 'salesvan' && (
        salesvan.isLoading ? <Spinner /> : salesvan.data?.data ? (() => {
          const d = salesvan.data.data
          return (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="card">
                <h3 className="mb-4 text-green-700">Revenue</h3>
                <div className="space-y-3 text-sm">
                  <div className="flex justify-between"><span>Delivery Revenue</span><span className="font-medium">{formatMoney(d.delivery_revenue)}</span></div>
                  <div className="flex justify-between"><span>External Sales</span><span className="font-medium">{formatMoney(d.external_sales)}</span></div>
                  <div className="flex justify-between border-t pt-2 font-bold"><span>Total Revenue</span><span className="text-green-700">{formatMoney(d.total_revenue)}</span></div>
                </div>
              </div>
              <div className="card">
                <h3 className="mb-4 text-red-700">Costs</h3>
                <div className="space-y-3 text-sm">
                  <div className="flex justify-between"><span>Purchase Cost</span><span className="font-medium text-red-600">{formatMoney(d.purchase_cost)}</span></div>
                  <div className="flex justify-between"><span>Operating Expenses</span><span className="font-medium text-red-600">{formatMoney(d.operating_expenses)}</span></div>
                  <div className="flex justify-between border-t pt-2 font-bold"><span>Total Cost</span><span className="text-red-700">{formatMoney(d.purchase_cost + d.operating_expenses)}</span></div>
                </div>
              </div>
              <div className="md:col-span-2">
                <div className={`card flex justify-between items-center border-2 ${d.net_profit >= 0 ? 'border-green-300 bg-green-50' : 'border-red-300 bg-red-50'}`}>
                  <span className="text-lg font-bold">Sales Van Net Profit</span>
                  <span className={`text-2xl font-bold ${d.net_profit >= 0 ? 'text-green-700' : 'text-red-700'}`}>{formatMoney(d.net_profit)}</span>
                </div>
              </div>
            </div>
          )
        })() : null
      )}
    </div>
  )
}
