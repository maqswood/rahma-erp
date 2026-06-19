import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { getCashCollections } from '../../api/operations'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { formatDate, formatMoney } from '../../utils/format'

export default function CashCollectionsPage() {
  const { data, isLoading } = useQuery({ queryKey: ['cash-collections'], queryFn: () => getCashCollections() })
  const collections = data?.data?.results || data?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Cash Collections" />
      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Number</th><th>Branch</th><th>Date</th><th>Amount</th><th>Collector</th><th>Receipt #</th></tr></thead>
          <tbody>
            {collections.map((c: any) => (
              <tr key={c.id}>
                <td className="font-mono">{c.collection_number}</td>
                <td>{c.branch_name}</td>
                <td>{formatDate(c.collection_date)}</td>
                <td className="font-medium text-green-700">{formatMoney(c.amount)}</td>
                <td>{c.collector_name}</td>
                <td>{c.receipt_number || '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
