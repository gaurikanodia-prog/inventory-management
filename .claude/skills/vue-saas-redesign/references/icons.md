# Inline nav icons

24px grid, 1.75 stroke, `currentColor`, rendered at 18px. Each is a single `<svg>` string so it can sit in a `NAV_ITEMS` array and be rendered with `v-html` (the strings are static and authored here, so that's safe). Pick by meaning; reuse one icon rather than forcing a poor match.

Wrapper used by all of them:

```
<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">…paths…</svg>
```

| Name | Use for | Paths |
|---|---|---|
| home | Overview, home, dashboard | `<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/>` |
| grid | Dashboard (alternate) | `<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>` |
| box | Inventory, products, stock | `<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="m3 8 9 5 9-5"/><path d="M12 13v8"/>` |
| clipboard | Orders, requests | `<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1"/><path d="M9 10h6M9 14h6M9 18h3"/>` |
| receipt | Invoices, transactions | `<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>` |
| wallet | Finance, spending, billing | `<rect x="3" y="6" width="18" height="14" rx="2"/><path d="M3 10h18"/><path d="M16 15h2"/><path d="M6 6V5a2 2 0 0 1 2-2h9"/>` |
| trending | Forecast, growth, analytics | `<path d="M3 17 9 11l4 4 8-8"/><path d="M15 7h6v6"/>` |
| bar-chart | Reports, metrics | `<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>` |
| truck | Restocking, shipping, delivery | `<path d="M3 6h11v10H3z"/><path d="M14 10h4l3 3v3h-7"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>` |
| cart | Purchasing, procurement | `<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M3 4h2l2.5 11h11L21 7H6"/>` |
| users | Customers, team, people | `<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7"/><path d="M18 14a6 6 0 0 1 3.5 6"/>` |
| alert | Backlog, issues, alerts | `<path d="M12 3 2 20h20z"/><path d="M12 10v4"/><path d="M12 17h.01"/>` |
| calendar | Schedule, planning | `<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>` |
| settings | Settings, configuration | `<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>` |
| search | Search | `<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>` |
| bell | Notifications | `<path d="M6 8a6 6 0 1 1 12 0c0 7 3 8 3 8H3s3-1 3-8"/><path d="M10 21a2 2 0 0 0 4 0"/>` |
