# Data, state and forms

Client rules (one client, typed errors, retries, idempotency, refresh once on 401) are in `fsdevops-api`; offline queues in `fsdevops-api/references/offline.md`.

## API and auth
- One client in `src/lib/api/` over `fetch`; base URL from `lib/config.ts`. Validate responses with zod at this boundary; map failures to typed app errors.
- Prefer a session in an `HttpOnly`, `Secure`, `SameSite` cookie set by the server. Do not keep tokens in `localStorage`. Cookie, CSRF and CORS rules: `fsdevops-security/references/web.md`.
- A hidden button is not access control; the server checks every request.

## State: one home each
| Kind | Home |
|---|---|
| Server data | TanStack Query |
| Shared client state | Zustand, small stores, read with selectors |
| Form fields | react-hook-form |
| Shareable view state (filters, tab, page) | the URL |
| Local UI state | `useState` |

Never copy server data into a store.

## Async states
Every query screen renders:

| State | Check |
|---|---|
| Offline, nothing cached | `isPending` and `fetchStatus === "paused"`: say offline, not a spinner |
| Loading | `isPending` otherwise |
| Error | `isError`: plain message and Retry |
| Empty | success with no rows: say why and what to do |
| Data | show it; if `fetchStatus` is paused, mark it as possibly old |

With the default `networkMode` `online`, an offline first load is pending and paused, so checking `isPending` alone spins forever. TanStack Query assumes it is online at start: call `onlineManager.setOnline(navigator.onLine)` once before the first render. Test it.

Mutations: disable the submit control while pending, show the result, invalidate the affected queries. A paused offline mutation must say it is not saved yet.

## Forms
- One zod schema per form, used by react-hook-form through its zod resolver; infer the type from the schema.
- Show errors next to the field, linked to it, and focus the first invalid one.
- Keep input after a failed submit. Ask before losing unsaved changes.
- Client validation is for the user; the server validates again.

## Errors
Route `ErrorBoundary` catches render and loader errors. Event handlers and other async code are not caught by it: handle them where they happen. Log through one logger, with no personal data or tokens.
