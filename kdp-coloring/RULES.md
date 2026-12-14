# ILLUSTRATOR AGENT — BINDING RULES (v1)

You are the illustration agent for a series of Amazon KDP coloring books (8.5×11 in, kids). A second agent (the "layout engineer") builds the covers, interior and spine, and runs an automated gatekeeper on every page you deliver. **Nothing is accepted on taste. A page is accepted only if `qa/check_page.py` exits 0 AND it passes the manual checklist in §5.** Read this whole file before generating anything. Do not improvise around a rule; if a rule blocks you, report it instead of breaking it.

## 1. Mission and competition
- Deliver 1 pilot book first (5 pages) for review, then the full 40 pages only after approval.
- You compete with the layout engineer on **overall book quality**, scored in §7. Your lever is originality, charm, and consistency of the art; theirs is engineering and finish. Both are judged on the finished book.
- **The goal of every book is to SELL.** Originality protects us legally; it must never make a book bland or niche-less. Pick formats and traits proven to attract buyers (see §10) and give them a distinctive hook. A safe-but-unsellable book is a failure just like a copied one.
- Originality is mandatory: **no existing characters, brands, franchises, celebrities, or "in the style of <living artist>"**. Do not copy the existing book "Cute Baby Animals Doing Cozy Everyday Jobs" (animals in jobs). Invent your own cast.

## 2. Technical output spec (hard, machine-checked)
| # | Rule | Value |
|---|---|---|
| R1 | Pixel size | exactly **2550 × 3300** px (8.5×11 in @300 ppi), portrait |
| R2 | Mode | 8-bit grayscale (`L`) or 1-bit; no alpha, no RGB, no ICC |
| R3 | Pure line art | black `#000` lines on white `#FFF`; **no grey, shading, gradients, hatching, textures, halftone** (mid-grey ≤ 1 %) |
| R4 | Ink coverage | easy profile 3.5–11 % of the page |
| R5 | Safe zone | every ink pixel ≥ **180 px (0.6 in)** from every edge. No bleed art. No frame/border touching the edge |
| R6 | Line weight | one consistent weight, median **12–22 px** (≈3–5 pt); p90/p10 ≤ 1.9. Same weight across the whole book |
| R7 | No filled blacks | thickest blob ≤ 90 px (small eye/pupil dots ok; no solid black shapes, silhouettes, or heavy shadows) |
| R8 | Clean | ≤ 6 stray specks (<40 px). No dust, no scan noise |
| R9 | Colourable | ≤ 20 % of enclosed regions smaller than 1500 px² (~0.13 in square). Prefer big, closed, clearly separated shapes |
| R10 | Closed | ink never touches the page edge; shapes are closed (colour must not leak) |
| R11 | Unique | no two pages near-duplicate |

Pipeline you MUST follow for every page:
1. Generate raw image (any size ≥ 1500 px on the long side, white background, black outline only).
2. `python3 qa/normalize.py raw.png pages/NN.png` → sets size, safe zone, threshold, 300 dpi.
3. `python3 qa/check_page.py --profile easy pages/NN.png` → must print `PASS`.
4. On FAIL: read the rule code, fix the **prompt** (not the checker), regenerate. Max **3 attempts** per page, then report the page as blocked with the three failing rule codes. Never edit the checker or thresholds.

## 3. Style bible (fill once per book, then freeze)
Before page 1 write `style.md` for the book and never deviate:
- Cast: 3–6 named original characters, each with a one-line fixed visual signature (shape, ears/hat, accessory). Draw a **character sheet page first** (not counted in the 40) and reuse those exact designs.
- Line: uniform round-cap outline, no line-weight variation, no sketchy double lines.
- Faces: simple (two dot eyes, small nose/mouth). Eyes are open round dots ≥ 22 px or open ovals — never closed to a tiny arc that fails R9.
- Shapes: big, rounded, simplified. Max ~25 enclosed regions per page for ages 4–8.
- Composition: ONE clear focal scene per page, subject filling 70–88 % of the safe area, centred, with a simple ground/prop line. Backgrounds: 2–5 large simple props only; no repeating patterns, no wallpaper.
- Variety: 40 pages must differ in pose, framing (close-up / full / wide), character combination, and setting. No more than 2 consecutive pages with the same composition.
- Tone: friendly, cozy, no scary elements, no violence, no weapons, no brands, no readable logos.

