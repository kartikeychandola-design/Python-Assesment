import { useEffect, useState, type FormEvent } from 'react'

import { TICKET_PRIORITY_OPTIONS } from '../../constants/ticket'
import type { Ticket, TicketPriority, TicketUpdateInput } from '../../types/ticket'

export interface TicketEditFormValues {
  title: string
  description: string
  priority: TicketPriority
  assigned_to_id: string
}

interface TicketEditFormProps {
  ticket: Ticket
  disabled?: boolean
  onSubmit: (input: TicketUpdateInput) => Promise<void> | void
}

function toFormValues(ticket: Ticket): TicketEditFormValues {
  return {
    title: ticket.title,
    description: ticket.description,
    priority: ticket.priority,
    assigned_to_id: ticket.assigned_to_id ?? '',
  }
}

function buildUpdateInput(
  ticket: Ticket,
  values: TicketEditFormValues,
): TicketUpdateInput | null {
  const input: TicketUpdateInput = {}
  const nextAssignee = values.assigned_to_id.trim() || null

  if (values.title.trim() !== ticket.title) {
    input.title = values.title
  }
  if (values.description.trim() !== ticket.description) {
    input.description = values.description
  }
  if (values.priority !== ticket.priority) {
    input.priority = values.priority
  }
  if (nextAssignee !== ticket.assigned_to_id) {
    input.assigned_to_id = nextAssignee
  }

  return Object.keys(input).length > 0 ? input : null
}

export function TicketEditForm({ ticket, disabled = false, onSubmit }: TicketEditFormProps) {
  const [values, setValues] = useState<TicketEditFormValues>(() => toFormValues(ticket))
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [localError, setLocalError] = useState<string | null>(null)

  useEffect(() => {
    setValues(toFormValues(ticket))
    setLocalError(null)
  }, [ticket])

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const input = buildUpdateInput(ticket, values)
    if (!input) {
      setLocalError('Change at least one field before saving.')
      return
    }

    setLocalError(null)
    setIsSubmitting(true)
    try {
      await onSubmit(input)
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <form className="ticket-edit-form" onSubmit={(event) => void handleSubmit(event)}>
      <label>
        Title
        <input
          value={values.title}
          disabled={disabled || isSubmitting}
          maxLength={200}
          required
          onChange={(event) => setValues({ ...values, title: event.target.value })}
        />
      </label>

      <label>
        Description
        <textarea
          value={values.description}
          disabled={disabled || isSubmitting}
          rows={6}
          required
          onChange={(event) => setValues({ ...values, description: event.target.value })}
        />
      </label>

      <label>
        Priority
        <select
          value={values.priority}
          disabled={disabled || isSubmitting}
          onChange={(event) =>
            setValues({
              ...values,
              priority: event.target.value as TicketPriority,
            })
          }
        >
          {TICKET_PRIORITY_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      </label>

      <label>
        Assignee user ID
        <input
          value={values.assigned_to_id}
          disabled={disabled || isSubmitting}
          placeholder="UUID or leave blank to unassign"
          onChange={(event) =>
            setValues({ ...values, assigned_to_id: event.target.value })
          }
        />
      </label>

      {localError ? <p className="inline-error">{localError}</p> : null}

      <div className="form-actions">
        <button type="submit" className="button" disabled={disabled || isSubmitting}>
          {isSubmitting ? 'Saving…' : 'Save changes'}
        </button>
      </div>
    </form>
  )
}
