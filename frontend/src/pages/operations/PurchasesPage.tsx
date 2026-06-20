import React from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getPurchases, advancePurchase } from '../../api/operations'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { StatusBadge } from '../../utils/statusBadge'
import { formatDate, formatMoney } from '../../utils/format'

export default function PurchasesPage() {
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['purchases'], queryFn: () => getPurchases() })
  const advance = useMutation({
    mutationFn: advancePurchase,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['purchases'] })
  })

  const purchases = data?.data?.results || data?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Purchases" subtitle={`${purchases.length} records`} />
      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Number</th><th>Supplier</th><th>Date</th><th>Total</th><th>Status</th><th>Actions</th></tr></thead>
          <tbody>
            {purchases.map((p: any) => (
              <tr key={p.id}>
                <td className="font-mono font-medium">{p.purchase_number}</td>
                <td>{p.supplier_name}</td>
                <td>{formatDate(p.purchase_date)}</td>
                <td className="font-medium">{formatMoney(p.total_amount)}</td>
                <td><StatusBadge status={p.status} /></td>
                <td className="flex gap-3 items-center">
                  {p.status !== 'posted' && (
                    <button className="text-brand hover:underline text-xs" disabled={advance.isPending}
                      onClick={() => advance.mutate(p.id)}>Advance →</button>
                  )}
                  <a href={`/api/v1/operations/purchases/${p.id}/pdf/`} target="_blank" rel="noreferrer"
                    className="text-gray-400 hover:text-brand text-xs">📄 PDF</a>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
