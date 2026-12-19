"""Solar Hijri display conversion for contemporary shop dates (Gregorian input)."""

from zoneinfo import ZoneInfo

from django.utils import timezone
from django.utils.translation import get_language

from apps.catalog.templatetags.storefront import fa_number


def jalali_datetime(value):
    if value is None:
        return "—"
    local = timezone.localtime(value, ZoneInfo("Asia/Tehran"))
    if get_language() == "en":
        return local.strftime("%Y/%m/%d %H:%M")
    gy, gm, gd = local.year, local.month, local.day
    offsets = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
    gy2 = gy + (gm > 2)
    days = 355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100
    days += (gy2 + 399) // 400 + gd + offsets[gm - 1]
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    jm, jd = (
        (1 + days // 31, 1 + days % 31)
        if days < 186
        else (7 + (days - 186) // 30, 1 + (days - 186) % 30)
    )
    return fa_number(f"{jy:04d}/{jm:02d}/{jd:02d} {local:%H:%M}")
