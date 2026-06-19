import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getProducts, createProduct, getCategories, getUnits } from '../../api/products'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { useForm } from 'react-hook-form'

export default function ProductsPage() {
  const [open, setOpen] = useState(false)
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['products'], queryFn: () => getProducts() })
  const { data: cats } = useQuery({ queryKey: ['categories'], queryFn: getCategories })
  const { data: units } = useQuery({ queryKey: ['units'], queryFn: getUnits })
  const { register, handleSubmit, reset } = useForm()

  const mutation = useMutation({
    mutationFn: createProduct,
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['products'] }); setOpen(false); reset() }
  })

  const products = data?.data?.results || data?.data || []
  const categories = cats?.data?.results || cats?.data || []
  const unitList = units?.data?.results || units?.data || []

  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Products" subtitle={`${products.length} products`}
        action={<button className="btn-primary" onClick={() => setOpen(true)}>+ New Product</button>} />
      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Code</th><th>Name</th><th>Category</th><th>Unit</th><th>Min Stock</th><th>Status</th></tr></thead>
          <tbody>
            {products.map((p: any) => (
              <tr key={p.id}>
                <td className="font-mono font-medium">{p.product_code}</td>
                <td className="font-medium">{p.name}</td>
                <td>{p.category_name}</td>
                <td>{p.unit_symbol}</td>
                <td>{p.minimum_stock}</td>
                <td><StatusBadge status={p.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Modal isOpen={open} onClose={() => setOpen(false)} title="New Product">
        <form onSubmit={handleSubmit((d) => mutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Code *</label><input className="input" {...register('product_code', { required: true })} /></div>
            <div><label className="label">Name *</label><input className="input" {...register('name', { required: true })} /></div>
            <div><label className="label">Category *</label>
              <select className="input" {...register('category', { required: true })}>
                <option value="">Select…</option>
                {categories.map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <div><label className="label">Unit *</label>
              <select className="input" {...register('unit', { required: true })}>
                <option value="">Select…</option>
                {unitList.map((u: any) => <option key={u.id} value={u.id}>{u.name} ({u.symbol})</option>)}
              </select>
            </div>
            <div><label className="label">Min Stock</label><input className="input" type="number" step="0.001" defaultValue="0" {...register('minimum_stock')} /></div>
          </div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={mutation.isPending}>{mutation.isPending ? 'Saving…' : 'Save'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
