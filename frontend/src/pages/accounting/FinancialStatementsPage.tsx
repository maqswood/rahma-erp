import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { formatMoney } from '../../utils/format'

type FinTab = 'trial-balance' | 'pnl' | 'balance-sheet' | 'ledger'

export default function FinancialStatementsPage() {
  const [tab, setTab] = useState<FinTab>('trial-balance')
  const today = new Date().toISOString().slice(0, 10)
  const monthStart = today.slice(0, 8) + '01'
  const [from, setFrom] = useState(monthStart)
  const [to, setTo]     = useState(today)

  const bs  = useQuery({ queryKey: ['balance-sheet'], queryFn: () => api.get('/accounting/balance-sheet/'), enabled: tab === 'balance-sheet' })
  const tb  = useQuery({ queryKey: ['trial-balance'], queryFn: () => api.get('/accounting/trial-balance/'), enabled: tab === 'trial-balance' })
  const pnl = useQuery({ queryKey: ['pnl', from, to], queryFn: () => api.get('/accounting/profit-and-loss/', { params: { date_from: from, date_to: to } }), enabled: tab === 'pnl' })
  const ledger = useQuery({ queryKey: ['ledger'], queryFn: () => api.get('/accounting/ledger/'), enabled: tab === 'ledger' })

  const TABS: { key: FinTab; label: string }[] = [
    { key: 'trial-balance', label: '⚖ Trial Balance' },
    { key: 'pnl',           label: '📊 Profit & Loss' },
    { key: 'balance-sheet', label: '🏛 Balance Sheet' },
    { key: 'ledger',        label: '📒 General Ledger' },
  ]

  const bsData  = bs.data?.data
  const tbData  = tb.data?.data
  const pnlData = pnl.data?.data
  const ledgerData = ledger.data?.data?.results || ledger.data?.data || []

  return (
    <div>
      <PageHeader title="Financial Statements" />

      <div className="flex gap-2 mb-6 border-b border-gray-200">
        {TABS.map(t => (
          <button key={t.key} onClick={() => setTab(t.key)}
            className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors ${tab === t.key ? 'border-brand text-brand' : 'border-transparent text-gray-500 hover:text-gray-700'}`}>
            {t.label}
          </button>
        ))}
      </div>

      {/* Date filter for P&L */}
      {tab === 'pnl' && (
        <div className="card mb-6 flex gap-4 items-end flex-wrap">
          <div><label className="label">From</label><input className="input" type="date" value={from} onChange={e => setFrom(e.target.value)} /></div>
          <div><label className="label">To</label><input className="input" type="date" value={to} onChange={e => setTo(e.target.value)} /></div>
        </div>
      )}

      {/* Trial Balance */}
      {tab === 'trial-balance' && (
        tb.isLoading ? <Spinner /> : tbData ? (
          <div>
            <div className={`card mb-4 flex justify-between items-center ${tbData.is_balanced ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'} border`}>
              <span className="font-medium">{tbData.is_balanced ? '✅ Balanced' : '❌ Out of Balance'}</span>
              <div className="flex gap-8 text-sm">
                <span>Total Debit: <strong>{formatMoney(tbData.total_debit)}</strong></span>
                <span>Total Credit: <strong>{formatMoney(tbData.total_credit)}</strong></span>
              </div>
            </div>
            <div className="card p-0 table-container">
              <table>
                <thead><tr><th>Code</th><th>Account</th><th>Type</th><th className="text-right">Debit</th><th className="text-right">Credit</th><th className="text-right">Balance</th></tr></thead>
                <tbody>
                  {tbData.accounts.map((a: any) => (
                    <tr key={a.account_code}>
                      <td className="font-mono">{a.account_code}</td>
                      <td>{a.account_name}</td>
                      <td className="capitalize text-gray-500 text-xs">{a.account_type}</td>
                      <td className="text-right">{a.total_debit > 0 ? formatMoney(a.total_debit) : '—'}</td>
                      <td className="text-right">{a.total_credit > 0 ? formatMoney(a.total_credit) : '—'}</td>
                      <td className={`text-right font-medium ${a.balance >= 0 ? 'text-green-700' : 'text-red-700'}`}>{formatMoney(a.balance)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ) : null
      )}

      {/* P&L */}
      {tab === 'pnl' && (
        pnl.isLoading ? <Spinner /> : pnlData ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="card">
              <h3 className="mb-4 text-green-700">Income</h3>
              <table className="w-full text-sm">
                <tbody>
                  {pnlData.income.map((i: any) => (
                    <tr key={i.account_code} className="border-b border-gray-50">
                      <td className="py-2 text-gray-600">{i.account_name}</td>
                      <td className="py-2 text-right font-medium text-green-700">{formatMoney(i.amount)}</td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr className="border-t-2 border-green-200">
                    <td className="pt-3 font-bold">Total Income</td>
                    <td className="pt-3 text-right font-bold text-green-700">{formatMoney(pnlData.total_income)}</td>
                  </tr>
                </tfoot>
              </table>
            </div>
            <div className="card">
              <h3 className="mb-4 text-red-700">Expenses</h3>
              <table className="w-full text-sm">
                <tbody>
                  {pnlData.expenses.map((e: any) => (
                    <tr key={e.account_code} className="border-b border-gray-50">
                      <td className="py-2 text-gray-600">{e.account_name}</td>
                      <td className="py-2 text-right font-medium text-red-600">{formatMoney(e.amount)}</td>
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr className="border-t-2 border-red-200">
                    <td className="pt-3 font-bold">Total Expenses</td>
                    <td className="pt-3 text-right font-bold text-red-700">{formatMoney(pnlData.total_expense)}</td>
                  </tr>
                </tfoot>
              </table>
            </div>
            <div className="md:col-span-2">
              <div className={`card flex items-center justify-between ${pnlData.net_profit >= 0 ? 'bg-green-50 border-green-300' : 'bg-red-50 border-red-300'} border-2`}>
                <span className="text-lg font-bold">{pnlData.net_profit >= 0 ? 'Net Profit' : 'Net Loss'}</span>
                <span className={`text-2xl font-bold ${pnlData.net_profit >= 0 ? 'text-green-700' : 'text-red-700'}`}>{formatMoney(Math.abs(pnlData.net_profit))}</span>
              </div>
            </div>
          </div>
        ) : null
      )}


      {/* Balance Sheet */}
      {tab === 'balance-sheet' && (
        bs.isLoading ? <Spinner /> : bsData ? (
          <div className="space-y-4">
            <div className={`card flex justify-between items-center ${bsData.is_balanced ? 'bg-green-50 border-green-200' : 'bg-red-50 border-red-200'} border`}>
              <span className="font-medium">{bsData.is_balanced ? '✅ Balanced — Assets = Liabilities + Equity' : '❌ Out of Balance'}</span>
              <span className="text-sm text-gray-500">Total Assets: <strong>{formatMoney(bsData.total_assets)}</strong></span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Assets */}
              <div className="card">
                <h3 className="mb-4 text-brand">Assets</h3>
                <table className="w-full text-sm">
                  <tbody>
                    {bsData.assets.map((a: any) => (
                      <tr key={a.account_code} className="border-b border-gray-50">
                        <td className="py-2 font-mono text-xs text-gray-400">{a.account_code}</td>
                        <td className="py-2 text-gray-700">{a.account_name}</td>
                        <td className="py-2 text-right font-medium">{formatMoney(a.balance)}</td>
                      </tr>
                    ))}
                  </tbody>
                  <tfoot>
                    <tr className="border-t-2 border-brand">
                      <td colSpan={2} className="pt-3 font-bold">Total Assets</td>
                      <td className="pt-3 text-right font-bold text-brand">{formatMoney(bsData.total_assets)}</td>
                    </tr>
                  </tfoot>
                </table>
              </div>
              {/* Liabilities + Equity */}
              <div className="space-y-4">
                <div className="card">
                  <h3 className="mb-4 text-red-700">Liabilities</h3>
                  <table className="w-full text-sm">
                    <tbody>
                      {bsData.liabilities.map((a: any) => (
                        <tr key={a.account_code} className="border-b border-gray-50">
                          <td className="py-2 font-mono text-xs text-gray-400">{a.account_code}</td>
                          <td className="py-2 text-gray-700">{a.account_name}</td>
                          <td className="py-2 text-right font-medium text-red-600">{formatMoney(a.balance)}</td>
                        </tr>
                      ))}
                    </tbody>
                    <tfoot>
                      <tr className="border-t border-red-200">
                        <td colSpan={2} className="pt-2 font-bold text-sm">Total Liabilities</td>
                        <td className="pt-2 text-right font-bold text-red-700">{formatMoney(bsData.total_liabilities)}</td>
                      </tr>
                    </tfoot>
                  </table>
                </div>
                <div className="card">
                  <h3 className="mb-4 text-green-700">Equity</h3>
                  <table className="w-full text-sm">
                    <tbody>
                      {bsData.equity.map((a: any) => (
                        <tr key={a.account_code} className="border-b border-gray-50">
                          <td className="py-2 font-mono text-xs text-gray-400">{a.account_code}</td>
                          <td className="py-2 text-gray-700">{a.account_name}</td>
                          <td className="py-2 text-right font-medium">{formatMoney(a.balance)}</td>
                        </tr>
                      ))}
                      <tr className="border-b border-gray-50">
                        <td className="py-2 font-mono text-xs text-gray-400">RE</td>
                        <td className="py-2 text-gray-700">Retained Earnings (Current Period)</td>
                        <td className={`py-2 text-right font-medium ${bsData.retained_earnings >= 0 ? 'text-green-700' : 'text-red-600'}`}>{formatMoney(bsData.retained_earnings)}</td>
                      </tr>
                    </tbody>
                    <tfoot>
                      <tr className="border-t border-green-200">
                        <td colSpan={2} className="pt-2 font-bold text-sm">Total Equity</td>
                        <td className="pt-2 text-right font-bold text-green-700">{formatMoney(bsData.total_equity)}</td>
                      </tr>
                    </tfoot>
                  </table>
                </div>
              </div>
            </div>
          </div>
        ) : null
      )}

      {/* General Ledger */}
      {tab === 'ledger' && (
        ledger.isLoading ? <Spinner /> : (
          <div className="card p-0 table-container">
            <table>
              <thead><tr><th>Voucher</th><th>Date</th><th>Account</th><th>Branch</th><th>Description</th><th className="text-right">Debit</th><th className="text-right">Credit</th></tr></thead>
              <tbody>
                {ledgerData.map((l: any) => (
                  <tr key={l.id}>
                    <td className="font-mono text-xs">{l.voucher}</td>
                    <td className="text-xs">{l.entry_date}</td>
                    <td><span className="font-mono text-xs text-gray-500">{l.account_code}</span> {l.account_name}</td>
                    <td className="text-xs text-gray-500">{l.branch_name || '—'}</td>
                    <td className="text-xs text-gray-500">{l.je_description}</td>
                    <td className="text-right text-green-700">{l.debit > 0 ? formatMoney(l.debit) : '—'}</td>
                    <td className="text-right text-red-600">{l.credit > 0 ? formatMoney(l.credit) : '—'}</td>
                  </tr>
                ))}
                {ledgerData.length === 0 && (
                  <tr><td colSpan={7} className="text-center text-gray-400 py-8">No posted journal entries yet</td></tr>
                )}
              </tbody>
            </table>
          </div>
        )
      )}
    </div>
  )
}
