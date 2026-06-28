import { useState, useMemo } from 'react'

export interface FilterState {
  search: string
  status: string
  branch: string
  dateFrom: string
  dateTo: string
  [key: string]: string
}

export function useFilters(defaults: Partial<FilterState> = {}) {
  const [filters, setFilters] = useState<FilterState>({
    search: '', status: '', branch: '', dateFrom: '', dateTo: '',
    ...defaults,
  })

  const set = (key: keyof FilterState) => (value: string) =>
    setFilters(prev => ({ ...prev, [key]: value }))

  const params = useMemo(() => {
    const p: Record<string, string> = {}
    Object.entries(filters).forEach(([k, v]) => { if (v) p[k] = v })
    return p
  }, [filters])

  const reset = () => setFilters({
    search: '', status: '', branch: '', dateFrom: '', dateTo: '', ...defaults,
  })

  return { filters, set, params, reset }
}
