import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { formatMoney, formatNumber } from '../../utils/format'

export default function ManagementReportsPage() {
  const today = new Date().toISOString().slice(0, 10)
  const [from, setFrom] = useState(today.slice(0, 8) + '01')
  const [to, setTo] = useState(today)
  const params = { date_from: from, date_to: to, limit: 10 }

  const topProducts  = useQuery({ queryKey: ['top-products', params],  queryFn: () => api.get('/reports/top-products/', { params }) })
  const topSuppliers = useQuery({ queryKey: ['top-suppliers', params], queryFn: () => api.get('/reports/top-suppliers/', { params }) })
  const invSummary   = useQuery({ queryKey: ['inv-summary', params],   queryFn: () => api.get('/reports/inventory-summary/', { params }) })

  const products  = topProducts.data?.data?.top_products || []
  const suppliers = topSuppliers.data?.data?.top_suppliers || []
  const stock     = invSummary.data?.data?.current_stock || []

  return (
    <div>
      <PageHeader title="Management Reports" />
      <div className="card mb-6 flex gap-4 items-end flex-wrap">
        <div><label className="label">From</label><input className="input" type="date" value={from} onChange={e => setFrom(e.target.value)} /></div>
        <div><label className="label">To</label><input className="input" type="date" value={to} onChange={e => setTo(e.target.value)} /></div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Top Products */}
        <div className="card">
          <h3 className="mb-4">Top 10 Products by Value</h3>
          {topProducts.isLoading ? <Spinner size="sm" /> : (
            <table className="w-full text-sm">
              <thead><tr className="border-b border-gray-100"><th className="text-left pb-2">Product</th><th className="text-right pb-2">Qty</th><th className="text-right pb-2">Value</th></tr></thead>
              <tbody>
                {products.map((p: any, i: number) => (
                  <tr key={i} className="border-b border-gray-50">
                    <td className="py-2">
                      <span className="inline-block w-5 h-5 rounded-full bg-brand text-white text-xs text-center leading-5 mr-2">{i+1}</span>
                      {p.product__name}
                    </td>
                    <td className="py-2 text-right text-gray-500">{formatNumber(p.total_qty)}</td>
                    <td className="py-2 text-right font-medium">{formatMoney(p.total_value)}</td>
                  </tr>
                ))}
                {products.length === 0 && <tr><td colSpan={3} className="py-6 text-center text-gray-400">No data</td></tr>}
              </tbody>
            </table>
          )}
        </div>

        {/* Top Suppliers */}
        <div className="card">
          <h3 className="mb-4">Top 10 Suppliers by Purchase Value</h3>
          {topSuppliers.isLoading ? <Spinner size="sm" /> : (
            <table className="w-full text-sm">
              <thead><tr className="border-b border-gray-100"><th className="text-left pb-2">Supplier</th><th className="text-right pb-2">Orders</th><th className="text-right pb-2">Value</th></tr></thead>
              <tbody>
                {suppliers.map((s: any, i: number) => (
                  <tr key={i} className="border-b border-gray-50">
                    <td className="py-2">
                      <span className="inline-block w-5 h-5 rounded-full bg-primary-600 text-white text-xs text-center leading-5 mr-2">{i+1}</span>
                      {s.supplier__name}
                    </td>
                    <td className="py-2 text-right text-gray-500">{s.orders}</td>
                    <td className="py-2 text-right font-medium">{formatMoney(s.total_value)}</td>
                  </tr>
                ))}
                {suppliers.length === 0 && <tr><td colSpan={3} className="py-6 text-center text-gray-400">No data</td></tr>}
              </tbody>
            </table>
          )}
        </div>
      </div>

      {/* Inventory Stock Summary */}
      <div className="card">
        <h3 className="mb-4">Current Inventory Stock</h3>
        {invSummary.isLoading ? <Spinner size="sm" /> : (
          <div className="table-container">
            <table>
              <thead><tr><th>Code</th><th>Product</th><th className="text-right">Current Stock</th><th className="text-right">Min Stock</th><th>Status</th></tr></thead>
              <tbody>
                {stock.map((s: any) => {
                  const cur = Number(s.current_balance ?? 0)
                  const min = Number(s.minimum_stock ?? 0)
                  return (
                    <tr key={s.product_code}>
                      <td className="font-mono text-sm">{s.product_code}</td>
                      <td>{s.name}</td>
                      <td className={`text-right font-medium ${cur <= min ? 'text-red-600' : 'text-green-700'}`}>{formatNumber(cur)}</td>
                      <td className="text-right text-gray-500">{formatNumber(min)}</td>
                      <td>{cur <= min ? <span className="badge-red">Low Stock</span> : <span className="badge-green">OK</span>}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
