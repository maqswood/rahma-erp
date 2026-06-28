import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { formatDate, formatMoney } from '../../utils/format'
import { useForm, useFieldArray } from 'react-hook-form'

export default function PurchaseReturnsPage() {
  const [open, setOpen] = useState(false)
  const qc = useQueryClient()

  const { data, isLoading } = useQuery({ queryKey: ['purchase-returns'], queryFn: () => api.get('/operations/purchase-returns/') })
  const { data: purchasesData } = useQuery({ queryKey: ['purchases'], queryFn: () => api.get('/operations/purchases/') })
  const { data: productsData }  = useQuery({ queryKey: ['products'],  queryFn: () => api.get('/products/') })

  const { register, handleSubmit, control, reset } = useForm({
    defaultValues: { return_number: '', purchase: '', return_date: '', reason: '', items: [{ product: '', quantity: 1, unit_cost: 0 }] }
  })
  const { fields, append, remove } = useFieldArray({ control, name: 'items' })

  const createMutation = useMutation({
    mutationFn: (d: any) => api.post('/operations/purchase-returns/', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['purchase-returns'] }); setOpen(false); reset() }
  })

  const postMutation = useMutation({
    mutationFn: (id: string) => api.post(`/operations/purchase-returns/${id}/post/`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['purchase-returns'] })
  })

  const returns  = data?.data?.results || data?.data || []
  const purchases = purchasesData?.data?.results || purchasesData?.data || []
  const products  = productsData?.data?.results  || productsData?.data  || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Purchase Returns" subtitle="Return goods to supplier and reverse inventory"
        action={<button className="btn-primary" onClick={() => { reset(); setOpen(true) }}>+ New Return</button>} />

      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Number</th><th>Purchase</th><th>Date</th><th>Amount</th><th>Status</th><th>Actions</th></tr></thead>
          <tbody>
            {returns.map((r: any) => (
              <tr key={r.id}>
                <td className="font-mono font-medium">{r.return_number}</td>
                <td>{r.purchase_number}</td>
                <td>{formatDate(r.return_date)}</td>
                <td className="text-red-600 font-medium">{formatMoney(r.total_amount)}</td>
                <td><StatusBadge status={r.status} /></td>
                <td>
                  {r.status !== 'posted' && (
                    <button className="text-brand hover:underline text-xs"
                      disabled={postMutation.isPending}
                      onClick={() => postMutation.mutate(r.id)}>
                      Post →
                    </button>
                  )}
                </td>
              </tr>
            ))}
            {returns.length === 0 && <tr><td colSpan={6} className="text-center py-8 text-gray-400">No purchase returns yet</td></tr>}
          </tbody>
        </table>
      </div>

      <Modal isOpen={open} onClose={() => setOpen(false)} title="New Purchase Return" size="lg">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Return Number *</label><input className="input" placeholder="PRN-00001" {...register('return_number', { required: true })} /></div>
            <div><label className="label">Return Date *</label><input className="input" type="date" {...register('return_date', { required: true })} /></div>
            <div className="col-span-2">
              <label className="label">Original Purchase *</label>
              <select className="input" {...register('purchase', { required: true })}>
                <option value="">Select purchase…</option>
                {purchases.map((p: any) => <option key={p.id} value={p.id}>{p.purchase_number} — {p.supplier_name}</option>)}
              </select>
            </div>
          </div>
          <div><label className="label">Reason *</label><textarea className="input" rows={2} {...register('reason', { required: true })} /></div>

          <div>
            <div className="flex justify-between items-center mb-2">
              <label className="label mb-0">Items *</label>
              <button type="button" className="text-brand text-sm hover:underline"
                onClick={() => append({ product: '', quantity: 1, unit_cost: 0 })}>+ Add Item</button>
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
                    {idx === 0 && <label className="label text-xs">Unit Cost</label>}
                    <input className="input" type="number" step="0.01" min="0" {...register(`items.${idx}.unit_cost`, { required: true, valueAsNumber: true })} />
                  </div>
                  {fields.length > 1 && <button type="button" onClick={() => remove(idx)} className="text-red-400 text-lg pb-1">×</button>}
                </div>
              ))}
            </div>
          </div>

          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>{createMutation.isPending ? 'Saving…' : 'Create Return'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
