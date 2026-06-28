import React, { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { getPurchases, advancePurchase } from '../../api/operations'
import { getSuppliers } from '../../api/suppliers'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { StatusBadge } from '../../utils/statusBadge'
import { formatDate, formatMoney } from '../../utils/format'
import { SearchFilter } from '../../components/common/SearchFilter'
import { ConfirmDialog } from '../../components/common/ConfirmDialog'
import { useToast } from '../../components/common/Toast'
import { useFilters } from '../../hooks/useFilters'
import { useDebounce } from '../../hooks/useDebounce'

export default function PurchasesPage() {
  const qc = useQueryClient()
  const { toast } = useToast()
  const { filters, set, params } = useFilters()
  const debouncedSearch = useDebounce(filters.search)
  const [advanceTarget, setAdvanceTarget] = useState<any>(null)

  const { data: suppData } = useQuery({ queryKey: ['suppliers'], queryFn: () => getSuppliers() })
  const { data, isLoading } = useQuery({
    queryKey: ['purchases', params, debouncedSearch],
    queryFn: () => getPurchases({ ...params, search: debouncedSearch }),
  })

  const advance = useMutation({
    mutationFn: advancePurchase,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['purchases'] })
      toast(`Purchase advanced successfully`)
      setAdvanceTarget(null)
    },
    onError: () => toast('Failed to advance purchase', 'error'),
  })

  const purchases = data?.data?.results || data?.data || []
  const suppliers  = suppData?.data?.results || suppData?.data || []

  return (
    <div>
      <PageHeader title="Purchases" subtitle={`${purchases.length} records`} />

      <SearchFilter
        search={filters.search}
        onSearch={set('search')}
        searchPlaceholder="Search purchase # or invoice…"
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
            key: 'supplier', label: 'Supplier', value: filters.branch, onChange: set('branch'),
            options: suppliers.map((s: any) => ({ value: s.id, label: s.name })),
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
                <th>Number</th><th>Supplier</th><th>Date</th>
                <th className="text-right">Total</th><th>Status</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {purchases.map((p: any) => (
                <tr key={p.id}>
                  <td className="font-mono font-medium text-sm">{p.purchase_number}</td>
                  <td>{p.supplier_name}</td>
                  <td className="text-sm">{formatDate(p.purchase_date)}</td>
                  <td className="text-right font-medium">{formatMoney(p.total_amount)}</td>
                  <td><StatusBadge status={p.status} /></td>
                  <td>
                    <div className="flex items-center gap-3">
                      {p.status !== 'posted' && (
                        <button
                          className="text-brand hover:underline text-xs font-medium"
                          onClick={() => setAdvanceTarget(p)}
                        >
                          Advance →
                        </button>
                      )}
                      <a
                        href={`/api/v1/operations/purchases/${p.id}/pdf/`}
                        target="_blank" rel="noreferrer"
                        className="text-gray-400 hover:text-brand text-xs"
                      >📄 PDF</a>
                    </div>
                  </td>
                </tr>
              ))}
              {purchases.length === 0 && (
                <tr><td colSpan={6} className="text-center py-10 text-gray-400">No purchases found</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      <ConfirmDialog
        isOpen={!!advanceTarget}
        title="Advance Purchase"
        message={`Move "${advanceTarget?.purchase_number}" to the next status?`}
        confirmLabel="Advance"
        onConfirm={() => advance.mutate(advanceTarget?.id)}
        onCancel={() => setAdvanceTarget(null)}
      />
    </div>
  )
}
