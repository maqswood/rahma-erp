import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../../api/axios'
import { getBranches } from '../../api/branches'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { SearchFilter } from '../../components/common/SearchFilter'
import { useToast } from '../../components/common/Toast'
import { useFilters } from '../../hooks/useFilters'
import { useDebounce } from '../../hooks/useDebounce'
import { formatMoney } from '../../utils/format'
import { useForm } from 'react-hook-form'

type Tab = 'employees' | 'attendance' | 'leaves'

export default function EmployeesPage() {
  const [tab, setTab] = useState<Tab>('employees')
  const [open, setOpen] = useState(false)
  const qc = useQueryClient()
  const { toast } = useToast()
  const { filters, set, params } = useFilters()
  const debouncedSearch = useDebounce(filters.search)
  const { register, handleSubmit, reset } = useForm()

  const { data: branchData } = useQuery({ queryKey: ['branches'], queryFn: () => getBranches() })
  const { data: deptData } = useQuery({ queryKey: ['departments'], queryFn: () => api.get('/employees/departments/') })

  const { data: empData, isLoading: empLoading } = useQuery({
    queryKey: ['employees', params, debouncedSearch],
    queryFn: () => api.get('/employees/', { params: { ...params, search: debouncedSearch } }),
    enabled: tab === 'employees',
  })

  const { data: attData, isLoading: attLoading } = useQuery({
    queryKey: ['attendance', params],
    queryFn: () => api.get('/employees/attendance/', { params }),
    enabled: tab === 'attendance',
  })

  const { data: leaveData, isLoading: leaveLoading } = useQuery({
    queryKey: ['leaves', params],
    queryFn: () => api.get('/employees/leaves/', { params }),
    enabled: tab === 'leaves',
  })

  const createEmployee = useMutation({
    mutationFn: (d: any) => api.post('/employees/', d),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['employees'] }); toast('Employee added'); setOpen(false); reset() },
    onError: () => toast('Failed to add employee', 'error'),
  })

  const approveLeave = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) =>
      api.patch(`/employees/leaves/${id}/`, { status }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['leaves'] }); toast('Leave status updated') },
  })

  const employees  = empData?.data?.results   || empData?.data   || []
  const attendance = attData?.data?.results   || attData?.data   || []
  const leaves     = leaveData?.data?.results || leaveData?.data || []
  const branches   = branchData?.data?.results || branchData?.data || []
  const departments = deptData?.data?.results || deptData?.data || []

  const TABS: { key: Tab; label: string }[] = [
    { key: 'employees', label: '👥 Employees' },
    { key: 'attendance', label: '🕐 Attendance' },
    { key: 'leaves', label: '🌴 Leave Requests' },
  ]

  return (
    <div>
      <PageHeader
        title="Employees"
        action={tab === 'employees' && (
          <button className="btn-primary" onClick={() => { reset(); setOpen(true) }}>+ Add Employee</button>
        )}
      />

      <div className="flex gap-2 mb-6 border-b border-gray-200">
        {TABS.map(t => (
          <button key={t.key} onClick={() => setTab(t.key)}
            className={`px-4 py-2 text-sm font-medium border-b-2 -mb-px transition-colors ${
              tab === t.key ? 'border-brand text-brand' : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}>
            {t.label}
          </button>
        ))}
      </div>

      {tab === 'employees' && (
        <>
          <SearchFilter
            search={filters.search} onSearch={set('search')}
            searchPlaceholder="Search name, code, national ID…"
            filters={[
              {
                key: 'status', label: 'Status', value: filters.status, onChange: set('status'),
                options: [{ value: 'active', label: 'Active' }, { value: 'inactive', label: 'Inactive' }, { value: 'on_leave', label: 'On Leave' }],
              },
              {
                key: 'branch', label: 'Branch', value: filters.branch, onChange: set('branch'),
                options: branches.map((b: any) => ({ value: b.id, label: b.name })),
              },
            ]}
          />
          {empLoading ? <Spinner /> : (
            <div className="card p-0 table-container">
              <table>
                <thead>
                  <tr><th>Code</th><th>Name</th><th>Department</th><th>Branch</th><th>Job Title</th>
                      <th className="text-right">Total Salary</th><th>Status</th></tr>
                </thead>
                <tbody>
                  {employees.map((e: any) => (
                    <tr key={e.id}>
                      <td className="font-mono text-sm">{e.employee_code}</td>
                      <td className="font-medium">{e.full_name}</td>
                      <td className="text-sm text-gray-600">{e.department_name}</td>
                      <td className="text-sm text-gray-600">{e.branch_name}</td>
                      <td className="text-sm">{e.job_title}</td>
                      <td className="text-right font-medium">{formatMoney(e.total_salary)}</td>
                      <td><StatusBadge status={e.status} /></td>
                    </tr>
                  ))}
                  {employees.length === 0 && (
                    <tr><td colSpan={7} className="text-center py-10 text-gray-400">No employees found</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      {tab === 'attendance' && (
        attLoading ? <Spinner /> : (
          <div className="card p-0 table-container">
            <table>
              <thead><tr><th>Employee</th><th>Date</th><th>Check In</th><th>Check Out</th><th>Present</th><th>Notes</th></tr></thead>
              <tbody>
                {attendance.map((a: any) => (
                  <tr key={a.id}>
                    <td className="font-medium text-sm">{a.employee_name}</td>
                    <td className="text-sm">{a.attendance_date}</td>
                    <td className="text-sm text-green-700">{a.check_in || '—'}</td>
                    <td className="text-sm text-red-600">{a.check_out || '—'}</td>
                    <td>{a.is_present ? <span className="badge-green">Present</span> : <span className="badge-red">Absent</span>}</td>
                    <td className="text-sm text-gray-500">{a.notes || '—'}</td>
                  </tr>
                ))}
                {attendance.length === 0 && (
                  <tr><td colSpan={6} className="text-center py-10 text-gray-400">No attendance records</td></tr>
                )}
              </tbody>
            </table>
          </div>
        )
      )}

      {tab === 'leaves' && (
        leaveLoading ? <Spinner /> : (
          <div className="card p-0 table-container">
            <table>
              <thead><tr><th>Employee</th><th>Type</th><th>From</th><th>To</th><th>Days</th><th>Status</th><th>Actions</th></tr></thead>
              <tbody>
                {leaves.map((l: any) => (
                  <tr key={l.id}>
                    <td className="font-medium text-sm">{l.employee_name}</td>
                    <td className="capitalize text-sm">{l.leave_type}</td>
                    <td className="text-sm">{l.start_date}</td>
                    <td className="text-sm">{l.end_date}</td>
                    <td className="text-center">{l.days}</td>
                    <td><StatusBadge status={l.status} /></td>
                    <td>
                      {l.status === 'pending' && (
                        <div className="flex gap-2">
                          <button className="text-green-600 hover:underline text-xs"
                            onClick={() => approveLeave.mutate({ id: l.id, status: 'approved' })}>Approve</button>
                          <button className="text-red-600 hover:underline text-xs"
                            onClick={() => approveLeave.mutate({ id: l.id, status: 'rejected' })}>Reject</button>
                        </div>
                      )}
                    </td>
                  </tr>
                ))}
                {leaves.length === 0 && (
                  <tr><td colSpan={7} className="text-center py-10 text-gray-400">No leave requests</td></tr>
                )}
              </tbody>
            </table>
          </div>
        )
      )}

      {/* Add Employee Modal */}
      <Modal isOpen={open} onClose={() => setOpen(false)} title="Add Employee" size="lg">
        <form onSubmit={handleSubmit((d) => createEmployee.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Employee Code *</label>
              <input className="input" {...register('employee_code', { required: true })} /></div>
            <div><label className="label">Full Name *</label>
              <input className="input" {...register('full_name', { required: true })} /></div>
            <div><label className="label">National ID *</label>
              <input className="input" {...register('national_id', { required: true })} /></div>
            <div><label className="label">Phone</label>
              <input className="input" {...register('phone')} /></div>
            <div><label className="label">Job Title *</label>
              <input className="input" {...register('job_title', { required: true })} /></div>
            <div><label className="label">Hire Date *</label>
              <input className="input" type="date" {...register('hire_date', { required: true })} /></div>
            <div><label className="label">Branch *</label>
              <select className="input" {...register('branch', { required: true })}>
                <option value="">Select…</option>
                {branches.map((b: any) => <option key={b.id} value={b.id}>{b.name}</option>)}
              </select>
            </div>
            <div><label className="label">Department *</label>
              <select className="input" {...register('department', { required: true })}>
                <option value="">Select…</option>
                {departments.map((d: any) => <option key={d.id} value={d.id}>{d.name}</option>)}
              </select>
            </div>
            <div><label className="label">Basic Salary (SAR) *</label>
              <input className="input" type="number" step="0.01" {...register('base_salary', { required: true })} /></div>
            <div><label className="label">Housing Allowance</label>
              <input className="input" type="number" step="0.01" defaultValue="0" {...register('housing_allowance')} /></div>
            <div><label className="label">Transport Allowance</label>
              <input className="input" type="number" step="0.01" defaultValue="0" {...register('transport_allowance')} /></div>
          </div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createEmployee.isPending}>
              {createEmployee.isPending ? 'Saving…' : 'Add Employee'}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
