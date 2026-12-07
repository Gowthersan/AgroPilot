
Measure first, fix the bottleneck, prove the gain.

## Target

- Baselines before changes; LCP < 2.5s, FID < 100ms, CLS < 0.1.
- No blind optimization. Test mobile and slow networks, not desktop only.

## Execute

1. Measure: Lighthouse audit, Core Web Vitals, bundle sizes, network waterfall.
2. Route the bottleneck: vitals → [references/core-web-vitals.md](references/core-web-vitals.md); bundle → [references/bundle-size.md](references/bundle-size.md); images → [references/images.md](references/images.md).
3. Review against [references/checklist.md](references/checklist.md); debug misses with [references/pitfalls.md](references/pitfalls.md).
4. Re-run Lighthouse, compare before/after, check RUM on device and network variants.
5. Return: metrics before/after, changed files, residual risks.

## Stop

- Do not ship without re-measurement. No visual evidence means verification is incomplete.
