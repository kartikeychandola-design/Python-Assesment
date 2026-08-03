import { useEffect, useState } from 'react'

import { TicketDetailPage } from '../features/tickets/TicketDetailPage'
import { TicketListPage } from '../features/tickets/TicketListPage'
import { parsePathname, type AppRoute } from './navigation'

function readRoute(): AppRoute {
  return parsePathname(window.location.pathname)
}

export function AppRouter() {
  const [route, setRoute] = useState<AppRoute>(readRoute)

  useEffect(() => {
    function onPopState() {
      setRoute(readRoute())
    }

    window.addEventListener('popstate', onPopState)
    return () => window.removeEventListener('popstate', onPopState)
  }, [])

  if (route.name === 'ticket-detail') {
    return <TicketDetailPage ticketId={route.ticketId} />
  }

  return <TicketListPage />
}
