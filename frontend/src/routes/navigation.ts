export type AppRoute =
  | { name: 'ticket-list' }
  | { name: 'ticket-detail'; ticketId: string }

const TICKET_DETAIL_PATTERN = /^\/tickets\/([^/]+)\/?$/

export function parsePathname(pathname: string): AppRoute {
  const normalized = pathname.replace(/\/+$/, '') || '/'

  if (normalized === '/' || normalized === '/tickets') {
    return { name: 'ticket-list' }
  }

  const detailMatch = normalized.match(TICKET_DETAIL_PATTERN)
  if (detailMatch) {
    return { name: 'ticket-detail', ticketId: decodeURIComponent(detailMatch[1]) }
  }

  return { name: 'ticket-list' }
}

export function toPath(route: AppRoute): string {
  if (route.name === 'ticket-detail') {
    return `/tickets/${encodeURIComponent(route.ticketId)}`
  }
  return '/tickets'
}

export function navigate(route: AppRoute): void {
  const nextPath = toPath(route)
  if (window.location.pathname !== nextPath) {
    window.history.pushState(route, '', nextPath)
  }
  window.dispatchEvent(new PopStateEvent('popstate'))
}
