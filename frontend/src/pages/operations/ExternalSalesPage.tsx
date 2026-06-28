import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { formatDate, formatMoney } from '../../utils/format'
import { useForm, useFieldArray } from 'react-hook-form'

export default function ExternalSalesPage() {
  const [open, setOpen] = useState(false)
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['external-sales'], queryFn: () => api.get('/operations/external-sales/') })
  const { data: productsData } = useQuery({ queryKey: ['products'], queryFn: () => api.get('/products/') })

  const { register, handleSubmit, control, reset } = useForm({
    defaultValues: { sale_number: '', sale_date: '', notes: '', items: [{ product: '', quantity: 1, selling_price: 0 }] }
  })
  const { fields, append, remove } = useFieldArray({ control, name: 'items' })

  const createMutation = useMutation({
    mutationFn: (d: any) => api.post('/operations/external-sales/', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['external-sales'] }); setOpen(false); reset() }
  })

  const confirmMutation = useMutation({
    mutationFn: (id: string) => api.post(`/operations/external-sales/${id}/confirm/`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['external-sales'] })
  })

  const sales = data?.data?.results || data?.data || []
  const products = productsData?.data?.results || productsData?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="External Sales" subtitle="Sales Van direct sales to external customers"
        action={<button className="btn-primary" onClick={() => { reset(); setOpen(true) }}>+ New Sale</button>} />

      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Number</th><th>Customer</th><th>Date</th><th>Total</th><th>Status</th><th>Actions</th></tr></thead>
          <tbody>
            {sales.map((s: any) => (
              <tr key={s.id}>
                <td className="font-mono font-medium">{s.sale_number}</td>
                <td>{s.customer_name || 'Walk-in'}</td>
                <td>{formatDate(s.sale_date)}</td>
                <td className="font-medium text-green-700">{formatMoney(s.total_amount)}</td>
                <td><StatusBadge status={s.status} /></td>
                <td>{s.status === 'draft' && (
                  <button className="text-brand hover:underline text-xs" onClick={() => confirmMutation.mutate(s.id)}>Confirm →</button>
                )}</td>
              </tr>
            ))}
            {sales.length === 0 && <tr><td colSpan={6} className="text-center py-8 text-gray-400">No external sales yet</td></tr>}
          </tbody>
        </table>
      </div>

      <Modal isOpen={open} onClose={() => setOpen(false)} title="New External Sale" size="lg">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Sale Number *</label><input className="input" {...register('sale_number', { required: true })} /></div>
            <div><label className="label">Date *</label><input className="input" type="date" {...register('sale_date', { required: true })} /></div>
          </div>
          <div>
            <div className="flex justify-between items-center mb-2">
              <label className="label mb-0">Items *</label>
              <button type="button" className="text-brand text-sm" onClick={() => append({ product: '', quantity: 1, selling_price: 0 })}>+ Add Item</button>
            </div>
            <div className="space-y-2">
              {fields.map((field, idx) => (
                <div key={field.id} className="flex gap-2 items-end">
                  <div className="flex-1">
                    {idx === 0 && <label className="label text-xs">Product</label>}
                    <select className="input" {...register(`items.${idx}.product`, { required: true })}>
                      <option value="">Select…</option>
                      {products.map((p: any) => <option key={p.id} value={p.id}>{p.name}</option>)}
                    </select>
                  </div>
                  <div className="w-24">
                    {idx === 0 && <label className="label text-xs">Qty</label>}
                    <input className="input" type="number" step="0.001" min="0.001" {...register(`items.${idx}.quantity`, { required: true, valueAsNumber: true })} />
                  </div>
                  <div className="w-32">
                    {idx === 0 && <label className="label text-xs">Price (SAR)</label>}
                    <input className="input" type="number" step="0.01" min="0" {...register(`items.${idx}.selling_price`, { required: true, valueAsNumber: true })} />
                  </div>
                  {fields.length > 1 && <button type="button" onClick={() => remove(idx)} className="text-red-400 text-lg pb-1">×</button>}
                </div>
              ))}
            </div>
          </div>
          <div><label className="label">Notes</label><textarea className="input" rows={2} {...register('notes')} /></div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>{createMutation.isPending ? 'Saving…' : 'Create Sale'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
