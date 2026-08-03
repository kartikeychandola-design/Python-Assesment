import { useEffect, useRef, useState } from 'react'

import { listTickets } from '../../api/tickets'
import { AppShell } from '../../components/layout/AppShell'
import { ErrorAlert } from '../../components/ui/ErrorAlert'
import { LoadingState } from '../../components/ui/LoadingState'
import { PAGE_SIZE } from '../../constants/ticket'
import { ApiError } from '../../types/api-error'
import type { Ticket, TicketListParams } from '../../types/ticket'
import { TicketFilters, type TicketFilterValues } from './TicketFilters'
import { TicketListTable } from './TicketListTable'
import { TicketPagination } from './TicketPagination'

const EMPTY_FILTERS: TicketFilterValues = {
  status: '',
  priority: '',
  q: '',
}

function toListParams(filters: TicketFilterValues, offset: number): TicketListParams {
  return {
    status: filters.status || undefined,
    priority: filters.priority || undefined,
    q: filters.q.trim() || undefined,
    limit: PAGE_SIZE,
    offset,
  }
}

export function TicketListPage() {
  const [draftFilters, setDraftFilters] = useState<TicketFilterValues>(EMPTY_FILTERS)
  const [appliedFilters, setAppliedFilters] = useState<TicketFilterValues>(EMPTY_FILTERS)
  const [offset, setOffset] = useState(0)
  const [tickets, setTickets] = useState<Ticket[]>([])
  const [isInitialLoading, setIsInitialLoading] = useState(true)
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [errorMessage, setErrorMessage] = useState<string | null>(null)
  const [reloadToken, setReloadToken] = useState(0)
  const hasLoadedOnceRef = useRef(false)

  useEffect(() => {
    let cancelled = false

    async function fetchPage() {
      setErrorMessage(null)
      if (hasLoadedOnceRef.current) {
        setIsRefreshing(true)
      } else {
        setIsInitialLoading(true)
      }

      try {
        const response = await listTickets(toListParams(appliedFilters, offset))
        if (cancelled) {
          return
        }
        setTickets(response.items)
        hasLoadedOnceRef.current = true
      } catch (error) {
        if (cancelled) {
          return
        }
        const message =
          error instanceof ApiError
            ? error.message
            : 'Unable to load tickets. Check that the API is running and try again.'
        setErrorMessage(message)
        if (!hasLoadedOnceRef.current) {
          setTickets([])
        }
      } finally {
        if (!cancelled) {
          setIsInitialLoading(false)
          setIsRefreshing(false)
        }
      }
    }

    void fetchPage()
    return () => {
      cancelled = true
    }
  }, [appliedFilters, offset, reloadToken])

  function applyFilters() {
    setOffset(0)
    setAppliedFilters({ ...draftFilters })
  }

  function resetFilters() {
    setDraftFilters(EMPTY_FILTERS)
    setAppliedFilters(EMPTY_FILTERS)
    setOffset(0)
  }

  return (
    <AppShell title="Tickets">
      <section className="panel">
        <TicketFilters
          values={draftFilters}
          disabled={isInitialLoading || isRefreshing}
          onChange={setDraftFilters}
          onSubmit={applyFilters}
          onReset={resetFilters}
        />
      </section>

      {errorMessage ? (
        <ErrorAlert
          title="Could not load tickets"
          message={errorMessage}
          onRetry={() => setReloadToken((value) => value + 1)}
        />
      ) : null}

      <section className={`panel ${isRefreshing ? 'panel--refreshing' : ''}`}>
        {isInitialLoading ? (
          <LoadingState label="Loading tickets…" />
        ) : (
          <>
            <TicketListTable tickets={tickets} />
            <TicketPagination
              offset={offset}
              limit={PAGE_SIZE}
              itemCount={tickets.length}
              disabled={isRefreshing}
              onPrevious={() => setOffset((value) => Math.max(0, value - PAGE_SIZE))}
              onNext={() => setOffset((value) => value + PAGE_SIZE)}
            />
          </>
        )}
      </section>
    </AppShell>
  )
}
