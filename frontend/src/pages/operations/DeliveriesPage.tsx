import React from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getDeliveries, advanceDelivery } from '../../api/operations'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { StatusBadge } from '../../utils/statusBadge'
import { formatDate, formatMoney } from '../../utils/format'

export default function DeliveriesPage() {
  const qc = useQueryClient()
  const { data, isLoading } = useQuery({ queryKey: ['deliveries'], queryFn: () => getDeliveries() })
  const advance = useMutation({
    mutationFn: advanceDelivery,
    onSuccess: () => qc.invalidateQueries({ queryKey: ['deliveries'] })
  })
  const deliveries = data?.data?.results || data?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Deliveries" subtitle={`${deliveries.length} records`} />
      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Number</th><th>Branch</th><th>Date</th><th>Total</th><th>Status</th><th></th></tr></thead>
          <tbody>
            {deliveries.map((d: any) => (
              <tr key={d.id}>
                <td className="font-mono font-medium">{d.delivery_number}</td>
                <td>{d.branch_name}</td>
                <td>{formatDate(d.delivery_date)}</td>
                <td className="font-medium">{formatMoney(d.total_amount)}</td>
                <td><StatusBadge status={d.status} /></td>
                <td className="flex gap-3 items-center">
                  {d.status !== 'delivered' && (
                    <button className="text-brand hover:underline text-xs" onClick={() => advance.mutate(d.id)}>Advance →</button>
                  )}
                  <a href={`/api/v1/operations/deliveries/${d.id}/pdf/`} target="_blank" rel="noreferrer"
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
