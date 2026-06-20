import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { formatMoney } from '../../utils/format'
import { useForm } from 'react-hook-form'

const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

export default function PayrollPage() {
  const [open, setOpen] = useState(false)
  const [selected, setSelected] = useState<any>(null)
  const qc = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['payroll-runs'],
    queryFn: () => api.get('/payroll/')
  })

  const { data: slipsData } = useQuery({
    queryKey: ['payroll-slips', selected?.id],
    queryFn: () => api.get(`/payroll/${selected?.id}/`),
    enabled: !!selected
  })

  const { register, handleSubmit, reset } = useForm()

  const createRun = useMutation({
    mutationFn: (d: any) => api.post('/payroll/', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['payroll-runs'] }); setOpen(false); reset() }
  })

  const generateSlips = useMutation({
    mutationFn: (id: string) => api.post(`/payroll/${id}/generate-slips/`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['payroll-slips', selected?.id] })
  })

  const advanceRun = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) =>
      api.patch(`/payroll/${id}/`, { status }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['payroll-runs'] })
      qc.invalidateQueries({ queryKey: ['payroll-slips', selected?.id] })
    }
  })

  const runs = data?.data?.results || data?.data || []
  const runDetail = slipsData?.data
  const slips = runDetail?.slips || []

  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Payroll" subtitle="Payroll runs & payslips"
        action={<button className="btn-primary" onClick={() => { reset(); setOpen(true) }}>+ New Run</button>} />

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Runs list */}
        <div className="lg:col-span-1 space-y-2">
          <h3 className="text-gray-500 text-xs uppercase font-semibold mb-3">Payroll Runs</h3>
          {runs.length === 0 && <p className="text-sm text-gray-400">No runs yet.</p>}
          {runs.map((run: any) => (
            <div key={run.id}
              onClick={() => setSelected(run)}
              className={`card cursor-pointer transition-all hover:border-brand ${selected?.id === run.id ? 'border-brand ring-1 ring-brand' : ''}`}>
              <div className="flex justify-between items-start">
                <div>
                  <div className="font-semibold text-sm">{run.run_number}</div>
                  <div className="text-xs text-gray-500">{MONTHS[run.period_month - 1]} {run.period_year}</div>
                </div>
                <StatusBadge status={run.status} />
              </div>
              <div className="text-sm font-medium mt-2">{formatMoney(run.total_amount)}</div>
            </div>
          ))}
        </div>

        {/* Run detail */}
        <div className="lg:col-span-2">
          {!selected ? (
            <div className="card flex items-center justify-center h-48 text-gray-400">Select a payroll run</div>
          ) : (
            <div className="card">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h2>{runDetail?.run_number || selected.run_number}</h2>
                  <div className="text-sm text-gray-500">
                    {MONTHS[(runDetail?.period_month || selected.period_month) - 1]} {runDetail?.period_year || selected.period_year}
                  </div>
                </div>
                <div className="flex gap-2">
                  {(runDetail?.status || selected.status) === 'draft' && (
                    <>
                      <button className="btn-secondary text-sm"
                        disabled={generateSlips.isPending}
                        onClick={() => generateSlips.mutate(selected.id)}>
                        {generateSlips.isPending ? 'Generating…' : '⚙ Generate Slips'}
                      </button>
                      <button className="btn-primary text-sm"
                        onClick={() => advanceRun.mutate({ id: selected.id, status: 'approved' })}>
                        Approve
                      </button>
                    </>
                  )}
                  {(runDetail?.status || selected.status) === 'approved' && (
                    <button className="btn-primary text-sm"
                      onClick={() => advanceRun.mutate({ id: selected.id, status: 'paid' })}>
                      Mark Paid
                    </button>
                  )}
                  <a href={`/api/v1/payroll/${selected.id}/pdf/`} target="_blank" rel="noreferrer"
                    className="btn-secondary text-sm">⬇ All PDFs</a>
                </div>
              </div>

              {/* Summary */}
              <div className="grid grid-cols-3 gap-3 mb-4">
                <div className="bg-gray-50 rounded-lg p-3 text-center">
                  <div className="text-xs text-gray-500">Total Payroll</div>
                  <div className="font-bold text-brand">{formatMoney(runDetail?.total_amount || 0)}</div>
                </div>
                <div className="bg-gray-50 rounded-lg p-3 text-center">
                  <div className="text-xs text-gray-500">Employees</div>
                  <div className="font-bold">{slips.length}</div>
                </div>
                <div className="bg-gray-50 rounded-lg p-3 text-center">
                  <div className="text-xs text-gray-500">Status</div>
                  <div className="mt-0.5"><StatusBadge status={runDetail?.status || selected.status} /></div>
                </div>
              </div>

              {/* Slips table */}
              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      <th>Employee</th>
                      <th>Basic</th>
                      <th>Allowances</th>
                      <th>Deductions</th>
                      <th>Net</th>
                      <th>Paid</th>
                      <th></th>
                    </tr>
                  </thead>
                  <tbody>
                    {slips.map((slip: any) => (
                      <tr key={slip.id}>
                        <td>
                          <div className="font-medium text-sm">{slip.employee_name}</div>
                          <div className="text-xs text-gray-400">{slip.employee_code}</div>
                        </td>
                        <td>{formatMoney(slip.basic_salary)}</td>
                        <td>{formatMoney(Number(slip.housing_allowance) + Number(slip.transport_allowance) + Number(slip.other_allowances))}</td>
                        <td className="text-red-600">{formatMoney(slip.deductions)}</td>
                        <td className="font-semibold text-green-700">{formatMoney(slip.net_salary)}</td>
                        <td>{slip.is_paid ? <span className="badge-green">Paid</span> : <span className="badge-gray">Pending</span>}</td>
                        <td>
                          <a href={`/api/v1/payroll/slips/${slip.id}/pdf/`} target="_blank" rel="noreferrer"
                            className="text-gray-400 hover:text-brand text-xs">📄 PDF</a>
                        </td>
                      </tr>
                    ))}
                    {slips.length === 0 && (
                      <tr><td colSpan={6} className="text-center text-gray-400 py-8">No slips yet — click Generate Slips</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* New Run Modal */}
      <Modal isOpen={open} onClose={() => setOpen(false)} title="New Payroll Run" size="sm">
        <form onSubmit={handleSubmit((d) => createRun.mutate({ ...d, period_month: Number(d.period_month), period_year: Number(d.period_year) }))} className="space-y-4">
          <div>
            <label className="label">Run Number *</label>
            <input className="input" placeholder="PAY-2024-06" {...register('run_number', { required: true })} />
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Month *</label>
              <select className="input" {...register('period_month', { required: true })}>
                {MONTHS.map((m, i) => <option key={i+1} value={i+1}>{m}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Year *</label>
              <input className="input" type="number" defaultValue={new Date().getFullYear()} {...register('period_year', { required: true })} />
            </div>
          </div>
          <div>
            <label className="label">Notes</label>
            <textarea className="input" rows={2} {...register('notes')} />
          </div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createRun.isPending}>
              {createRun.isPending ? 'Creating…' : 'Create Run'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
