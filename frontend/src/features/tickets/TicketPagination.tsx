interface TicketPaginationProps {
  offset: number
  limit: number
  itemCount: number
  disabled?: boolean
  onPrevious: () => void
  onNext: () => void
}

export function TicketPagination({
  offset,
  limit,
  itemCount,
  disabled = false,
  onPrevious,
  onNext,
}: TicketPaginationProps) {
  const pageNumber = Math.floor(offset / limit) + 1
  const canGoPrevious = offset > 0
  const canGoNext = itemCount === limit

  return (
    <div className="pagination">
      <button
        type="button"
        className="button button--secondary"
        disabled={disabled || !canGoPrevious}
        onClick={onPrevious}
      >
        Previous
      </button>
      <p>
        Page {pageNumber}
        {itemCount > 0 ? ` · showing ${itemCount} ticket${itemCount === 1 ? '' : 's'}` : ''}
      </p>
      <button
        type="button"
        className="button button--secondary"
        disabled={disabled || !canGoNext}
        onClick={onNext}
      >
        Next
      </button>
    </div>
  )
}
