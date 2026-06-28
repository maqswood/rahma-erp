import React from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'

export default function ActivityLogPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['activity-logs'],
    queryFn: () => api.get('/core/activity-logs/'),
  })
  const logs = data?.data?.results || data?.data || []

  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Activity Log" subtitle="Immutable audit trail of all system actions" />
      <div className="card p-0 table-container">
        <table>
          <thead>
            <tr><th>Time</th><th>User</th><th>Module</th><th>Action</th><th>Object</th><th>IP</th></tr>
          </thead>
          <tbody>
            {logs.map((log: any) => (
              <tr key={log.id}>
                <td className="text-xs text-gray-500 whitespace-nowrap">{new Date(log.created_at).toLocaleString()}</td>
                <td className="text-sm font-medium">{log.user_name || '—'}</td>
                <td><span className="badge-blue">{log.module}</span></td>
                <td><span className="badge-gray">{log.action}</span></td>
                <td className="font-mono text-xs text-gray-500">{log.object_id || '—'}</td>
                <td className="text-xs text-gray-400">{log.ip_address || '—'}</td>
              </tr>
            ))}
            {logs.length === 0 && (
              <tr><td colSpan={6} className="text-center text-gray-400 py-8">No activity recorded yet</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
