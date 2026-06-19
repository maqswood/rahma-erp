import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getSuppliers, createSupplier, updateSupplier } from '../../api/suppliers'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { useForm } from 'react-hook-form'

export default function SuppliersPage() {
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<any>(null)
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['suppliers'], queryFn: () => getSuppliers() })
  const { register, handleSubmit, reset } = useForm()

  const mutation = useMutation({
    mutationFn: (d: any) => editing ? updateSupplier(editing.id, d) : createSupplier(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['suppliers'] }); setOpen(false); reset(); setEditing(null) }
  })

  const openEdit = (s: any) => { setEditing(s); reset(s); setOpen(true) }
  const openCreate = () => { setEditing(null); reset({}); setOpen(true) }
  const suppliers = data?.data?.results || data?.data || []

  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Suppliers" subtitle={`${suppliers.length} suppliers`}
        action={<button className="btn-primary" onClick={openCreate}>+ New Supplier</button>} />
      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Code</th><th>Name</th><th>Contact</th><th>Phone</th><th>VAT #</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {suppliers.map((s: any) => (
              <tr key={s.id}>
                <td className="font-mono font-medium">{s.supplier_code}</td>
                <td className="font-medium">{s.name}</td>
                <td>{s.contact_person || '—'}</td>
                <td>{s.phone || '—'}</td>
                <td>{s.vat_number || '—'}</td>
                <td><StatusBadge status={s.status} /></td>
                <td><button className="text-brand hover:underline text-xs" onClick={() => openEdit(s)}>Edit</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Modal isOpen={open} onClose={() => setOpen(false)} title={editing ? 'Edit Supplier' : 'New Supplier'}>
        <form onSubmit={handleSubmit((d) => mutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Code *</label><input className="input" {...register('supplier_code', { required: true })} /></div>
            <div><label className="label">Name *</label><input className="input" {...register('name', { required: true })} /></div>
            <div><label className="label">Contact Person</label><input className="input" {...register('contact_person')} /></div>
            <div><label className="label">Phone</label><input className="input" {...register('phone')} /></div>
            <div><label className="label">Email</label><input className="input" type="email" {...register('email')} /></div>
            <div><label className="label">VAT Number</label><input className="input" {...register('vat_number')} /></div>
          </div>
          <div><label className="label">Address</label><textarea className="input" rows={2} {...register('address')} /></div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={mutation.isPending}>{mutation.isPending ? 'Saving…' : 'Save'}</button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
