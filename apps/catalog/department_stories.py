"""Editorial merchandise and catalog destinations for each scroll narrative."""

from dataclasses import dataclass

from django.urls import reverse


@dataclass(frozen=True)
class ProductExperience:
    description: str
    timing: tuple[float, float, float]


STORIES = {
    "electronics": ProductExperience(
        "هدفون دورگوشی سرمه‌ای روی گوش قرار می‌گیرد.",
        (0.25, 0.48, 0.73),
    ),
    "fashion": ProductExperience(
        "کت شتری از نمای استودیویی به پوشش روزمره می‌رسد.",
        (0.22, 0.51, 0.79),
    ),
    "jewelry": ProductExperience(
        "انگشتر طلایی با نگین سبز روی دست قرار می‌گیرد.",
        (0.33, 0.54, 0.70),
    ),
    "beauty": ProductExperience(
        "درپوش شیشهٔ عطر باز می‌شود و عطر روی مچ اسپری می‌شود.",
        (0.24, 0.50, 0.77),
    ),
    "home": ProductExperience(
        "جاروبرقی شارژی در دست یک زن حرکت می‌کند و کف خانه را جارو می‌کند.",
        (0.21, 0.47, 0.74),
    ),
    "sports": ProductExperience(
        "ورزشکار کفش دویدن را می‌پوشد و بند آن را می‌بندد.",
        (0.26, 0.52, 0.81),
    ),
    "bags": ProductExperience(
        "کیف دستی چرمی از دسته گرفته و کنار بدن حمل می‌شود.",
        (0.23, 0.50, 0.72),
    ),
    "gifts": ProductExperience(
        "روبان جعبهٔ سبز باز می‌شود و دفترچه و شمع داخل آن نمایان می‌شوند.",
        (0.28, 0.46, 0.71),
    ),
}


def department_story(department):
    experience = STORIES[department.key]
    assets = f"awim/storefront/experiences/{department.key}"
    return {
        "department": department,
        "landing": reverse("catalog:department", args=[department.key]),
        "description": experience.description,
        "frames": [
            {
                "start": start,
                "image": f"{assets}/{index}.webp",
                "mobile": f"{assets}/{index}-mobile.webp",
            }
            for index, start in enumerate((0, *experience.timing))
        ],
    }
