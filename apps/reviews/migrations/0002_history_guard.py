from django.db import migrations

SQL = """
CREATE FUNCTION gj_review_history_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'Review history cannot be deleted' USING ERRCODE = '23514';
    END IF;
    IF TG_TABLE_NAME = 'reviews_review' THEN
        IF (to_jsonb(NEW) - ARRAY['published_id','withdrawn_at','updated_at']) IS DISTINCT FROM
           (to_jsonb(OLD) - ARRAY['published_id','withdrawn_at','updated_at']) THEN
            RAISE EXCEPTION 'Review identity is immutable' USING ERRCODE = '23514';
        END IF;
        IF NEW.published_id IS NOT NULL AND NOT EXISTS (
            SELECT 1 FROM reviews_reviewrevision r WHERE r.id=NEW.published_id AND r.review_id=NEW.id AND r.state='approved'
        ) THEN
            RAISE EXCEPTION 'Invalid published revision' USING ERRCODE = '23514';
        END IF;
    ELSIF TG_TABLE_NAME = 'reviews_reviewrevision' THEN
        IF (to_jsonb(NEW) - ARRAY['state','approved_at']) IS DISTINCT FROM
           (to_jsonb(OLD) - ARRAY['state','approved_at']) THEN
            RAISE EXCEPTION 'Review content is immutable' USING ERRCODE = '23514';
        END IF;
    ELSE
        RAISE EXCEPTION 'Review history is immutable' USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END $$;
"""
TABLES = ("reviews_review", "reviews_reviewrevision", "reviews_reviewmoderationhistory", "reviews_reviewreply")


class Migration(migrations.Migration):
    dependencies = [("reviews", "0001_initial")]
    operations = [migrations.RunSQL(
        SQL + "\n".join(f"CREATE TRIGGER gj_review_guard BEFORE UPDATE OR DELETE ON {table} FOR EACH ROW EXECUTE FUNCTION gj_review_history_guard();" for table in TABLES),
        "\n".join(f"DROP TRIGGER gj_review_guard ON {table};" for table in TABLES) + "DROP FUNCTION gj_review_history_guard();",
    )]
