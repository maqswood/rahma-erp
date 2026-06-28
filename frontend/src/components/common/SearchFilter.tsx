import React from 'react'

interface FilterOption { value: string; label: string }

interface Props {
  search?: string
  onSearch?: (v: string) => void
  searchPlaceholder?: string
  filters?: {
    key: string
    label: string
    options: FilterOption[]
    value: string
    onChange: (v: string) => void
  }[]
  dateFrom?: string
  dateTo?: string
  onDateFrom?: (v: string) => void
  onDateTo?: (v: string) => void
  rightSlot?: React.ReactNode
}

export function SearchFilter({
  search, onSearch, searchPlaceholder = 'Search…',
  filters = [], dateFrom, dateTo, onDateFrom, onDateTo, rightSlot,
}: Props) {
  return (
    <div className="card mb-5 flex flex-wrap gap-3 items-end">
      {onSearch !== undefined && (
        <div className="flex-1 min-w-48">
          <label className="label">Search</label>
          <div className="relative">
            <span className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 text-sm">🔍</span>
            <input
              className="input pl-8"
              placeholder={searchPlaceholder}
              value={search}
              onChange={e => onSearch(e.target.value)}
            />
          </div>
        </div>
      )}

      {filters.map(f => (
        <div key={f.key} className="min-w-36">
          <label className="label">{f.label}</label>
          <select className="input" value={f.value} onChange={e => f.onChange(e.target.value)}>
            <option value="">All</option>
            {f.options.map(o => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
        </div>
      ))}

      {onDateFrom && (
        <div>
          <label className="label">From</label>
          <input className="input" type="date" value={dateFrom} onChange={e => onDateFrom(e.target.value)} />
        </div>
      )}
      {onDateTo && (
        <div>
          <label className="label">To</label>
          <input className="input" type="date" value={dateTo} onChange={e => onDateTo(e.target.value)} />
        </div>
      )}

      {rightSlot && <div className="ml-auto">{rightSlot}</div>}
    </div>
  )
}
