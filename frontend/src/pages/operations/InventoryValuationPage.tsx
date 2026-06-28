import React from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { formatMoney, formatNumber } from '../../utils/format'

export default function InventoryValuationPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['inventory-valuation'],
    queryFn: () => api.get('/operations/inventory/valuation/'),
  })

  const products = data?.data?.products || []
  const totalValue = data?.data?.total_inventory_value || 0

  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Inventory Valuation" subtitle="Stock balance × Weighted Average Cost (WAC)" />

      <div className="card mb-6 flex items-center justify-between bg-brand text-white">
        <div>
          <div className="text-sm text-white/70">Total Inventory Value</div>
          <div className="text-3xl font-bold mt-1">{formatMoney(totalValue)}</div>
        </div>
        <div className="text-4xl opacity-30">📦</div>
      </div>

      <div className="card p-0 table-container">
        <table>
          <thead>
            <tr>
              <th>Code</th><th>Product</th>
              <th className="text-right">Stock (Units)</th>
              <th className="text-right">WAC (SAR)</th>
              <th className="text-right">Total Value</th>
              <th>Value %</th>
            </tr>
          </thead>
          <tbody>
            {products.map((p: any) => {
              const pct = totalValue > 0 ? ((p.total_value / totalValue) * 100).toFixed(1) : '0'
              return (
                <tr key={p.product_id}>
                  <td className="font-mono text-sm">{p.product_code}</td>
                  <td className="font-medium">{p.name}</td>
                  <td className="text-right">{formatNumber(p.balance)}</td>
                  <td className="text-right text-gray-600">{formatMoney(p.wac)}</td>
                  <td className="text-right font-semibold">{formatMoney(p.total_value)}</td>
                  <td>
                    <div className="flex items-center gap-2">
                      <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
                        <div className="h-full bg-brand rounded-full" style={{ width: `${pct}%` }} />
                      </div>
                      <span className="text-xs text-gray-500 w-10 text-right">{pct}%</span>
                    </div>
                  </td>
                </tr>
              )
            })}
            {products.length === 0 && (
              <tr><td colSpan={6} className="text-center py-8 text-gray-400">No inventory data — post a purchase first</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
