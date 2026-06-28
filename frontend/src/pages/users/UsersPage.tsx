import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { getBranches } from '../../api/branches'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { useToast } from '../../components/common/Toast'
import { useForm } from 'react-hook-form'

const ROLES = [
  { value: 'owner',            label: 'Owner' },
  { value: 'accountant',       label: 'Accountant' },
  { value: 'sales_van_manager',label: 'Sales Van Manager' },
  { value: 'sales_van_staff',  label: 'Sales Van Staff' },
  { value: 'branch_manager',   label: 'Branch Manager' },
  { value: 'cash_collector',   label: 'Cash Collector' },
  { value: 'auditor',          label: 'Auditor (Read-Only)' },
]

export default function UsersPage() {
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState<any>(null)
  const qc = useQueryClient()
  const { toast } = useToast()
  const { register, handleSubmit, reset, watch } = useForm()
  const role = watch('role')

  const { data, isLoading } = useQuery({ queryKey: ['users'], queryFn: () => api.get('/auth/users/') })
  const { data: branchData } = useQuery({ queryKey: ['branches'], queryFn: () => getBranches() })

  const createMutation = useMutation({
    mutationFn: (d: any) => editing ? api.patch(`/auth/users/${editing.id}/`, d) : api.post('/auth/users/', d),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['users'] })
      toast(editing ? 'User updated' : 'User created')
      setOpen(false); reset(); setEditing(null)
    },
    onError: (err: any) => toast(err.response?.data?.detail || 'Failed to save user', 'error'),
  })

  const openCreate = () => { setEditing(null); reset({}); setOpen(true) }
  const openEdit   = (u: any) => { setEditing(u); reset(u); setOpen(true) }

  const users    = data?.data?.results || data?.data || []
  const branches = branchData?.data?.results || branchData?.data || []

  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader
        title="User Management"
        subtitle={`${users.length} system users`}
        action={<button className="btn-primary" onClick={openCreate}>+ Add User</button>}
      />

      <div className="card p-0 table-container">
        <table>
          <thead>
            <tr><th>Username</th><th>Full Name</th><th>Role</th><th>Branch</th><th>Email</th><th>Status</th><th></th></tr>
          </thead>
          <tbody>
            {users.map((u: any) => (
              <tr key={u.id}>
                <td className="font-mono font-medium text-sm">{u.username}</td>
                <td>{u.full_name}</td>
                <td><span className="badge-blue capitalize">{u.role.replace(/_/g, ' ')}</span></td>
                <td className="text-sm text-gray-500">{u.branch_name || '—'}</td>
                <td className="text-sm text-gray-500">{u.email || '—'}</td>
                <td><StatusBadge status={u.is_active ? 'active' : 'inactive'} /></td>
                <td>
                  <button className="text-brand hover:underline text-xs" onClick={() => openEdit(u)}>Edit</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <Modal isOpen={open} onClose={() => setOpen(false)} title={editing ? 'Edit User' : 'New User'} size="md">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Username *</label>
              <input className="input" {...register('username', { required: true })} /></div>
            <div><label className="label">Full Name *</label>
              <input className="input" {...register('full_name', { required: true })} /></div>
            <div><label className="label">Email</label>
              <input className="input" type="email" {...register('email')} /></div>
            <div><label className="label">Phone</label>
              <input className="input" {...register('phone')} /></div>
            <div className="col-span-2"><label className="label">Role *</label>
              <select className="input" {...register('role', { required: true })}>
                <option value="">Select role…</option>
                {ROLES.map(r => <option key={r.value} value={r.value}>{r.label}</option>)}
              </select>
            </div>
            {(role === 'branch_manager' || role === 'cash_collector') && (
              <div className="col-span-2"><label className="label">Branch</label>
                <select className="input" {...register('branch')}>
                  <option value="">Select branch…</option>
                  {branches.map((b: any) => <option key={b.id} value={b.id}>{b.name}</option>)}
                </select>
              </div>
            )}
            {!editing && (
              <div className="col-span-2"><label className="label">Password *</label>
                <input className="input" type="password" {...register('password', { required: !editing, minLength: 8 })} />
                <p className="text-xs text-gray-400 mt-1">Minimum 8 characters</p>
              </div>
            )}
          </div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
              {createMutation.isPending ? 'Saving…' : editing ? 'Update User' : 'Create User'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
