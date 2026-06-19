import React from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getExpenses, advanceExpense } from '../../api/operations'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { StatusBadge } from '../../utils/statusBadge'
import { formatDate, formatMoney } from '../../utils/format'

export default function ExpensesPage() {
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['expenses'], queryFn: () => getExpenses() })
  const advance = useMutation({ mutationFn: advanceExpense, onSuccess: () => qc.invalidateQueries({ queryKey: ['expenses'] }) })
  const expenses = data?.data?.results || data?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Expenses" subtitle={`${expenses.length} records`} />
      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Number</th><th>Branch</th><th>Category</th><th>Date</th><th>Amount</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {expenses.map((e: any) => (
              <tr key={e.id}>
                <td className="font-mono">{e.expense_number}</td>
                <td>{e.branch_name}</td>
                <td>{e.category_name}</td>
                <td>{formatDate(e.expense_date)}</td>
                <td className="font-medium text-red-600">{formatMoney(e.amount)}</td>
                <td><StatusBadge status={e.status} /></td>
                <td>{e.status !== 'posted' && (
                  <button className="text-brand hover:underline text-xs" onClick={() => advance.mutate(e.id)}>Advance →</button>
                )}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
