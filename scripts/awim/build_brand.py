"""Rebuild AWIM artwork from the approved board with Pillow."""

from collections import defaultdict
from html import escape
from math import cos, hypot, pi, sin
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "static/awim/brand"
DOCS = ROOT / "docs/awim"
BOARD = DOCS / "references/awim-brand-identity-board.png"
LIME = "#C6F46A"
DARK = "#15171C"
LIGHT = "#F6F4EF"

# Coordinates in the original 1536 by 1024 board.
CROPS = {
    "en": (307, 241, 662, 347),
    "fa": (425, 392, 563, 450),
    "en-slogan": (299, 358, 691, 382),
    "fa-slogan": (387, 460, 599, 490),
}


def simplify(points, tolerance):
    """Keep contour corners while removing subpixel threshold noise."""
    if len(points) < 3:
        return points
    ax, ay = points[0]
    bx, by = points[-1]
    dx, dy = bx - ax, by - ay
    length = hypot(dx, dy)
    distances = [
        abs(dx * (y - ay) - dy * (x - ax)) / length if length else hypot(x - ax, y - ay)
        for x, y in points[1:-1]
    ]
    error = max(distances)
    if error <= tolerance:
        return [points[0], points[-1]]
    index = distances.index(error) + 1
    return simplify(points[: index + 1], tolerance)[:-1] + simplify(points[index:], tolerance)


def trace(image, key):
    """Trace bright letter regions, preserving counters and connected Persian forms."""
    crop = image.crop(CROPS[key])
    pixels = crop.load()
    foreground = {
        (x, y)
        for y in range(crop.height)
        for x in range(crop.width)
        if pixels[x, y][1] > 155 and (key == "fa-slogan" or min(pixels[x, y]) > 150)
    }
    edges = defaultdict(list)
    for x, y in sorted(foreground):
        for neighbor, start, end in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbor not in foreground:
                edges[start].append(end)
    contours = []
    while edges:
        start = next(iter(edges))
        points = [start]
        current = start
        while True:
            next_point = edges[current].pop()
            if not edges[current]:
                del edges[current]
            points.append(next_point)
            current = next_point
            if current == start:
                break
        area = abs(sum(x * v - y * u for (x, y), (u, v) in zip(points, points[1:])))
        if area >= 8:
            contour = simplify(points, 0.85)[:-1]
            if key in {"en", "fa"} and len(contour) >= 3:
                contour = soften_trace(contour)
            contours.append(contour)
    return contours


def soften_trace(contour):
    """Round raster stair steps without materially shifting the letter contours."""
    rounded = []
    for index, (x, y) in enumerate(contour):
        shoulders = []
        for u, v in (contour[index - 1], contour[(index + 1) % len(contour)]):
            fraction = min(0.25, 1.35 / max(hypot(u - x, v - y), 0.01))
            shoulders.append((x + (u - x) * fraction, y + (v - y) * fraction))
        first, last = shoulders
        rounded.extend(
            (first, ((first[0] + 2 * x + last[0]) / 4, (first[1] + 2 * y + last[1]) / 4), last)
        )
    return rounded