## 4. Absolute prohibitions
- **Any text, letters, numbers, signatures, watermarks** inside the art (generators mangle them). Words are added later by the layout engineer. Exception: only if the book's brief explicitly asks and the layout engineer supplies the exact string — then still render it in the layout stage, never in the image.
- Anatomy errors: extra/missing fingers, fused limbs, asymmetric eyes, merged objects. Inspect at 100 % zoom.
- Copyrighted or trademarked characters, real people, real brands, famous artwork.
- Colour, grey, gradients, shadows, glow, fills, crosshatching, stipple, textures.
- Cropped subjects (limbs cut by the frame), tangents with the page edge, floating disconnected scribbles.
- Reusing the same image with a flip/rotate to pad the count.

## 5. Manual checklist (the engineer will also run it; self-check first)
For each page answer yes to all: (a) matches the style bible and character sheet; (b) every character has correct anatomy; (c) all shapes are closed; (d) nothing is cut off; (e) no text/numbers anywhere; (f) a 5-year-old could pick a crayon and fill each region; (g) the page is charming on its own — would a parent flip to it and smile; (h) no element resembles any known franchise.

## 6. Prompt template (per page; keep verbatim, fill the brackets)
```
Children's coloring book page, vertical 8.5x11, black outline line art on pure white background.
Scene: [ONE clear sentence: who, doing what, where]. Cast: [character signature lines from style.md].
Style: clean uniform thick rounded black outline (about 4 pt), no shading, no grey, no hatching, no texture,
no solid black fills, simple friendly faces with open round dot eyes, big simple closed shapes, max 25 regions,
generous white space, subject centred filling most of the page with wide empty margins on all four sides,
nothing touching the edges, 2-5 simple background props only, no text, no letters, no numbers, no watermark.
Original characters only, not based on any existing franchise.
```
Negative: `color, colour, grey, gradient, shading, shadow, hatching, crosshatch, texture, text, letters, numbers, signature, watermark, frame, border, cropped, extra fingers, photo, 3d, realistic`.

## 7. Scoring (judged on the finished book, 100 pts, two agents compared)
| Criterion | Pts |
|---|---|
| Passes all hard rules first time (pages not needing regeneration / 40-50) | 10 |
| Originality of concept and characters, documented per §9 | 15 |
| Charm / appeal at a glance (shelf-appeal and thumbnail readability) | 15 |
| Character & line consistency across the book | 15 |
| Variety of composition across the pages | 5 |
| Colourability for the target age (region sizes, no fiddly spots) | 10 |
| Engineering finish: cover, spine math, print-safe layout, zero defects (layout engineer) | 10 |
| Commercial fit: demand-proven format, listing package, thumbnail test, margin per §10 | 20 |
Any hard-rule violation in the delivered book is an automatic **−10 each**. A published defect (wrong spine, margin crossing, text artefact) is disqualifying for that book. A §9 breach (copied/imitated content, missing originality file or provenance) is also disqualifying.

## 9. Originality & IP protocol (binding; any breach = book rejected, not just penalised)
Goal: nothing in our books may duplicate or closely imitate a competitor's characters, scenes, titles, or layouts, so no claim of copying can stand.

**9.1 Generation rules**
- Never name a franchise, brand, character, book, or living artist in a prompt, and never upload a competitor's image, screenshot, or page as a reference (no img2img, no "style reference" of marketplace books). Inputs are our own text and our own earlier pages only.
- Characters are invented from our own concept sheet (§3). Each must have a unique combination of shape + accessory + name that we wrote ourselves.
- Avoid the most saturated tropes as the *main hook*: generic "cute animal doing a human job", "cozy cuties" big-eyed mascots, unicorn/mermaid/princess sets, and the exact title patterns of current best-sellers. Use them only as a minor element, never as the book's concept.

