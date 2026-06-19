import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getBranches, createBranch, updateBranch, deleteBranch } from '../../api/branches'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { formatDate } from '../../utils/format'
import { useForm } from 'react-hook-form'

export default function BranchesPage() {
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<any>(null)
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['branches'], queryFn: () => getBranches() })
  const { register, handleSubmit, reset, formState: { errors } } = useForm()

  const mutation = useMutation({
    mutationFn: (d: any) => editing ? updateBranch(editing.id, d) : createBranch(d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['branches'] }); setOpen(false); reset(); setEditing(null) }
  })

  const openEdit = (branch: any) => { setEditing(branch); reset(branch); setOpen(true) }
  const openCreate = () => { setEditing(null); reset({}); setOpen(true) }

  if (isLoading) return <Spinner />

  const branches = data?.data?.results || data?.data || []

  return (
    <div>
      <PageHeader title="Branches" subtitle={`${branches.length} branches`}
        action={<button className="btn-primary" onClick={openCreate}>+ New Branch</button>} />
      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Code</th><th>Name</th><th>Manager</th><th>Phone</th><th>Status</th><th>Opening</th><th></th></tr></thead>
          <tbody>
            {branches.map((b: any) => (
              <tr key={b.id}>
                <td className="font-mono font-medium">{b.code}</td>
                <td className="font-medium">{b.name}</td>
                <td>{b.manager_name || '—'}</td>
                <td>{b.phone || '—'}</td>
                <td><StatusBadge status={b.status} /></td>
                <td>{b.opening_date ? formatDate(b.opening_date) : '—'}</td>
                <td><button className="text-brand hover:underline text-xs" onClick={() => openEdit(b)}>Edit</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <Modal isOpen={open} onClose={() => setOpen(false)} title={editing ? 'Edit Branch' : 'New Branch'}>
        <form onSubmit={handleSubmit((d) => mutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Code *</label><input className="input" {...register('code', { required: true })} /></div>
            <div><label className="label">Name *</label><input className="input" {...register('name', { required: true })} /></div>
            <div><label className="label">Manager Name</label><input className="input" {...register('manager_name')} /></div>
            <div><label className="label">Phone</label><input className="input" {...register('phone')} /></div>
            <div><label className="label">Opening Date</label><input className="input" type="date" {...register('opening_date')} /></div>
            <div><label className="label">Status</label>
              <select className="input" {...register('status')}>
                <option value="active">Active</option><option value="inactive">Inactive</option>
              </select>
            </div>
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
