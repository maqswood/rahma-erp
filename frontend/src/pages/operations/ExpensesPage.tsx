import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getExpenses, advanceExpense, createExpense } from '../../api/operations'
import { getBranches } from '../../api/branches'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { Modal } from '../../components/common/Modal'
import { StatusBadge } from '../../utils/statusBadge'
import { SearchFilter } from '../../components/common/SearchFilter'
import { ConfirmDialog } from '../../components/common/ConfirmDialog'
import { useToast } from '../../components/common/Toast'
import { useFilters } from '../../hooks/useFilters'
import { useDebounce } from '../../hooks/useDebounce'
import { formatDate, formatMoney } from '../../utils/format'
import { useForm } from 'react-hook-form'

export default function ExpensesPage() {
  const qc = useQueryClient()
  const { toast } = useToast()
  const { filters, set, params } = useFilters()
  const debouncedSearch = useDebounce(filters.search)
  const [open, setOpen] = useState(false)
  const [advanceTarget, setAdvanceTarget] = useState<any>(null)
  const { register, handleSubmit, reset } = useForm()

  const { data: branchData } = useQuery({ queryKey: ['branches'], queryFn: () => getBranches() })
  const { data: catData } = useQuery({ queryKey: ['expense-cats'], queryFn: () => api.get('/operations/expense-categories/') })
  const { data, isLoading } = useQuery({
    queryKey: ['expenses', params, debouncedSearch],
    queryFn: () => getExpenses({ ...params, search: debouncedSearch }),
  })

  const createMutation = useMutation({
    mutationFn: createExpense,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['expenses'] })
      toast('Expense created')
      setOpen(false); reset()
    },
    onError: () => toast('Failed to create expense', 'error'),
  })

  const advance = useMutation({
    mutationFn: advanceExpense,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['expenses'] })
      toast('Expense advanced')
      setAdvanceTarget(null)
    },
    onError: () => toast('Failed to advance expense', 'error'),
  })

  const expenses  = data?.data?.results || data?.data || []
  const branches  = branchData?.data?.results || branchData?.data || []
  const categories = catData?.data?.results || catData?.data || []

  return (
    <div>
      <PageHeader title="Expenses" subtitle={`${expenses.length} records`}
        action={<button className="btn-primary" onClick={() => { reset(); setOpen(true) }}>+ New Expense</button>} />

      <SearchFilter
        search={filters.search} onSearch={set('search')}
        searchPlaceholder="Search expense number or description…"
        filters={[
          {
            key: 'status', label: 'Status', value: filters.status, onChange: set('status'),
            options: [
              { value: 'draft', label: 'Draft' },
              { value: 'submitted', label: 'Submitted' },
              { value: 'approved', label: 'Approved' },
              { value: 'posted', label: 'Posted' },
            ],
          },
          {
            key: 'branch', label: 'Branch', value: filters.branch, onChange: set('branch'),
            options: branches.map((b: any) => ({ value: b.id, label: b.name })),
          },
        ]}
        dateFrom={filters.dateFrom} onDateFrom={set('dateFrom')}
        dateTo={filters.dateTo}     onDateTo={set('dateTo')}
      />

      {isLoading ? <Spinner /> : (
        <div className="card p-0 table-container">
          <table>
            <thead>
              <tr><th>Number</th><th>Branch</th><th>Category</th><th>Date</th>
                  <th className="text-right">Amount</th><th>Status</th><th>Actions</th></tr>
            </thead>
            <tbody>
              {expenses.map((e: any) => (
                <tr key={e.id}>
                  <td className="font-mono text-sm">{e.expense_number}</td>
                  <td>{e.branch_name}</td>
                  <td className="text-sm text-gray-600">{e.category_name}</td>
                  <td className="text-sm">{formatDate(e.expense_date)}</td>
                  <td className="text-right font-medium text-red-600">{formatMoney(e.amount)}</td>
                  <td><StatusBadge status={e.status} /></td>
                  <td>
                    {e.status !== 'posted' && (
                      <button className="text-brand hover:underline text-xs"
                        onClick={() => setAdvanceTarget(e)}>Advance →</button>
                    )}
                  </td>
                </tr>
              ))}
              {expenses.length === 0 && (
                <tr><td colSpan={7} className="text-center py-10 text-gray-400">No expenses found</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      <Modal isOpen={open} onClose={() => setOpen(false)} title="New Expense">
        <form onSubmit={handleSubmit((d) => createMutation.mutate(d))} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="label">Expense # *</label>
              <input className="input" {...register('expense_number', { required: true })} /></div>
            <div><label className="label">Date *</label>
              <input className="input" type="date" {...register('expense_date', { required: true })} /></div>
            <div><label className="label">Branch *</label>
              <select className="input" {...register('branch', { required: true })}>
                <option value="">Select…</option>
                {branches.map((b: any) => <option key={b.id} value={b.id}>{b.name}</option>)}
              </select>
            </div>
            <div><label className="label">Category *</label>
              <select className="input" {...register('expense_category', { required: true })}>
                <option value="">Select…</option>
                {categories.map((c: any) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
            </div>
            <div className="col-span-2"><label className="label">Amount (SAR) *</label>
              <input className="input" type="number" step="0.01" {...register('amount', { required: true })} /></div>
          </div>
          <div><label className="label">Description</label>
            <textarea className="input" rows={2} {...register('description')} /></div>
          <div className="flex gap-2 justify-end">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>Cancel</button>
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
              {createMutation.isPending ? 'Saving…' : 'Save'}
            </button>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        isOpen={!!advanceTarget}
        title="Advance Expense"
        message={`Move "${advanceTarget?.expense_number}" to the next status?`}
        confirmLabel="Advance"
        onConfirm={() => advance.mutate(advanceTarget?.id)}
        onCancel={() => setAdvanceTarget(null)}
      />
    </div>
  )
}
