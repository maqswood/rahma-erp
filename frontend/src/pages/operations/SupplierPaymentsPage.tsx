import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { formatDate, formatMoney } from '../../utils/format'
import { useForm } from 'react-hook-form'

export default function SupplierPaymentsPage() {
  const [open, setOpen] = useState(false)
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['supplier-payments'], queryFn: () => api.get('/operations/supplier-payments/') })
  const { data: suppData } = useQuery({ queryKey: ['suppliers'], queryFn: () => api.get('/suppliers/') })
  const { register, handleSubmit, reset } = useForm()

  const mutation = useMutation({
    mutationFn: (d: any) => api.post('/operations/supplier-payments/', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['supplier-payments'] }); setOpen(false); reset() }
  })

  const payments = data?.data?.results || data?.data || []
  const suppliers = suppData?.data?.results || suppData?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Supplier Payments" subtitle="Payments against purchase invoices"
        action={<button className="btn-primary" onClick={() => { reset(); setOpen(true) }}>+ Record Payment</button>} />

      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Number</th><th>Supplier</th><th>Date</th><th>Amount</th><th>Method</th><th>Reference</th></tr></thead>
          <tbody>
            {payments.map((p: any) => (
              <tr key={p.id}>
                <td className="font-mono text-sm">{p.payment_number}</td>
                <td>{p.supplier_name}</td>
                <td>{formatDate(p.payment_date)}</td>
                <td className="font-medium text-red-600">{formatMoney(p.amount)}</td>
                <td className="capitalize">{p.payment_method.replace('_', ' ')}</td>
                <td className="text-gray-500 text-sm">{p.reference || '—'}</td>
              </tr>
            ))}
            {payments.length === 0 && <tr><td colSpan={6} className="text-center py-8 text-gray-400">No payments recorded</td></tr>}
          </tbody>
        </table>
      </div>

      <Modal isOpen={open} onClose={() => setOpen(false)} title="Record Supplier Payment" size="md">
        <form onSubmit={handleSubmit((d) => mutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Payment Number *</label><input className="input" {...register('payment_number', { required: true })} /></div>
            <div><label className="label">Date *</label><input className="input" type="date" {...register('payment_date', { required: true })} /></div>
            <div className="col-span-2"><label className="label">Supplier *</label>
              <select className="input" {...register('supplier', { required: true })}>
                <option value="">Select…</option>
                {suppliers.map((s: any) => <option key={s.id} value={s.id}>{s.name}</option>)}
              </select>
            </div>
            <div><label className="label">Amount (SAR) *</label><input className="input" type="number" step="0.01" {...register('amount', { required: true })} /></div>
            <div><label className="label">Method *</label>
              <select className="input" {...register('payment_method', { required: true })}>
                <option value="bank_transfer">Bank Transfer</option>
                <option value="cash">Cash</option>
                <option value="cheque">Cheque</option>
              </select>
            </div>
            <div className="col-span-2"><label className="label">Reference / Cheque No.</label><input className="input" {...register('reference')} /></div>
          </div>
          <div><label className="label">Notes</label><textarea className="input" rows={2} {...register('notes')} /></div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={mutation.isPending}>{mutation.isPending ? 'Saving…' : 'Save Payment'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
