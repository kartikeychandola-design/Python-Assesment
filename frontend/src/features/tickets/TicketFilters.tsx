import {
  TICKET_PRIORITY_OPTIONS,
  TICKET_STATUS_OPTIONS,
} from '../../constants/ticket'
import type { TicketPriority, TicketStatus } from '../../types/ticket'

export interface TicketFilterValues {
  status: TicketStatus | ''
  priority: TicketPriority | ''
  q: string
}

interface TicketFiltersProps {
  values: TicketFilterValues
  disabled?: boolean
  onChange: (values: TicketFilterValues) => void
  onSubmit: () => void
  onReset: () => void
}

export function TicketFilters({
  values,
  disabled = false,
  onChange,
  onSubmit,
  onReset,
}: TicketFiltersProps) {
  return (
    <form
      className="ticket-filters"
      onSubmit={(event) => {
        event.preventDefault()
        onSubmit()
      }}
    >
      <label>
        Status
        <select
          value={values.status}
          disabled={disabled}
          onChange={(event) =>
            onChange({
              ...values,
              status: event.target.value as TicketStatus | '',
            })
          }
        >
          <option value="">All statuses</option>
          {TICKET_STATUS_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </label>

      <label>
        Priority
        <select
          value={values.priority}
          disabled={disabled}
          onChange={(event) =>
            onChange({
              ...values,
              priority: event.target.value as TicketPriority | '',
            })
          }
        >
          <option value="">All priorities</option>
          {TICKET_PRIORITY_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </label>

      <label className="ticket-filters__search">
        Search
        <input
          type="search"
          value={values.q}
          disabled={disabled}
          placeholder="Search title or description"
          maxLength={200}
          onChange={(event) => onChange({ ...values, q: event.target.value })}
        />
      </label>

      <div className="ticket-filters__actions">
        <button type="submit" className="button" disabled={disabled}>
          Apply filters
        </button>
        <button type="button" className="button button--secondary" disabled={disabled} onClick={onReset}>
          Reset
        </button>
      </div>
    </form>
  )
}
