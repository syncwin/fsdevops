# Web apps

Adds to the rules in `fsdevops-security`; those still apply.

## Bundle and config
Everything the browser downloads is public, including source maps and env values. Only `PUBLIC_*` values may be inlined; keys that must stay secret live on a server. Search `dist/` for secret patterns before release, and publish source maps only if the user chooses to.

## XSS
- Let React escape: render values as text. No `dangerouslySetInnerHTML`; if rich HTML is required, sanitise it with a maintained sanitiser and say why.
- Check URLs from data before using them in `href` or `src`: allow `https:`, `mailto:` and relative paths; block `javascript:`.
- No `eval`, `new Function` or writing HTML through refs.

## CSP and headers
Send a Content-Security-Policy from the host: `default-src 'self'`, no `unsafe-eval`, avoid `unsafe-inline` for scripts, list API origins in `connect-src`, set `frame-ancestors`. Try it in report-only mode first, then enforce. Also `X-Content-Type-Options: nosniff`, a `Referrer-Policy`, and HSTS on the real domain. Material UI injects styles at run time, so it needs a nonce or a looser `style-src`; record the choice.

## Cookies, sessions, CSRF
- Session cookies: `HttpOnly`, `Secure`, `SameSite=Lax` or `Strict`, short life; new id after sign-in, cleared on sign-out.
- Cookie sessions that change data need CSRF protection on the server, not `SameSite` alone.
- No tokens or personal data in `localStorage` or URLs. Clear cached user data on sign-out.

## CORS
Set on the server. An explicit origin list; never reflect any origin, and never `*` with credentials. CORS is not authentication.

## Redirects and links
Accept only relative or listed return addresses. Outside links opened in a new tab use `rel="noopener noreferrer"`.

## Dependency audit
`bun audit` before release and in CI; licence and health checks per `dependencies.md`. Not run: NOT RUN, named. Third-party scripts need a reason and, where possible, an integrity hash.

## Browser extensions
Hard rules, permissions, messaging and storage: `fsdevops-build/references/extension.md`. The review lens checks each permission against a written reason, message validation, no remote code or secrets in the built package, and restricted `externally_connectable` and `web_accessible_resources`. The header, cookie and CORS sections apply only to the backend an extension calls.
