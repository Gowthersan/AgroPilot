# Billing, Auth, and Tenancy

## When this applies

- Authentication, sessions, roles, organizations, subscriptions, webhooks, pricing, or tenant data.

## Rules

- Authentication, roles, multi-organization access, and SaaS subscriptions are part of the design; implementation and policy details remain open unless confirmed in `plan/`.
- Enforce authorization server-side and scope every data access by authenticated tenant identity.
- Preserve organization isolation and define role boundaries, session behavior, and webhook replay handling before implementation.
- Make billing mutations idempotent and preserve an auditable state transition.
- Never trust client-provided role, price, subscription, or tenant identifiers.
- Record security implications and rollback needs for changes in this domain.
