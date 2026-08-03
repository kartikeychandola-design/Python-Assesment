import { useCallback, useEffect, useState } from 'react'

import {
  getAllowedTransitions,
  getTicket,
  transitionTicketStatus,
  updateTicket,
} from '../../api/tickets'
import { AppShell } from '../../components/layout/AppShell'
import { ErrorAlert } from '../../components/ui/ErrorAlert'
import { FieldErrorList } from '../../components/ui/FieldErrorList'
import { LoadingState } from '../../components/ui/LoadingState'
import { ApiError, type ApiFieldError } from '../../types/api-error'
import type { Ticket, TicketStatus, TicketUpdateInput } from '../../types/ticket'
import { navigate } from '../../routes/navigation'
import { StatusTransitionControl } from './StatusTransitionControl'
import { TicketEditForm } from './TicketEditForm'
import { TicketSummary } from './TicketSummary'

interface TicketDetailPageProps {
  ticketId: string
}

export function TicketDetailPage({ ticketId }: TicketDetailPageProps) {
  const [ticket, setTicket] = useState<Ticket | null>(null)
  const [allowedStatuses, setAllowedStatuses] = useState<TicketStatus[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isMutating, setIsMutating] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [fieldErrors, setFieldErrors] = useState<ApiFieldError[] | undefined>()
  const [reloadToken, setReloadToken] = useState(0)

  const loadDetail = useCallback(async () => {
    setIsLoading(true)
    setErrorMessage(null)
    setFieldErrors(undefined)

    try {
      const [ticketResponse, transitionsResponse] = await Promise.all([
        getTicket(ticketId),
        getAllowedTransitions(ticketId),
      ])
      setTicket(ticketResponse)
      setAllowedStatuses(transitionsResponse.allowed_statuses)
    } catch (error) {
      setTicket(null)
      setAllowedStatuses([])
      if (error instanceof ApiError) {
        setErrorMessage(error.message)
        setFieldErrors(error.details?.fields as ApiFieldError[] | undefined)
      } else {
        setErrorMessage('Unable to load this ticket. Please try again.')
      }
    } finally {
      setIsLoading(false)
    }
  }, [ticketId])

  useEffect(() => {
    void loadDetail()
  }, [loadDetail, reloadToken])

  async function handleUpdate(input: TicketUpdateInput) {
    setIsMutating(true)
    setErrorMessage(null)
    setFieldErrors(undefined)
    try {
      const updated = await updateTicket(ticketId, input)
      const transitions = await getAllowedTransitions(ticketId)
      setTicket(updated)
      setAllowedStatuses(transitions.allowed_statuses)
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message)
        setFieldErrors(error.details?.fields as ApiFieldError[] | undefined)
        if (error.code === 'concurrent_ticket_update') {
          await loadDetail()
        }
      } else {
        setErrorMessage('Unable to save ticket changes.')
      }
    } finally {
      setIsMutating(false)
    }
  }

  async function handleTransition(status: TicketStatus) {
    setIsMutating(true)
    setErrorMessage(null)
    setFieldErrors(undefined)
    try {
      const updated = await transitionTicketStatus(ticketId, status)
      const transitions = await getAllowedTransitions(ticketId)
      setTicket(updated)
      setAllowedStatuses(transitions.allowed_statuses)
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message)
        setFieldErrors(error.details?.fields as ApiFieldError[] | undefined)
        if (
          error.code === 'invalid_status_transition' ||
          error.code === 'concurrent_ticket_update'
        ) {
          await loadDetail()
        }
      } else {
        setErrorMessage('Unable to change ticket status.')
      }
    } finally {
      setIsMutating(false)
    }
  }

  return (
    <AppShell
      title={ticket?.title ?? 'Ticket detail'}
      actions={
        <button
          type="button"
          className="button button--secondary"
          onClick={() => navigate({ name: 'ticket-list' })}
        >
          Back to tickets
        </button>
      }
    >
      {errorMessage ? (
        <ErrorAlert
          title="Ticket detail problem"
          message={errorMessage}
          onRetry={() => setReloadToken((value) => value + 1)}
        />
      ) : null}
      <FieldErrorList fields={fieldErrors} />

      {isLoading ? <LoadingState label="Loading ticket…" /> : null}

      {!isLoading && ticket ? (
        <>
          <section className="panel">
            <h2 className="panel-title">Overview</h2>
            <TicketSummary ticket={ticket} />
          </section>

          <section className="panel">
            <h2 className="panel-title">Lifecycle</h2>
            <StatusTransitionControl
              currentStatus={ticket.status}
              allowedStatuses={allowedStatuses}
              disabled={isMutating}
              onTransition={handleTransition}
            />
          </section>

          <section className="panel">
            <h2 className="panel-title">Editable fields</h2>
            <TicketEditForm
              ticket={ticket}
              disabled={isMutating}
              onSubmit={handleUpdate}
            />
          </section>

          <section className="panel panel--muted">
            <h2 className="panel-title">Coming next</h2>
            <p className="empty-state">
              Comments will attach here without changing the page ownership model.
            </p>
          </section>
        </>
      ) : null}
    </AppShell>
  )
}
