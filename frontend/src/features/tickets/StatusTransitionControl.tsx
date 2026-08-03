import { TICKET_STATUS_LABELS } from '../../constants/ticket'
import type { TicketStatus } from '../../types/ticket'

interface StatusTransitionControlProps {
  currentStatus: TicketStatus
  allowedStatuses: TicketStatus[]
  disabled?: boolean
  onTransition: (status: TicketStatus) => Promise<void> | void
}

export function StatusTransitionControl({
  currentStatus,
  allowedStatuses,
  disabled = false,
  onTransition,
}: StatusTransitionControlProps) {
  if (allowedStatuses.length === 0) {
    return (
      <p className="empty-state">
        No further status changes are allowed from{' '}
        <strong>{TICKET_STATUS_LABELS[currentStatus]}</strong>.
      </p>
    )
  }

  return (
    <div className="status-transition-control">
      <p>
        Current status:{' '}
        <span className={`status-pill status-pill--${currentStatus}`}>
          {TICKET_STATUS_LABELS[currentStatus]}
        </span>
      </p>
      <div className="status-transition-control__actions">
        {allowedStatuses.map((status) => (
          <button
            key={status}
            type="button"
            className="button button--secondary"
            disabled={disabled}
            onClick={() => void onTransition(status)}
          >
            Move to {TICKET_STATUS_LABELS[status]}
          </button>
        ))}
      </div>
    </div>
  )
}
