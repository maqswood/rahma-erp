import React from 'react'
interface Props { currentPage: number; totalPages: number; onPageChange: (p: number) => void }
export function Pagination({ currentPage, totalPages, onPageChange }: Props) {
  if (totalPages <= 1) return null
  return (
    <div className="flex items-center justify-between mt-4 text-sm text-gray-600">
      <span>Page {currentPage} of {totalPages}</span>
      <div className="flex gap-2">
        <button className="btn-secondary py-1 px-3 text-xs" disabled={currentPage === 1} onClick={() => onPageChange(currentPage - 1)}>Prev</button>
        <button className="btn-secondary py-1 px-3 text-xs" disabled={currentPage === totalPages} onClick={() => onPageChange(currentPage + 1)}>Next</button>
      </div>
    </div>
  )
}
