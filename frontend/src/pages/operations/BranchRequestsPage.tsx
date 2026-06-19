import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getBranchRequests, createBranchRequest, advanceBranchRequest } from '../../api/operations'
import { getBranches } from '../../api/branches'
import { getProducts } from '../../api/products'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { formatDate } from '../../utils/format'
import { useForm, useFieldArray } from 'react-hook-form'

export default function BranchRequestsPage() {
  const [open, setOpen] = useState(false)
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['branch-requests'], queryFn: () => getBranchRequests() })
  const { data: branches } = useQuery({ queryKey: ['branches'], queryFn: () => getBranches() })
  const { data: productsData } = useQuery({ queryKey: ['products'], queryFn: () => getProducts() })

  const { register, handleSubmit, control, reset } = useForm({
    defaultValues: { request_number: '', branch: '', request_date: '', notes: '', items: [{ product: '', requested_qty: 1 }] }
  })
  const { fields, append, remove } = useFieldArray({ control, name: 'items' })

  const createMutation = useMutation({
    mutationFn: createBranchRequest,
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['branch-requests'] }); setOpen(false); reset() }
  })

  const advanceMutation = useMutation({
    mutationFn: (id: string) => advanceBranchRequest(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['branch-requests'] })
  })

  const requests = data?.data?.results || data?.data || []
  const branchList = branches?.data?.results || branches?.data || []
  const products = productsData?.data?.results || productsData?.data || []

  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Branch Requests" subtitle={`${requests.length} requests`}
        action={<button className="btn-primary" onClick={() => { reset(); setOpen(true) }}>+ New Request</button>} />

      <div className="card p-0 table-container">
        <table>
          <thead>
            <tr><th>Number</th><th>Branch</th><th>Date</th><th>Items</th><th>Status</th><th>Actions</th></tr>
          </thead>
          <tbody>
            {requests.map((r: any) => (
              <tr key={r.id}>
                <td className="font-mono font-medium">{r.request_number}</td>
                <td>{r.branch_name}</td>
                <td>{formatDate(r.request_date)}</td>
                <td>{r.items?.length ?? 0} items</td>
                <td><StatusBadge status={r.status} /></td>
                <td>
                  {r.status !== 'completed' && (
                    <button className="text-brand hover:underline text-xs" disabled={advanceMutation.isPending}
                      onClick={() => advanceMutation.mutate(r.id)}>
                      Advance →
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <Modal isOpen={open} onClose={() => setOpen(false)} title="New Branch Request" size="lg">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Request Number *</label>
              <input className="input" placeholder="REQ-2024-001" {...register('request_number', { required: true })} />
            </div>
            <div>
              <label className="label">Branch *</label>
              <select className="input" {...register('branch', { required: true })}>
                <option value="">Select branch…</option>
                {branchList.map((b: any) => <option key={b.id} value={b.id}>{b.name}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Request Date *</label>
              <input className="input" type="date" {...register('request_date', { required: true })} />
            </div>
          </div>

          <div>
            <label className="label">Notes</label>
            <textarea className="input" rows={2} {...register('notes')} />
          </div>

          {/* Line Items */}
          <div>
            <div className="flex items-center justify-between mb-2">
              <label className="label mb-0">Items *</label>
              <button type="button" className="text-brand text-sm hover:underline"
                onClick={() => append({ product: '', requested_qty: 1 })}>+ Add Item</button>
            </div>
            <div className="space-y-2">
              {fields.map((field, idx) => (
                <div key={field.id} className="flex gap-2 items-end">
                  <div className="flex-1">
                    {idx === 0 && <label className="label text-xs">Product</label>}
                    <select className="input" {...register(`items.${idx}.product`, { required: true })}>
                      <option value="">Select product…</option>
                      {products.map((p: any) => (
                        <option key={p.id} value={p.id}>{p.name} ({p.product_code})</option>
                      ))}
                    </select>
                  </div>
                  <div className="w-28">
                    {idx === 0 && <label className="label text-xs">Qty</label>}
                    <input className="input" type="number" step="0.001" min="0.001"
                      {...register(`items.${idx}.requested_qty`, { required: true, valueAsNumber: true })} />
                  </div>
                  {fields.length > 1 && (
                    <button type="button" onClick={() => remove(idx)}
                      className="text-red-400 hover:text-red-600 text-lg pb-1">×</button>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="flex gap-2 justify-end pt-2 border-t border-gray-100">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
              {createMutation.isPending ? 'Saving…' : 'Create Request'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
