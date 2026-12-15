"""Editorial homepage scenes. Concept environments carry no inventory claims."""

SCENES = (
    ("jewelry", "زیورآلات", "درخشش در حرکت", "زیورآلاتی برای جزئیات کوچک و لحظه‌های بزرگ."),
    ("electronics", "الکترونیک", "نبض دیجیتال", "فرمی از نور و رنگ برای دنیای فناوری."),
    ("fashion", "مد و پوشاک", "ریتم استایل", "تناژهای گرم و فرم‌هایی الهام‌گرفته از پارچه."),
    ("beauty", "زیبایی", "طیف لطافت", "چشم‌اندازی از رنگ، نور و آیین‌های روزمره."),
    ("home", "خانه و آشپزخانه", "حس خانه", "بافت‌های طبیعی و سایه‌های نرم برای فضایی آرام."),
    ("sports", "ورزش", "انرژی حرکت", "خطوط پرانرژی و تضاد رنگ برای جهان ورزش."),
    ("bags", "کیف و کفش", "همراه مسیر", "فرم‌ها و رنگ‌هایی الهام‌گرفته از سفرهای روزمره."),
    ("gifts", "هدیه و سبک زندگی", "شادیِ کشف", "ترکیبی بازیگوش از رنگ برای الهام گرفتن."),
)


def campaign_scenes(categories):
    departments = {category.slug: category for category in categories if not category.parent_id}
    return [
        {
            "key": key,
            "name": name,
            "title": title,
            "caption": caption,
            "art": f"awim/storefront/campaigns/{key}.webp",
            "cutout": f"awim/storefront/campaigns/{key}-cutout.webp",
            "category": departments.get(f"awim-demo-{key}"),
        }
        for key, name, title, caption in SCENES
    ]
