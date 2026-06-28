import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getDeliveries, advanceDelivery } from '../../api/operations'
import { getBranches } from '../../api/branches'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { StatusBadge } from '../../utils/statusBadge'
import { SearchFilter } from '../../components/common/SearchFilter'
import { ConfirmDialog } from '../../components/common/ConfirmDialog'
import { useToast } from '../../components/common/Toast'
import { useFilters } from '../../hooks/useFilters'
import { useDebounce } from '../../hooks/useDebounce'
import { formatDate, formatMoney } from '../../utils/format'

export default function DeliveriesPage() {
  const qc = useQueryClient()
  const { toast } = useToast()
  const { filters, set, params } = useFilters()
  const debouncedSearch = useDebounce(filters.search)
  const [advanceTarget, setAdvanceTarget] = useState<any>(null)

  const { data: branchData } = useQuery({ queryKey: ['branches'], queryFn: () => getBranches() })
  const { data, isLoading } = useQuery({
    queryKey: ['deliveries', params, debouncedSearch],
    queryFn: () => getDeliveries({ ...params, search: debouncedSearch }),
  })

  const advance = useMutation({
    mutationFn: advanceDelivery,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['deliveries'] })
      toast('Delivery advanced successfully')
      setAdvanceTarget(null)
    },
    onError: () => toast('Failed to advance delivery', 'error'),
  })

  const deliveries = data?.data?.results || data?.data || []
  const branches   = branchData?.data?.results || branchData?.data || []

  return (
    <div>
      <PageHeader title="Deliveries" subtitle={`${deliveries.length} records`} />

      <SearchFilter
        search={filters.search} onSearch={set('search')}
        searchPlaceholder="Search delivery number…"
        filters={[
          {
            key: 'status', label: 'Status', value: filters.status, onChange: set('status'),
            options: [
              { value: 'draft', label: 'Draft' },
              { value: 'approved', label: 'Approved' },
              { value: 'delivered', label: 'Delivered' },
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
              <tr>
                <th>Number</th><th>Branch</th><th>Date</th>
                <th className="text-right">Total</th><th>Status</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {deliveries.map((d: any) => (
                <tr key={d.id}>
                  <td className="font-mono font-medium text-sm">{d.delivery_number}</td>
                  <td>{d.branch_name}</td>
                  <td className="text-sm">{formatDate(d.delivery_date)}</td>
                  <td className="text-right font-medium">{formatMoney(d.total_amount)}</td>
                  <td><StatusBadge status={d.status} /></td>
                  <td>
                    <div className="flex items-center gap-3">
                      {d.status !== 'delivered' && (
                        <button className="text-brand hover:underline text-xs font-medium"
                          onClick={() => setAdvanceTarget(d)}>
                          Advance →
                        </button>
                      )}
                      <a href={`/api/v1/operations/deliveries/${d.id}/pdf/`}
                        target="_blank" rel="noreferrer"
                        className="text-gray-400 hover:text-brand text-xs">
                        📄 PDF
                      </a>
                    </div>
                  </td>
                </tr>
              ))}
              {deliveries.length === 0 && (
                <tr><td colSpan={6} className="text-center py-10 text-gray-400">No deliveries found</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      <ConfirmDialog
        isOpen={!!advanceTarget}
        title="Advance Delivery"
        message={`Move "${advanceTarget?.delivery_number}" to the next status?`}
        confirmLabel="Advance"
        onConfirm={() => advance.mutate(advanceTarget?.id)}
        onCancel={() => setAdvanceTarget(null)}
      />
    </div>
  )
}
