import React from 'react'
export function Spinner({ size = 'md' }: { size?: 'sm' | 'md' | 'lg' }) {
  const s = { sm: 'w-4 h-4', md: 'w-8 h-8', lg: 'w-12 h-12' }[size]
  return (
    <div className="flex items-center justify-center p-4">
      <div className={`${s} border-4 border-brand border-t-transparent rounded-full animate-spin`} />
    </div>
  )
}
