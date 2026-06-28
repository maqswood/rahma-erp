import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { formatMoney } from '../../utils/format'
import { useForm } from 'react-hook-form'

export default function BankReconciliationPage() {
  const [selectedBank, setSelectedBank] = useState('')
  const [addOpen, setAddOpen] = useState(false)
  const qc = useQueryClient()
  const { register, handleSubmit, reset } = useForm()

  const banks = useQuery({ queryKey: ['bank-accounts'], queryFn: () => api.get('/accounting/bank-accounts/') })
  const summary = useQuery({
    queryKey: ['recon-summary', selectedBank],
    queryFn: () => api.get('/accounting/bank-reconciliation/summary/', { params: { bank_account: selectedBank } }),
    enabled: !!selectedBank,
  })
  const lines = useQuery({
    queryKey: ['recon-lines', selectedBank],
    queryFn: () => api.get('/accounting/bank-reconciliation/lines/', { params: { bank_account: selectedBank } }),
    enabled: !!selectedBank,
  })
  const internalTxns = useQuery({
    queryKey: ['bank-txns', selectedBank],
    queryFn: () => api.get('/accounting/bank-transactions/', { params: { bank_account: selectedBank } }),
    enabled: !!selectedBank,
  })

  const addLine = useMutation({
    mutationFn: (d: any) => api.post('/accounting/bank-reconciliation/lines/', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['recon-lines', selectedBank] }); qc.invalidateQueries({ queryKey: ['recon-summary', selectedBank] }); setAddOpen(false); reset() }
  })

  const matchLine = useMutation({
    mutationFn: ({ lineId, txnId }: { lineId: number; txnId: number }) =>
      api.post(`/accounting/bank-reconciliation/lines/${lineId}/match/`, { transaction_id: txnId }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['recon-lines', selectedBank] }); qc.invalidateQueries({ queryKey: ['recon-summary', selectedBank] }) }
  })

  const ignoreLine = useMutation({
    mutationFn: (id: number) => api.post(`/accounting/bank-reconciliation/lines/${id}/ignore/`),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['recon-lines', selectedBank] }); qc.invalidateQueries({ queryKey: ['recon-summary', selectedBank] }) }
  })

  const bankList = banks.data?.data?.results || banks.data?.data || []
  const sumData  = summary.data?.data
  const lineList = lines.data?.data?.results || lines.data?.data || []
  const txnList  = internalTxns.data?.data?.results || internalTxns.data?.data || []

  const statusColor = (s: string) => ({ matched: 'badge-green', unmatched: 'badge-yellow', ignored: 'badge-gray' }[s] || 'badge-gray')

  return (
    <div>
      <PageHeader title="Bank Reconciliation" subtitle="Match bank statement lines to internal transactions" />

      {/* Bank selector */}
      <div className="card mb-6 flex gap-4 items-end flex-wrap">
        <div className="flex-1 min-w-48">
          <label className="label">Select Bank Account</label>
          <select className="input" value={selectedBank} onChange={e => setSelectedBank(e.target.value)}>
            <option value="">— choose account —</option>
            {bankList.map((b: any) => <option key={b.id} value={b.id}>{b.bank_name} — {b.account_number}</option>)}
          </select>
        </div>
        {selectedBank && (
          <button className="btn-primary" onClick={() => { reset(); setAddOpen(true) }}>+ Add Statement Line</button>
        )}
      </div>

      {selectedBank && (
        <>
          {/* Summary */}
          {summary.isLoading ? <Spinner size="sm" /> : sumData && (
            <div className="grid grid-cols-3 gap-4 mb-6">
              <div className="card text-center border-l-4 border-l-green-400">
                <div className="text-xs text-gray-500">Matched</div>
                <div className="text-xl font-bold text-green-700">{sumData.matched.count} lines</div>
                <div className="text-sm text-gray-600">{formatMoney(sumData.matched.total)}</div>
              </div>
              <div className="card text-center border-l-4 border-l-yellow-400">
                <div className="text-xs text-gray-500">Unmatched</div>
                <div className="text-xl font-bold text-yellow-700">{sumData.unmatched.count} lines</div>
                <div className="text-sm text-gray-600">{formatMoney(sumData.unmatched.total)}</div>
              </div>
              <div className="card text-center border-l-4 border-l-gray-300">
                <div className="text-xs text-gray-500">Ignored</div>
                <div className="text-xl font-bold text-gray-600">{sumData.ignored.count} lines</div>
                <div className="text-sm text-gray-600">{formatMoney(sumData.ignored.total)}</div>
              </div>
            </div>
          )}

          {/* Lines table */}
          {lines.isLoading ? <Spinner /> : (
            <div className="card p-0 table-container">
              <table>
                <thead>
                  <tr>
                    <th>Date</th><th>Description</th><th className="text-right">Amount</th>
                    <th>Status</th><th>Match to Internal Txn</th><th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {lineList.map((line: any) => (
                    <tr key={line.id}>
                      <td className="text-sm">{line.statement_date}</td>
                      <td className="text-sm max-w-xs truncate">{line.description}</td>
                      <td className={`text-right font-medium text-sm ${line.amount >= 0 ? 'text-green-700' : 'text-red-600'}`}>
                        {formatMoney(line.amount)}
                      </td>
                      <td><span className={statusColor(line.status)}>{line.status}</span></td>
                      <td>
                        {line.status === 'unmatched' && (
                          <select
                            className="input text-xs py-1"
                            defaultValue=""
                            onChange={e => {
                              if (e.target.value) matchLine.mutate({ lineId: line.id, txnId: Number(e.target.value) })
                            }}
                          >
                            <option value="">Match to…</option>
                            {txnList.filter((t: any) => !t.statement_line).map((t: any) => (
                              <option key={t.id} value={t.id}>
                                {t.transaction_date} | {t.transaction_type} | {formatMoney(t.amount)}
                              </option>
                            ))}
                          </select>
                        )}
                        {line.status === 'matched' && (
                          <span className="text-xs text-gray-500">Matched ✓</span>
                        )}
                      </td>
                      <td>
                        {line.status === 'unmatched' && (
                          <button className="text-gray-400 hover:text-gray-600 text-xs"
                            onClick={() => ignoreLine.mutate(line.id)}>Ignore</button>
                        )}
                      </td>
                    </tr>
                  ))}
                  {lineList.length === 0 && (
                    <tr><td colSpan={6} className="text-center py-8 text-gray-400">No statement lines — add them above</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      {/* Add Statement Line Modal */}
      <Modal isOpen={addOpen} onClose={() => setAddOpen(false)} title="Add Bank Statement Line" size="md">
        <form onSubmit={handleSubmit((d) => addLine.mutate({ ...d, bank_account: selectedBank }))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Date *</label><input className="input" type="date" {...register('statement_date', { required: true })} /></div>
            <div>
              <label className="label">Amount (SAR) *</label>
              <input className="input" type="number" step="0.01" placeholder="+ deposit / - withdrawal" {...register('amount', { required: true, valueAsNumber: true })} />
            </div>
            <div className="col-span-2"><label className="label">Description *</label><input className="input" {...register('description', { required: true })} /></div>
            <div className="col-span-2"><label className="label">Reference</label><input className="input" {...register('reference')} /></div>
          </div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setAddOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={addLine.isPending}>{addLine.isPending ? 'Saving…' : 'Add Line'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
