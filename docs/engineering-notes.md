# Engineering notes — Nikhil Malke

## Transactional checkout

A cart is only a client-side estimate. The commerce reference rechecks inventory and prices in a server-side SQLite transaction, rolls back partially applied orders, and reuses a receipt when an identical idempotency key is retried. This addresses duplicate checkout and concurrent inventory allocation in a single-process demonstration. Production would additionally require durable storage, authenticated customers, payment reconciliation and provider webhooks.

## State-driven dashboards

The CRM reference separates pure lead-management functions from DOM rendering. This makes filtering and aggregate calculations easier to test. The model deliberately uses synthetic records and no persistence. A production SaaS would need tenant isolation, authorization and audit history.

## Design-to-code

The original nikhilmalke.cv Google Stitch design is documented separately. The public demo uses shared surface, spacing, button, form and card styles; no original client screenshots or assets are claimed.

[Commerce lab](../labs/commerce) · [CRM lab](../labs/crm) · [Stitch portfolio](stitch-portfolio.md)
