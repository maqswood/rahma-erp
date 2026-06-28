import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { formatDate, formatNumber } from '../../utils/format'
import { useForm } from 'react-hook-form'

const REASONS = ['damage', 'loss', 'recount', 'return', 'other']

export default function InventoryAdjustmentsPage() {
  const [open, setOpen] = useState(false)
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['adjustments'], queryFn: () => api.get('/operations/inventory/adjustments/') })
  const { data: productsData } = useQuery({ queryKey: ['products'], queryFn: () => api.get('/products/') })
  const { register, handleSubmit, reset, watch } = useForm()

  const mutation = useMutation({
    mutationFn: (d: any) => api.post('/operations/inventory/adjustments/', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['adjustments'] }); setOpen(false); reset() }
  })

  const qtyBefore = watch('qty_before') || 0
  const qtyAfter  = watch('qty_after')  || 0
  const qtyChange = Number(qtyAfter) - Number(qtyBefore)

  const adjs = data?.data?.results || data?.data || []
  const products = productsData?.data?.results || productsData?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Inventory Adjustments" subtitle="Manual stock corrections and write-offs"
        action={<button className="btn-primary" onClick={() => { reset(); setOpen(true) }}>+ New Adjustment</button>} />

      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Number</th><th>Product</th><th>Date</th><th>Reason</th><th className="text-right">Before</th><th className="text-right">Change</th><th className="text-right">After</th></tr></thead>
          <tbody>
            {adjs.map((a: any) => (
              <tr key={a.id}>
                <td className="font-mono text-sm">{a.adjustment_number}</td>
                <td>{a.product_name}</td>
                <td>{formatDate(a.adjustment_date)}</td>
                <td className="capitalize">{a.reason}</td>
                <td className="text-right">{formatNumber(a.qty_before)}</td>
                <td className={`text-right font-medium ${a.qty_change >= 0 ? 'text-green-700' : 'text-red-600'}`}>{a.qty_change >= 0 ? '+' : ''}{formatNumber(a.qty_change)}</td>
                <td className="text-right font-medium">{formatNumber(a.qty_after)}</td>
              </tr>
            ))}
            {adjs.length === 0 && <tr><td colSpan={7} className="text-center py-8 text-gray-400">No adjustments yet</td></tr>}
          </tbody>
        </table>
      </div>

      <Modal isOpen={open} onClose={() => setOpen(false)} title="New Inventory Adjustment" size="md">
        <form onSubmit={handleSubmit((d) => mutation.mutate({ ...d, qty_change: qtyChange }))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Adj. Number *</label><input className="input" {...register('adjustment_number', { required: true })} /></div>
            <div><label className="label">Date *</label><input className="input" type="date" {...register('adjustment_date', { required: true })} /></div>
            <div className="col-span-2"><label className="label">Product *</label>
              <select className="input" {...register('product', { required: true })}>
                <option value="">Select product…</option>
                {products.map((p: any) => <option key={p.id} value={p.id}>{p.name} ({p.product_code})</option>)}
              </select>
            </div>
            <div><label className="label">Qty Before *</label><input className="input" type="number" step="0.001" {...register('qty_before', { required: true, valueAsNumber: true })} /></div>
            <div><label className="label">Qty After *</label><input className="input" type="number" step="0.001" {...register('qty_after', { required: true, valueAsNumber: true })} /></div>
            <div className="col-span-2">
              <div className={`text-sm p-3 rounded-lg ${qtyChange >= 0 ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                Net change: <strong>{qtyChange >= 0 ? '+' : ''}{qtyChange.toFixed(3)}</strong>
              </div>
            </div>
            <div className="col-span-2"><label className="label">Reason *</label>
              <select className="input" {...register('reason', { required: true })}>
                <option value="">Select…</option>
                {REASONS.map(r => <option key={r} value={r}>{r.charAt(0).toUpperCase() + r.slice(1)}</option>)}
              </select>
            </div>
          </div>
          <div><label className="label">Notes</label><textarea className="input" rows={2} {...register('notes')} /></div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={mutation.isPending}>{mutation.isPending ? 'Saving…' : 'Save Adjustment'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
