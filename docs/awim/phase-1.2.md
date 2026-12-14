# AWIM Phase 1.2 report

The repository root is `GreenJewelry-OnlineShopProject`. The checked-out
branch is `feature/v2-motion-marketplace`. HEAD, local main and the
peeled v1.0.1 tag resolve to
`730d7d174b148bf0b322b9af7edc6410efacf35d`. The resumed session started
with the prior Phase 1.2 additions and owner-provided references. Changes
are confined to `docs/awim/`, `scripts/awim/`, and `static/awim/`.
The storefront, runtime routes, business logic, dependencies and migrations
were preserved.

See [asset inventory](asset-inventory.md) for all production paths,
[brand guidelines](brand-guidelines.md) for reconstruction differences and
font licenses, and [preview](preview.html) for the local demo. On macOS,
open the preview directly with `open docs/awim/preview.html`. Run
`npm run build` first if the generated Vazirmatn subset is missing.
Reload the preview to replay the animation.

## Formal acceptance

Implementation is complete and the owner granted technical and visual
acceptance, including all 13 visual checks. Git closure awaits separate
owner authorization. The index is empty. Phase 2 has not started.

The approved inventory consists of 37 SVGs, 42 PNGs, a multi-resolution
ICO favicon, and a 1.8-second signature stylesheet with a static
reduced-motion state. It includes English, Persian and bilingual
lockups, standalone symbol and wordmarks, four color treatments, and
application and social media artwork. The 50 matching CSS and JSON
tokens, isolated preview, guidelines, inventory and four reference
images are included.

The owner accepted the reconstruction differences described in the
guidelines, including flat fills, regularized blade rotation, traced
letter contours and spacing, circular English period, and omission of
the Persian slogan's ornamental rules. Space Grotesk and Inter remain
proposed with system fallbacks. Vazirmatn remains self-hosted under
SIL OFL 1.1.

## Owner-local verification

| Check | Result |
| --- | --- |
| Initial pytest run | 386 passed and 52 browser setup errors, all caused by the unavailable bundled Playwright Chromium executable |
| Corrected Google Chrome run | 53 passed in 87.67 seconds, with one overlap from the initial successful run |
| Unique Python tests | 438 passed |
| Standalone JavaScript | 3 passed |
| Unique automated regressions | 441 passed |
| Ruff lint and format | Lint passed and 161 files verified |
| Django | Zero system check issues and no migration changes detected |
| Tailwind v4.3.5 | Production build passed in 49 ms |
| Git whitespace | Passed |
| Owner visual acceptance | 13/13 passed |

The earlier managed-session run recorded 86 passes and 352 setup errors
while PostgreSQL was inaccessible. Chromium also failed to launch in that
session. The completed owner-local runs and visual acceptance resolved
verification for this phase.

The asset audit checks SVG safety and matching geometry, PNG dimensions
and alpha, ICO frame sizes, token parity, and separation of source
references from static exports.
