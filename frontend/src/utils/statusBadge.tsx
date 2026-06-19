import React from 'react'

const STATUS_CLASSES: Record<string, string> = {
  draft: 'badge-gray', submitted: 'badge-yellow', approved: 'badge-blue',
  posted: 'badge-green', completed: 'badge-green', delivered: 'badge-green',
  active: 'badge-green', inactive: 'badge-red', pending: 'badge-yellow',
  paid: 'badge-green',
}

export function StatusBadge({ status }: { status: string }) {
  const cls = STATUS_CLASSES[status] || 'badge-gray'
  return <span className={cls}>{status.replace('_', ' ')}</span>
}
