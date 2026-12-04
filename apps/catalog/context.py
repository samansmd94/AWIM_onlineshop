from .models import Category


def visible_categories():
    rows = list(Category.objects.all())
    by_id = {row.pk: row for row in rows}

    def visible(row):
        seen = set()
        while row:
            if not row.active or row.pk in seen:
                return False
            seen.add(row.pk)
            row = by_id.get(row.parent_id)
        return True

    return [row for row in rows if visible(row)]
