import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getDailyReports, createDailyReport } from '../../api/operations'
import { getBranches } from '../../api/branches'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { formatDate, formatMoney } from '../../utils/format'
import { useForm } from 'react-hook-form'

export default function DailyReportsPage() {
  const [open, setOpen] = useState(false)
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['daily-reports'], queryFn: () => getDailyReports() })
  const { data: branches } = useQuery({ queryKey: ['branches'], queryFn: () => getBranches() })
  const { register, handleSubmit, reset } = useForm()
  const mutation = useMutation({
    mutationFn: createDailyReport,
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['daily-reports'] }); setOpen(false); reset() }
  })
  const reports = data?.data?.results || data?.data || []
  const branchList = branches?.data?.results || branches?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Daily Reports" action={<button className="btn-primary" onClick={() => setOpen(true)}>+ New Report</button>} />
      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Date</th><th>Branch</th><th>Cash Sales</th><th>POS Sales</th><th>Expenses</th><th>Total Sales</th></tr></thead>
          <tbody>
            {reports.map((r: any) => (
              <tr key={r.id}>
                <td>{formatDate(r.report_date)}</td>
                <td>{r.branch_name}</td>
                <td>{formatMoney(r.cash_sales)}</td>
                <td>{formatMoney(r.pos_sales)}</td>
                <td className="text-red-600">{formatMoney(r.expenses)}</td>
                <td className="font-medium text-green-700">{formatMoney(r.total_sales)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Modal isOpen={open} onClose={() => setOpen(false)} title="New Daily Report">
        <form onSubmit={handleSubmit((d) => mutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Branch *</label>
              <select className="input" {...register('branch', { required: true })}>
                <option value="">Select…</option>
                {branchList.map((b: any) => <option key={b.id} value={b.id}>{b.name}</option>)}
              </select>
            </div>
            <div><label className="label">Date *</label><input className="input" type="date" {...register('report_date', { required: true })} /></div>
            <div><label className="label">Cash Sales</label><input className="input" type="number" step="0.01" defaultValue="0" {...register('cash_sales')} /></div>
            <div><label className="label">POS Sales</label><input className="input" type="number" step="0.01" defaultValue="0" {...register('pos_sales')} /></div>
            <div><label className="label">Expenses</label><input className="input" type="number" step="0.01" defaultValue="0" {...register('expenses')} /></div>
          </div>
          <div><label className="label">Notes</label><textarea className="input" rows={2} {...register('notes')} /></div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={mutation.isPending}>{mutation.isPending ? 'Saving…' : 'Save'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
