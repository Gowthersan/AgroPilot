# Split Patterns and Non-Goals

Open when a file crosses 150 lines and roles must be mapped.

## Split triggers (any one suffices past 150 lines)

- Two or more exported responsibilities (e.g., route page + data fetching + formatting helpers).
- A section you can name without "and" (e.g., `validation.ts`, `formatting.ts`).
- An audit question maps to one section ("the bug is in pricing" → `pricing.ts` alone changes).
- A component file past 120 lines with mixed presentational and stateful logic → extract a hook.

## How to split

1. Extract by role into a sibling file named for the role, in the same feature folder (`hooks/`, `utils/`, `services/`, `components/`).
2. Keep the narrowest import surface; no barrel files unless the feature already uses them.
3. Update callers in the same change; never leave two sources of truth.
4. Run typecheck + lint + affected tests before continuing.

## Non-goals (do NOT do this)

- One file per function: group helpers by role, not by count.
- Framework-for-a-form: a 40-line form does not need `schema.ts` + `types.ts` + `helpers.ts`.
- Splitting generated, vendored, or data files (fixtures, `*.gen.*`, route trees).
- Renaming public APIs during a split; split first, rename later as its own task.

## Example

`src/features/billing/screens/InvoicePage.tsx` (280 lines: page + fetch + totals + CSV export):

- `screens/InvoicePage.tsx` — composition only (~90 lines).
- `hooks/useInvoices.ts` — fetching + state.
- `utils/totals.ts` — pure totals math.
- `services/csv-export.ts` — export call.

Audit "CSV export is wrong" → one file: `services/csv-export.ts`.