def cubic(start, first, second, end):
    return [
        tuple(
            (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t**3 * d
            for a, b, c, d in zip(start, first, second, end)
        )
        for t in (index / 32 for index in range(1, 33))
    ]


def disk(x, y, radius):
    return [(x + radius * cos(i * pi / 48), y + radius * sin(i * pi / 48)) for i in range(96)]


def symbol(color):
    blade = [(71, 2)]
    blade += cubic(blade[-1], (104, 0), (131, 30), (125, 61))
    blade.append((101, 61))
    blade += cubic(blade[-1], (98, 46), (87, 35), (71, 33))
    pieces = []
    for index in range(4):
        angle = index * pi / 2
        rotated = [
            (
                75 + (x - 75) * cos(angle) - (y - 75) * sin(angle),
                75 + (x - 75) * sin(angle) + (y - 75) * cos(angle),
            )
            for x, y in blade
        ]
        pieces.append((f"blade blade-{index}", color, [rotated]))
    return pieces + [("center", color, [disk(75, 75, 12.5)])]


def place(group, x, y, scale=1):
    return [
        (name, color, [[(x + u * scale, y + v * scale) for u, v in path] for path in paths])
        for name, color, paths in group
    ]


def svg(size, group, title):
    width, height = size
    paths = []
    for name, color, contours in group:
        data = " ".join(
            "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in path) + "Z" for path in contours
        )
        paths.append(f'<path class="{name}" fill="{color}" fill-rule="evenodd" d="{data}"/>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
        + "".join(paths)
        + "</svg>\n"
    )


def raster(size, group, scale):
    width, height = (dimension * scale for dimension in size)
    supersample = 3
    img = Image.new("RGBA", (width * supersample, height * supersample))
    for _, color, contours in group:
        mask = Image.new("1", img.size)
        for path in contours:
            polygon = Image.new("1", img.size)
            ImageDraw.Draw(polygon).polygon(
                [(u * scale * supersample, v * scale * supersample) for u, v in path], fill=1
            )
            mask = ImageChops.logical_xor(mask, polygon)
        img.paste(color, mask=mask)
    return img.resize((width, height), Image.Resampling.LANCZOS)


def export(path, size, group, title, scale=2):
    target = BRAND / path
    target.parent.mkdir(parents=True, exist_ok=True)
    (target.parent / f"{target.name}.svg").write_text(svg(size, group, title), encoding="utf-8")
    raster(size, group, scale).save(target.parent / f"{target.name}.png", optimize=True)


def build_favicons(icons):
    mark = place(symbol("#0B1736"), 32, 32, 448 / 150)
    artwork = svg((512, 512), mark, "AWIM")
    style = f"<style>@media(prefers-color-scheme:dark){{path{{fill:{LIME}}}}}</style>"
    artwork = artwork.replace("</svg>", f"{style}</svg>")
    (icons / "favicon.svg").write_text(artwork, encoding="utf-8")
    sizes = (16, 32, 48)
    frames = [raster((size, size), place(mark, 0, 0, size / 512), 1) for size in sizes]
    for size, frame in zip(sizes, frames, strict=True):
        frame.save(icons / f"icon-{size}.png", optimize=True)
    frames[-1].save(
        icons / "favicon.ico", sizes=[(size, size) for size in sizes], append_images=frames[:-1]
    )


def main():
    board = Image.open(BOARD).convert("RGB")
    letter = {key: trace(board, key) for key in CROPS}
    preview = []
    for theme, ink, accent in (
        ("light", DARK, DARK),
        ("dark", LIGHT, LIME),
        ("black", "#000000", "#000000"),
        ("white", "#FFFFFF", "#FFFFFF"),
    ):
        mark = symbol(accent)
        en = [("wordmark", ink, letter["en"]), ("wordmark", accent, [disk(368, 86, 13)])]
        fa = [("wordmark", ink, letter["fa"])]
        en_slogan = [("slogan", ink, letter["en-slogan"])]
        fa_slogan = [("slogan", accent, letter["fa-slogan"])]
        vertical_en = place(mark, 125, 0) + place(en, 9, 150) + place(en_slogan, 4, 271)
        vertical_fa = place(mark, 45, 0) + place(fa, 51, 160) + place(fa_slogan, 14, 228)
        entries = [
            ("symbols/dynamic-world", (150, 150), mark, "Dynamic World"),
            ("logos/wordmark-en", (386, 108), en, "awim."),
            ("logos/wordmark-fa", (138, 58), fa, "آویم"),
            (
                "logos/horizontal-en",
                (570, 150),
                mark + place(en, 176, 12) + place(en_slogan, 176, 123, 0.96),
                "awim. — A World in Motion",
            ),
            (
                "logos/horizontal-fa",
                (373, 150),
                place(mark, 223, 0) + place(fa, 37, 29) + place(fa_slogan, 0, 98),
                "آویم — دنیایی در حرکت",
            ),
            ("logos/vertical-en", (400, 300), vertical_en, "awim. — A World in Motion"),
            ("logos/vertical-fa", (240, 262), vertical_fa, "آویم — دنیایی در حرکت"),
            (
                "logos/bilingual",
                (400, 413),
                vertical_en + place(fa, 131, 305) + place(fa_slogan, 94, 376),
                "awim. — آویم",
            ),
        ]
        for name, size, group, title in entries:
            export(f"{name}-{theme}", size, group, title)
            preview.append((f"{name}-{theme}.svg", theme, title))
        if theme == "dark":
            social_en, social_fa = vertical_en, vertical_fa
            motion = svg((400, 300), vertical_en, "awim. — A World in Motion")
    icons = BRAND / "icons"
    icons.mkdir(exist_ok=True)
    icon_group = [("ground", DARK, [[(0, 0), (512, 0), (512, 512), (0, 512)]])]
    regular = icon_group + place(symbol(LIME), 56, 56, 400 / 150)
    maskable = icon_group + place(symbol(LIME), 107, 107, 298 / 150)
    build_favicons(icons)
    for size in (180, 192, 512):
        raster((size, size), place(regular, 0, 0, size / 512), 1).save(icons / f"icon-{size}.png")
    export("icons/maskable", (512, 512), maskable, "AWIM maskable icon", 1)
    social_ground = place(icon_group, 0, 0, 1080 / 512)
    export(
        "social/profile",
        (1080, 1080),
        social_ground + place(symbol(LIME), 240, 240, 4),
        "AWIM profile",
        1,
    )
    for language, artwork, x, y in (
        ("en", social_en, 180, 270),
        ("fa", social_fa, 324, 304),
    ):
        export(
            f"social/profile-{language}",
            (1080, 1080),
            social_ground + place(artwork, x, y, 1.8),
            "AWIM profile",
            1,
        )
    build_preview(preview, motion)


def build_preview(preview, motion):
    base = "../../static/awim"
    gallery = "\n".join(
        f'<figure class="{theme}"><img src="{base}/brand/{src}" alt="{escape(title)}">'
        f'<figcaption dir="ltr">{escape(Path(src).stem)}</figcaption></figure>'
        for src, theme, title in preview
    )
    icons = "\n".join(
        f'<img src="{base}/brand/icons/icon-{size}.png" width="{size}" height="{size}" '
        f'alt="نشان آویم، {size} پیکسل">'
        for size in (16, 32, 48, 180, 192, 512)
    )
    extras = "\n".join(
        f'<img src="{base}/brand/{src}.png" width="160" height="160" alt="{label}">'
        for src, label in (
            ("icons/maskable", "نشان برنامه"),
            ("social/profile", "تصویر پروفایل آویم"),
            ("social/profile-en", "تصویر پروفایل انگلیسی آویم"),
            ("social/profile-fa", "تصویر پروفایل فارسی آویم"),
        )
    )
    (DOCS / "preview.html").write_text(
        f"""<!doctype html>
<html lang="fa" dir="rtl" data-awim>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>پیش‌نمایش هویت آویم</title>
<link rel="icon" href="{base}/brand/icons/favicon.svg">
<link rel="stylesheet" href="{base}/design-system/tokens.css">
<link rel="stylesheet" href="{base}/brand/motion/signature.css">
<link rel="stylesheet" href="preview.css">
<main>
<h1>هویت بصری آویم</h1>
<section aria-labelledby="motion">
<h2 id="motion">امضای متحرک</h2>
<div class="signature-stage dark">{motion}</div>
</section>
<section>
<h2>رنگ و تایپوگرافی</h2>
<div class="palette" dir="ltr" lang="en">
<span class="lime">Electric Lime<br>#C6F46A</span>
<span class="dark">Obsidian<br>#15171C</span>
<span class="light">Warm Ivory<br>#F6F4EF</span>
<span class="silver">Silver<br>#969CA8</span>
</div>
<p class="display-fa">دنیایی در حرکت</p>
<p>تجربه‌ای متفاوت از خرید آنلاین</p>
<div dir="ltr" lang="en"><p class="display-en">A World in Motion</p>
<p>A new world of shopping, designed around you.</p></div>
<button type="button" class="primary">دکمه اصلی</button>
<button type="button">دکمه دوم</button>
<button type="button" disabled>غیرفعال</button>
<p class="error">خطا در ثبت اطلاعات</p>
<p class="warning">اطلاعات نیاز به بازبینی دارد</p>
<p class="success">اطلاعات ثبت شد</p>
</section>
<section><h2>گونه‌های لوگو</h2><div class="gallery">{gallery}</div></section>
<section><h2>نشان‌ها و تصاویر پروفایل</h2><div class="icons">{icons}{extras}</div></section>
</main>
</html>
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
