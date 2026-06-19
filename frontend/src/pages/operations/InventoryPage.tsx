import React from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { formatNumber } from '../../utils/format'

export default function InventoryPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['inventory-stock'],
    queryFn: () => api.get('/operations/inventory/stock/')
  })

  const stock: any[] = data?.data || []

  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Inventory Stock" subtitle="Current balance per product" />
      <div className="card p-0 table-container">
        <table>
          <thead>
            <tr>
              <th>Code</th>
              <th>Product</th>
              <th>Current Stock</th>
              <th>Min Stock</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {stock.map((item: any) => {
              const current = Number(item.current_stock ?? 0)
              const minimum = Number(item.minimum_stock ?? 0)
              const isLow = current <= minimum
              return (
                <tr key={item.id}>
                  <td className="font-mono font-medium">{item.product_code}</td>
                  <td>{item.name}</td>
                  <td className={`font-medium ${isLow ? 'text-red-600' : 'text-green-700'}`}>
                    {formatNumber(current)}
                  </td>
                  <td className="text-gray-500">{formatNumber(minimum)}</td>
                  <td>
                    {isLow
                      ? <span className="badge-red">Low Stock</span>
                      : <span className="badge-green">OK</span>}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
