# Goal: first $2,000 of book income within ~2 months (target date 14 Feb 2027) — plan v1, 2026-12-14
"Income" here = KDP royalties earned on sales (KDP pays about 60 days after the end of the sales month, so cash arrives later; confirm in KDP).

## The math (US, 8.5x11 B&W, $8.99 list, printing $2.84 flat up to 110 pages)
- Royalty per copy = 0.6 x 8.99 - 2.84 = **$2.55** -> need **~784 copies** in the window.
- Spread over 6 books live ~5 weeks on average: ~131 copies per book = ~26 per week = ~3.7 per day per book.
- Higher price helps: $9.99 -> $3.15/copy (635 copies); $11.99 -> $4.35 (460 copies). Test price vs. conversion.
- **Paid ads do NOT pay for themselves at this margin**: break-even ACoS = royalty / price = 2.55 / 8.99 = 28%. Typical new-title ACoS is higher, so ads lose money per copy. Use ads only as a small, capped budget to gather data/reviews, never as the plan to reach $2,000 net.
- Honest expectation: a brand-new title with no reviews often sells only a few copies a month organically. $2,000 in 2 months is an aggressive stretch target, not a forecast. What raises the odds: more titles live sooner, seasonal fit, strong thumbnail, clear search keywords, fair pricing, and legitimate review growth (no fake/paid reviews).

## Priority order (speed x demand x seasonality)
| Rank | Book | Why now | Target upload | Designs |
|---|---|---|---|---|
| 1 | Winter | Seasonal Jan-Feb window closes fast; no Christmas framing | ~28 Dec | 30 (62 pages; no spine text <80 pages) |
| 2 | Trucks & excavators | Evergreen, clear 4-8 demand, gift buyers | ~4 Jan | 50 |
| 3 | Sweets with fun faces | Valentine's Day tie-in sells to 14 Feb; needs live + reviews before then | ~11 Jan | 40-50 |
| 4 | Dino Bakery & Friends | Evergreen; cast ready; bakery hook uncrowded | ~18 Jan | 50 |
| 5 | A-Z safari letters | Evergreen educational | ~25 Jan | 26 + bonus = 30 |
| 6 | Feelings friends | Parent/teacher buyers; strongest as a later catalogue item | ~1 Feb | 40 |
KDP review can take up to ~72 h; keep a 3-day buffer before each date. Dates are targets, gated by art throughput.

## Bottleneck (what actually decides the dates)
1. Art throughput: ~300 pages for my 6 books on ONE shared Canva account with credit limits and cooldowns. Not yet proven: full-res retrieval from Canva failed (create-design quota_cooldown).
2. Human steps I cannot do: KDP upload and rights/pricing screens, trademark checks (USPTO/EUIPO), reverse-image check, Amazon search-suggestion keyword checks, ordering a proof copy.
3. Quality gate stays: every page passes qa/check_page.py plus visual review; every book passes qa/verify_book.py.

## Speed levers that do not cut quality
- Winter and ABC use fewer designs (30) since print cost is flat anyway and speed matters; other books keep 40-50.
- Reuse one cast per book, prompts already templated (prompts.csv), layout is automated (build_book.py).
- Order of work: finish book 1 completely (Winter) as the pipeline proof, then repeat.
