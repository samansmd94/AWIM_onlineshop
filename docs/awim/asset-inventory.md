# AWIM Phase 1.2 asset inventory

Production assets live in `static/awim/`. Components named below are
literal filenames with the indicated suffixes.

| Directory relative to `static/awim/` | Files | Export details |
| --- | --- | --- |
| `brand/logos/` | `horizontal-en`, `horizontal-fa`, `vertical-en`, `vertical-fa`, `bilingual`, `wordmark-en`, `wordmark-fa`, each with `-light`, `-dark`, `-black`, `-white` | 28 SVGs and 28 transparent PNGs |
| `brand/symbols/` | `dynamic-world-{light,dark,black,white}` | 4 SVGs and 4 transparent 300 × 300 PNGs |
| `brand/icons/` | `favicon.svg`, `favicon.ico`, `icon-{16,32,48,180,192,512}.png`, `maskable.svg`, `maskable.png` | Opaque square field. ICO contains 16, 32 and 48 px frames. Maskable PNG is 512 × 512 |
| `brand/social/` | `profile`, `profile-en`, `profile-fa` | SVG and opaque 1080 × 1080 PNG for each |
| `brand/motion/` | `signature.css` | CSS for the inline SVG shown in the preview |
| `design-system/` | `tokens.css`, `tokens.json` | 50 matching values, scoped to `[data-awim]` in CSS |

All formats are self-contained artwork. Letters and slogans are vector
paths. Each lockup PNG is exported at twice the SVG viewBox size.

| Lockup | SVG viewBox size | PNG pixels |
| --- | --- | --- |
| Horizontal English | 570 × 150 | 1140 × 300 |
| Horizontal Persian | 373 × 150 | 746 × 300 |
| Vertical English | 400 × 300 | 800 × 600 |
| Vertical Persian | 240 × 262 | 480 × 524 |
| Bilingual | 400 × 413 | 800 × 826 |
| English wordmark | 386 × 108 | 772 × 216 |
| Persian wordmark | 138 × 58 | 276 × 116 |

The local preview is `docs/awim/preview.html` with `docs/awim/preview.css`.
The source artwork stays in `docs/awim/references/`. The repeatable
generator is `scripts/awim/build_brand.py`.
