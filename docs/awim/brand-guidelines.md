# AWIM brand guidelines

## Approved identity

AWIM (آویم) is an Iranian multi-vendor marketplace. The name expands to
“A World in Motion”. Use «دنیایی در حرکت» in Persian. The English wordmark is
`awim.`. The primary domain is `awim.ir` and the secondary domain is
`awim.shop`. Neo Motion guides the kinetic signature, Editorial Luxury guides
typography and restraint, and Kinetic Pop guides campaign accents.

The approved source is [the Dynamic World identity board](references/awim-brand-identity-board.png).
Its four curved rotational elements surround a separate circle. The three
screenshots support typography and art direction. Screenshot 01 depicts a
squarer mark with differently aligned internal cuts. The board controls the
production symbol geometry.

## Production reconstruction for owner acceptance

The vector uses a 150-unit square construction, four copies of one blade
rotated by 90 degrees around (75, 75), and a center radius of 12.5 units.
The board artwork has slight asymmetry, shading, and different tip contours.
The production blade uses sampled cubic curves with consistent rotation and
flat fills. The English and Persian lettering and slogans use contours
traced from the board at its native resolution. Pixel thresholding and
contour simplification affect edge shape, small counters and spacing.
The English terminal period is a regular circle. The Persian slogan omits
the board’s ornamental side rules. These are vector reconstructions and the
owner should compare them with the board before rollout.

Use the supplied English horizontal or vertical logo in LTR contexts.
Place the symbol on the right in the Persian horizontal lockup and use RTL
for surrounding Persian text. The bilingual asset stacks English above
Persian and needs room for both slogans. For small placements use a
standalone wordmark or symbol. Preserve proportions and use descriptive
alternative text when the logo identifies the brand. Use empty alt text
when adjacent text already names AWIM.

Proposed clear space is one center-circle diameter around the visible
artwork. Proposed minimum widths are 160 CSS pixels for a horizontal
lockup, 130 for a vertical lockup and 160 for the bilingual lockup.
If slogan legibility suffers, use the wordmark or symbol. Use the supplied
pixel-specific icon at 16 pixels. Avoid stretching, rotating the finished
lockup, retyping lettering, changing inter-element spacing, adding effects
or placing the mark over busy imagery.

## Palette and type

| Approved color | Hex | Production use |
| --- | --- | --- |
| Electric Lime | `#C6F46A` | Dark-surface symbol, period and accent |
| Obsidian | `#15171C` | Light-surface lettering and dark icon field |
| Warm Ivory | `#F6F4EF` | Light surfaces and dark-surface lettering |
| Silver | `#969CA8` | Subordinate detail on Obsidian |

Use dark variants on Obsidian, light variants on Warm Ivory, and the
monochrome files for single-ink reproduction. Keep Lime and Silver text on
dark surfaces. Use Obsidian text on Lime buttons. Error, warning and
success colors are proposed functional colors. Pair status colors with
explicit labels and retain a visible keyboard focus outline.

The proposed English UI families are Space Grotesk for display and Inter
for body. Both use the SIL Open Font License 1.1. Upstream sources are
[Space Grotesk](https://github.com/floriankarsten/space-grotesk) and
[Inter](https://github.com/rsms/inter). Neither is bundled by this phase.
The preview uses installed fonts where available and system fallbacks.
Persian body uses the existing self-hosted
[Vazirmatn](https://github.com/rastikerdar/vazirmatn) variable font, with
weight 800 for display. The existing Fontsource package distributes
Vazirmatn under SIL OFL 1.1 and the build copies its license alongside the
Arabic and Latin subsets. Preserve normal joining and use `lang="fa"`
and `dir="rtl"` for Persian UI. The vector logo lettering needs no font
installation or external requests.

## Motion and maintenance

The one-shot signature assembles four blades, reveals the center, then
fades in the English wordmark and slogan. It ends at 1.8 seconds with the
same SVG paths as the static English vertical dark lockup. Copy the inline
SVG from the preview into a `.signature-stage` container and load
`signature.css` to reuse it. With reduced motion or absent CSS, the
artwork displays in the final state. Use the static SVG for image tags.
The animation is decorative and never gates a page or navigation.

Preserve the reference PNGs under `docs/awim/references/`. To regenerate
the exports and preview markup from the project root, run
`uv run --locked python scripts/awim/build_brand.py`. The generator uses
Pillow, the primary board, and shared geometry for both file formats.
Keep proposed CSS and JSON tokens synchronized. Review all variants and
small icon exports after changes to the geometry or trace.
