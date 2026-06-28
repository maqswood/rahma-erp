import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { useForm } from 'react-hook-form'

const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']

export default function FiscalPeriodsPage() {
  const [createOpen, setCreateOpen] = useState(false)
  const [closeTarget, setCloseTarget] = useState<any>(null)
  const qc = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['fiscal-periods'],
    queryFn: () => api.get('/accounting/fiscal-periods/'),
  })

  const { register, handleSubmit, reset } = useForm()

  const createMutation = useMutation({
    mutationFn: (d: any) => api.post('/accounting/fiscal-periods/', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['fiscal-periods'] }); setCreateOpen(false); reset() }
  })

  const closeMutation = useMutation({
    mutationFn: ({ id, notes }: { id: number; notes: string }) =>
      api.post(`/accounting/fiscal-periods/${id}/close/`, { notes }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['fiscal-periods'] }); setCloseTarget(null) }
  })

  const reopenMutation = useMutation({
    mutationFn: (id: number) => api.post(`/accounting/fiscal-periods/${id}/reopen/`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['fiscal-periods'] })
  })

  const periods = data?.data?.results || data?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader
        title="Fiscal Periods"
        subtitle="Month-end close — lock accounting periods to prevent edits"
        action={<button className="btn-primary" onClick={() => { reset(); setCreateOpen(true) }}>+ Open Period</button>}
      />

      <div className="card p-0 table-container">
        <table>
          <thead>
            <tr>
              <th>Period</th>
              <th>Status</th>
              <th>Closed At</th>
              <th>Closed By</th>
              <th>Notes</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {periods.map((p: any) => (
              <tr key={p.id}>
                <td className="font-semibold">{MONTHS[p.month - 1]} {p.year}</td>
                <td>
                  {p.status === 'closed'
                    ? <span className="badge-red">🔒 Closed</span>
                    : <span className="badge-green">🔓 Open</span>}
                </td>
                <td className="text-sm text-gray-500">
                  {p.closed_at ? new Date(p.closed_at).toLocaleDateString() : '—'}
                </td>
                <td className="text-sm">{p.closed_by_name || '—'}</td>
                <td className="text-sm text-gray-500 max-w-xs truncate">{p.notes || '—'}</td>
                <td>
                  {p.status === 'open' ? (
                    <button
                      className="text-red-600 hover:underline text-xs font-medium"
                      onClick={() => setCloseTarget(p)}
                    >
                      🔒 Close Period
                    </button>
                  ) : (
                    <button
                      className="text-brand hover:underline text-xs"
                      disabled={reopenMutation.isPending}
                      onClick={() => reopenMutation.mutate(p.id)}
                    >
                      🔓 Reopen
                    </button>
                  )}
                </td>
              </tr>
            ))}
            {periods.length === 0 && (
              <tr>
                <td colSpan={6} className="text-center py-8 text-gray-400">
                  No fiscal periods created yet
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Create Period Modal */}
      <Modal isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Open New Period" size="sm">
        <form onSubmit={handleSubmit((d) => createMutation.mutate({
          year: Number(d.year), month: Number(d.month), status: 'open'
        }))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Month *</label>
              <select className="input" {...register('month', { required: true })}>
                {MONTHS.map((m, i) => <option key={i+1} value={i+1}>{m}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Year *</label>
              <input className="input" type="number" defaultValue={new Date().getFullYear()} {...register('year', { required: true })} />
            </div>
          </div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setCreateOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
              {createMutation.isPending ? 'Creating…' : 'Open Period'}
            </button>
          </div>
        </form>
      </Modal>

      {/* Close Period Confirmation Modal */}
      <Modal isOpen={!!closeTarget} onClose={() => setCloseTarget(null)} title="Close Accounting Period" size="sm">
        {closeTarget && (
          <div className="space-y-4">
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-sm text-red-800">
              <strong>Warning:</strong> Closing <strong>{MONTHS[closeTarget.month - 1]} {closeTarget.year}</strong> will
              prevent any new journal entries from being posted in this period. This action can be reversed by reopening.
            </div>
            <div>
              <label className="label">Closing Notes (optional)</label>
              <textarea className="input" rows={3} id="close-notes" placeholder="e.g. All transactions reconciled, inventory counted…" />
            </div>
            <div className="flex gap-2 justify-end">
              <button className="btn-secondary" onClick={() => setCloseTarget(null)}>Cancel</button>
              <button
                className="btn-danger"
                disabled={closeMutation.isPending}
                onClick={() => {
                  const notes = (document.getElementById('close-notes') as HTMLTextAreaElement)?.value || ''
                  closeMutation.mutate({ id: closeTarget.id, notes })
                }}
              >
                {closeMutation.isPending ? 'Closing…' : '🔒 Confirm Close'}
              </button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}