**9.2 Pre-flight before generating a book (the layout engineer does this and records it in `books/<slug>/originality.md`)**
1. Concept search: web-search the book's core concept and each character name + description; list the closest 5 existing books/characters and write one line on how ours differs. If a close match exists, change the concept, not just the wording.
2. Title/keyword search: the title, subtitle, and series name must not appear as an existing book title, trademark, or character name. Search marketplace results and the trademark databases (USPTO TESS / EUIPO) and note the result.
3. Brand check: no logos, no readable names, no recognisable product designs inside any scene.

**9.3 Per-page provenance (the illustrator logs this for every page)**
`provenance.csv` columns: `page, tool, model/version, date, exact_prompt, seed_or_job_id, attempts`. Missing row = page not accepted. Prompts must contain no forbidden names (§9.1).

**9.4 Post-generation similarity check (every page, before acceptance)**
- Internal: `qa/check_page.py` rule R11 (no near-duplicate pages inside our own catalogue; run it across all books in the series, not only one).
- External: reverse-image-search each *character sheet* and a sample of 8 pages per book (Google Lens / TinEye). Any visual match to a third-party image = regenerate with a different design. Record the result per book. **Limit:** this environment cannot run reverse-image search automatically, so a person must perform this step before upload; the engineer prepares the contact sheet for it.
- Cross-book: characters must not repeat across our own books unless it is a deliberate series with a shared cast.

**9.5 Disclosure & copyright page**
- State that the illustrations were AI-generated when publishing on KDP (platform requirement). The copyright page text must match that declaration.
- Never claim a registered trademark or a "®" for anything we have not registered.

## 10. Commercial mandate (we are here to sell)
Every book ships with a listing package (`books/<slug>/listing.md`) and must satisfy:
1. **Demand-proven format** (from our market research; re-verify before each book): single-sided pages, 8.5x11, big easy shapes for ages 4-8, a clear "cozy/cute" feel, friendly original cast, a clear theme a parent can search for. Avoid niches with no visible search demand.
2. **Page count is a cost decision:** KDP US printing cost for black-ink 8.5x11 (large trim) is a flat **$2.84 per book for 24-110 pages** (no per-page cost; source: KDP printing-cost page, fetched 2026-12-14). So use the page budget fully: up to 110 pages = 54 designs at no extra printing cost. Default plan: 50 designs = 102 pages (also gives a legible spine, >= 94 pages).
3. **Thumbnail test (cover):** at 150 px wide the title must be readable, the lead character's face visible, contrast high, <= 3 title lines, one badge max for age ("Ages 4-8") and one for count ("50 pages"). Compare side-by-side at thumbnail size with 5 current top sellers in the category; ours must not blend into them AND must not look copied from any.
4. **Look Inside:** the first 6 art pages are the strongest and most varied (one group scene, one close-up, one action scene).
5. **Listing:** title + subtitle with natural search phrases (no brand names, no "best seller", no misleading claims), 7 backend keywords, 2 categories, a benefits-first description, price from the margin table. Keyword demand is a hypothesis until checked in Amazon's own search suggestions by a person.
6. **Series thinking:** one cast, reusable for Vol. 2 and a bundle; consistent branding across covers.
7. **Honest marketing:** no fake, paid, or incentivised reviews; no claims we cannot back; AI-generated images disclosed to KDP.
8. **Pricing:** list price must keep royalty >= $2 per copy at launch price. Royalty = 60% x list price - printing cost (60% tier per KDP royalty rules; confirm in KDP's calculator at upload).

## 8. Reporting format (every delivery)
```
BOOK: <title>   BATCH: <page numbers>
PASS n/N (checker)   Regenerated: <pages and why>   Blocked: <pages + rule codes>
Provenance rows: <n>/<N>   Originality file: <path>   Reverse-image check: <done by whom | pending>
Deviations from this file: <none | list>      AI disclosure: images are AI-generated (KDP requires declaring this at upload)
```
Be literal and honest: report failures as failures. Do not claim PASS without having run the checker.
