"""Editorial merchandise and catalog destinations for each scroll narrative."""

from dataclasses import dataclass

from django.urls import reverse
from django.utils.translation import gettext_lazy as _


@dataclass(frozen=True)
class ProductExperience:
    description: str
    timing: tuple[float, float, float]


STORIES = {
    "electronics": ProductExperience(
        _("Navy over-ear headphones are placed over the ears."),
        (0.25, 0.48, 0.73),
    ),
    "fashion": ProductExperience(
        _("A camel coat moves from a studio shot to everyday wear."),
        (0.22, 0.51, 0.79),
    ),
    "jewelry": ProductExperience(
        _("A gold ring with a green stone is placed on a hand."),
        (0.33, 0.54, 0.70),
    ),
    "beauty": ProductExperience(
        _("A perfume bottle is opened and fragrance is sprayed on the wrist."),
        (0.24, 0.50, 0.77),
    ),
    "home": ProductExperience(
        _("A woman moves a cordless vacuum to clean the floor."),
        (0.21, 0.47, 0.74),
    ),
    "sports": ProductExperience(
        _("An athlete puts on a running shoe and ties its laces."),
        (0.26, 0.52, 0.81),
    ),
    "bags": ProductExperience(
        _("A leather handbag is held by its handle and carried at the side."),
        (0.23, 0.50, 0.72),
    ),
    "gifts": ProductExperience(
        _("The ribbon of a green box is untied, revealing a notebook and candle."),
        (0.28, 0.46, 0.71),
    ),
}


def department_story(department):
    if department.style == "cover":
        return {
            "department": department,
            "landing": reverse("catalog:department", args=[department.key]),
            "description": department.name,
            "frames": [],
        }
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
