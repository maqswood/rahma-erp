import React from 'react'
import { useQuery } from '@tanstack/react-query'
import api from '../../api/axios'
import { PageHeader } from '../../components/common/PageHeader'
import { Spinner } from '../../components/common/Spinner'
import { StatusBadge } from '../../utils/statusBadge'
import { formatMoney } from '../../utils/format'

export default function EmployeesPage() {
  const { data, isLoading } = useQuery({ queryKey: ['employees'], queryFn: () => api.get('/employees/') })
  const employees = data?.data?.results || data?.data || []
  if (isLoading) return <Spinner />

  return (
    <div>
      <PageHeader title="Employees" subtitle={`${employees.length} employees`} />
      <div className="card p-0 table-container">
        <table>
          <thead><tr><th>Code</th><th>Name</th><th>Department</th><th>Branch</th><th>Job Title</th><th>Total Salary</th><th>Status</th></tr></thead>
          <tbody>
            {employees.map((e: any) => (
              <tr key={e.id}>
                <td className="font-mono font-medium">{e.employee_code}</td>
                <td className="font-medium">{e.full_name}</td>
                <td>{e.department_name}</td>
                <td>{e.branch_name}</td>
                <td>{e.job_title}</td>
                <td>{formatMoney(e.total_salary)}</td>
                <td><StatusBadge status={e.status} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
